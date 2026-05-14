from __future__ import annotations

import math
from itertools import cycle
from typing import Any

import matplotlib.pyplot as plt
from ortools.constraint_solver import pywrapcp, routing_enums_pb2


class Vehicle:
    def __init__(self, type: str, capacity: int, cost_per_km: float):
        self.type = type
        self.capacity = capacity
        self.cost_per_km = cost_per_km


def create_data_model() -> dict[str, Any]:
    num_type_a_vehicles = 2
    num_type_b_vehicles = 1
    vehicles: list[Vehicle] = []
    for _ in range(num_type_a_vehicles):
        vehicles.append(Vehicle(type="Type A", capacity=25, cost_per_km=1.2))
    for _ in range(num_type_b_vehicles):
        vehicles.append(Vehicle(type="Type B", capacity=30, cost_per_km=1.5))
    data: dict[str, Any] = {}
    data["locations"] = [
        (4.4184, 114.0932),
        (4.3555, 113.9777),
        (4.3976, 114.0049),
        (4.3163, 114.0764),
        (4.3184, 113.9932),
        (4.4024, 113.9896),
        (4.4142, 114.0127),
        (4.4804, 114.0734),
        (4.3818, 114.2034),
        (4.4935, 114.1828),
        (4.4932, 114.1322),
    ]
    data["demands"] = [0, 5, 8, 3, 6, 5, 8, 3, 6, 5, 8] * len(vehicles)
    data["vehicle_capacities"] = [v.capacity for v in vehicles]
    data["num_vehicles"] = len(vehicles)
    data["vehicle_types"] = [v.type for v in vehicles]
    data["vehicle_costs"] = [v.cost_per_km for v in vehicles]
    data["depot"] = 0
    data["distance_matrix"] = compute_euclidean_distance_matrix(data["locations"])
    return data


def compute_euclidean_distance_matrix(locations: list[tuple[float, float]]) -> list[list[int]]:
    distance_matrix = [[0 for _ in locations] for _ in locations]
    for from_counter, from_node in enumerate(locations):
        for to_counter, to_node in enumerate(locations):
            if from_counter == to_counter:
                distance_matrix[from_counter][to_counter] = 0
            else:
                distance = math.hypot(from_node[0] - to_node[0], from_node[1] - to_node[1])
                distance_matrix[from_counter][to_counter] = int(distance * 100_000)
    return distance_matrix


def extract_solution(data: dict[str, Any], manager: pywrapcp.RoutingIndexManager, routing: pywrapcp.RoutingModel, solution: Any) -> dict[str, Any]:
    total_distance = 0.0
    total_cost = 0.0
    vehicles_out: list[dict[str, Any]] = []
    for vehicle_id in range(data["num_vehicles"]):
        vehicle_type = data["vehicle_types"][vehicle_id]
        cost_per_km = data["vehicle_costs"][vehicle_id]
        index = routing.Start(vehicle_id)
        route_distance = 0
        route_demand = 0
        route: list[int] = []
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_demand += data["demands"][node_index]
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            route.append(node_index)
        route_cost = (route_distance / 1000) * cost_per_km
        total_distance += route_distance
        total_cost += route_cost
        vehicles_out.append(
            {
                "vehicle_index": vehicle_id + 1,
                "type": vehicle_type,
                "distance_km": route_distance / 1000,
                "cost_rm": route_cost,
                "demand": route_demand - data["demands"][data["depot"]],
                "node_sequence": route,
            }
        )
    return {
        "solver": "ortools",
        "total_distance_km": total_distance / 1000,
        "total_cost_rm": total_cost,
        "vehicles": vehicles_out,
    }


def plot_routes(data: dict[str, Any], manager: pywrapcp.RoutingIndexManager, routing: pywrapcp.RoutingModel, solution: Any) -> None:
    color_cycle = cycle(plt.rcParams["axes.prop_cycle"].by_key()["color"])
    depot_location = data["locations"][data["depot"]]
    plt.scatter(depot_location[1], depot_location[0], c="black", marker="s", label="Depot")

    for vehicle_id in range(data["num_vehicles"]):
        index = routing.Start(vehicle_id)
        route_x: list[float] = []
        route_y: list[float] = []
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            location = data["locations"][node_index]
            route_x.append(location[1])
            route_y.append(location[0])
            plt.text(location[1], location[0], f"C{node_index}")
            index = solution.Value(routing.NextVar(index))
        route_x.append(depot_location[1])
        route_y.append(depot_location[0])
        vehicle_color = next(color_cycle)
        plt.plot(route_x, route_y, "-o", color=vehicle_color, label=f'Vehicle {data["vehicle_types"][vehicle_id]}')

    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("RouteMind — CVRP (OR-Tools)")
    plt.legend()
    plt.show()


def solve(plot: bool = False, time_limit_seconds: int = 1) -> dict[str, Any]:
    data = create_data_model()
    manager = pywrapcp.RoutingIndexManager(len(data["distance_matrix"]), data["num_vehicles"], data["depot"])
    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index: int, to_index: int) -> int:
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data["distance_matrix"][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    def demand_callback(from_index: int) -> int:
        from_node = manager.IndexToNode(from_index)
        return data["demands"][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,
        data["vehicle_capacities"],
        True,
        "Capacity",
    )

    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_parameters.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    search_parameters.time_limit.FromSeconds(time_limit_seconds)

    solution = routing.SolveWithParameters(search_parameters)
    if not solution:
        return {"solver": "ortools", "status": "no_solution", "detail": "Solver returned no feasible assignment."}
    result = extract_solution(data, manager, routing, solution)
    result["status"] = "ok"
    if plot:
        plot_routes(data, manager, routing, solution)
    return result


def main() -> None:
    out = solve(plot=True)
    if out.get("status") == "ok":
        print(f"Total Distance = {out['total_distance_km']:.3f} km")
        print(f"Total Cost = RM {out['total_cost_rm']:.2f}")
        for v in out["vehicles"]:
            print(f"Vehicle {v['vehicle_index']} ({v['type']}): {v['distance_km']:.3f} km, RM {v['cost_rm']:.2f}, demand {v['demand']}")


if __name__ == "__main__":
    main()
