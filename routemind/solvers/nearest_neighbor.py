from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd


class Location:
    def __init__(self, id: int, latitude: float, longitude: float, demand: float):
        self.id = id
        self.latitude = latitude
        self.longitude = longitude
        self.demand = demand
        self.visited = False


class Vehicle:
    def __init__(self, type: str, capacity: float, cost_per_km: float):
        self.type = type
        self.capacity = capacity
        self.cost_per_km = cost_per_km
        self.route: list[Location] = []
        self.total_distance = 0.0
        self.total_demand = 0.0


class Depot(Location):
    def __init__(self, latitude: float, longitude: float):
        super().__init__(id=0, latitude=latitude, longitude=longitude, demand=0)


class DeliveryProblem:
    def __init__(self, depot: Depot, customers: list[Location], vehicles: list[Vehicle]):
        self.depot = depot
        self.customers = customers
        self.vehicles = vehicles

    def euclidean_distance(self, loc1: Location, loc2: Location) -> float:
        return 100 * math.sqrt((loc2.longitude - loc1.longitude) ** 2 + (loc2.latitude - loc1.latitude) ** 2)

    def nearest_neighbor(self, vehicle: Vehicle, unvisited_customers: set[Location]) -> None:
        current_location: Location = self.depot
        while vehicle.total_demand < vehicle.capacity and unvisited_customers:
            min_distance = float("inf")
            nearest_customer: Location | None = None
            for customer in unvisited_customers:
                if vehicle.total_demand + customer.demand <= vehicle.capacity:
                    distance = self.euclidean_distance(current_location, customer)
                    if distance < min_distance:
                        min_distance = distance
                        nearest_customer = customer
            if nearest_customer is None:
                break
            vehicle.route.append(nearest_customer)
            vehicle.total_distance += min_distance
            vehicle.total_demand += nearest_customer.demand
            nearest_customer.visited = True
            current_location = nearest_customer
            unvisited_customers.remove(nearest_customer)
        if vehicle.route:
            vehicle.total_distance += self.euclidean_distance(current_location, self.depot)

    def optimize_routes(self) -> None:
        unvisited_customers = set(self.customers)
        while unvisited_customers:
            for vehicle in self.vehicles:
                self.nearest_neighbor(vehicle, unvisited_customers)
                if not unvisited_customers:
                    break


def _default_customer_csv() -> Path:
    return Path(__file__).resolve().parent.parent.parent / "data" / "customerData.csv"


def solve(
    customer_csv: Path | None = None,
    plot: bool = False,
) -> dict[str, Any]:
    path = customer_csv or _default_customer_csv()
    customer_data = pd.read_csv(path)

    depot = Depot(latitude=4.4184, longitude=114.0932)
    customers: list[Location] = []
    for _, row in customer_data.iterrows():
        customers.append(
            Location(
                id=int(row["CustomerID"]),
                latitude=float(row["Latitude"]),
                longitude=float(row["Longitude"]),
                demand=float(row["Demand"]),
            )
        )

    num_type_a_vehicles = 2
    num_type_b_vehicles = 1
    vehicles: list[Vehicle] = []
    for _ in range(num_type_a_vehicles):
        vehicles.append(Vehicle(type="A", capacity=25, cost_per_km=1.2))
    for _ in range(num_type_b_vehicles):
        vehicles.append(Vehicle(type="B", capacity=30, cost_per_km=1.5))

    problem = DeliveryProblem(depot, customers, vehicles)
    if plot:
        _plot_routes(vehicles, depot, customers, optimized=False)
    problem.optimize_routes()
    total_distance = sum(v.total_distance for v in vehicles)
    total_cost = sum(v.total_distance * v.cost_per_km for v in vehicles)
    vehicles_out = []
    for i, v in enumerate(vehicles, start=1):
        vehicles_out.append(
            {
                "vehicle_index": i,
                "type": v.type,
                "distance_km": v.total_distance,
                "cost_rm": v.total_distance * v.cost_per_km,
                "demand": v.total_demand,
                "customer_ids": [c.id for c in v.route],
            }
        )
    out: dict[str, Any] = {
        "solver": "nearest_neighbor",
        "status": "ok",
        "total_distance_km": total_distance,
        "total_cost_rm": total_cost,
        "vehicles": vehicles_out,
    }
    if plot:
        _plot_routes(vehicles, depot, customers, optimized=True)
    return out


def _plot_depot(depot: Depot) -> None:
    plt.plot(depot.longitude, depot.latitude, "ks", markersize=10, label="Depot")
    plt.text(depot.longitude, depot.latitude, " Depot", verticalalignment="bottom", horizontalalignment="right")


def _plot_customers(customers: list[Location]) -> None:
    for customer in customers:
        plt.plot(customer.longitude, customer.latitude, "bo", markersize=5)
        plt.text(customer.longitude, customer.latitude, f" C{customer.id}", verticalalignment="bottom", horizontalalignment="right")


def _plot_vehicle_route(vehicle: Vehicle, depot: Depot, route_color: str, route_label: str) -> None:
    route_lngs = [depot.longitude]
    route_lats = [depot.latitude]
    for customer in vehicle.route:
        route_lngs.append(customer.longitude)
        route_lats.append(customer.latitude)
    route_lngs.append(depot.longitude)
    route_lats.append(depot.latitude)
    plt.plot(route_lngs, route_lats, route_color, label=route_label)


def _plot_routes(vehicles: list[Vehicle], depot: Depot, customers: list[Location], optimized: bool) -> None:
    _plot_depot(depot)
    _plot_customers(customers)
    for vehicle in vehicles:
        if optimized:
            _plot_vehicle_route(vehicle, depot, "-o", f"Vehicle {vehicle.type} (optimized)")
        else:
            _plot_vehicle_route(vehicle, depot, "r--o", f"Vehicle {vehicle.type} (initial)")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("RouteMind — nearest neighbor")
    plt.legend()
    plt.show()


def main() -> None:
    out = solve(plot=True)
    print(f"Total Distance = {out['total_distance_km']:.2f} km")
    print(f"Total Cost = RM {out['total_cost_rm']:.2f}")


if __name__ == "__main__":
    main()
