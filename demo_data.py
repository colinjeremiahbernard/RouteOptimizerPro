"""
Demo data generator for RouteOptimizer Pro
Creates realistic sample data for demonstrations and testing
"""
from datetime import datetime, timedelta
from typing import List
import random

from models import (
    Location, Customer, Package, Delivery, Vehicle,
    TimeWindow, VehicleType, DeliveryStatus, OptimizationRequest
)


class DemoDataGenerator:
    """Generate realistic demo data for testing and demonstrations"""
    
    # Sample locations in a city (roughly representing a 20km x 20km area)
    CITY_CENTER = Location(latitude=40.7128, longitude=-74.0060, address="New York City Center")
    
    # Sample customer names
    CUSTOMER_NAMES = [
        "John Smith", "Maria Garcia", "James Johnson", "Patricia Brown",
        "Robert Jones", "Jennifer Davis", "Michael Miller", "Linda Wilson",
        "William Moore", "Elizabeth Taylor", "David Anderson", "Barbara Thomas",
        "Richard Jackson", "Susan White", "Joseph Harris", "Jessica Martin",
        "Thomas Thompson", "Sarah Garcia", "Charles Martinez", "Karen Robinson"
    ]
    
    def generate_location_near(self, center: Location, max_distance_km: float = 10.0) -> Location:
        """
        Generate a random location near a center point
        
        Args:
            center: Center location
            max_distance_km: Maximum distance from center in kilometers
            
        Returns:
            Random location near center
        """
        # Rough conversion: 1 degree ≈ 111 km
        lat_offset = (random.random() - 0.5) * 2 * (max_distance_km / 111)
        lon_offset = (random.random() - 0.5) * 2 * (max_distance_km / 111)
        
        return Location(
            latitude=center.latitude + lat_offset,
            longitude=center.longitude + lon_offset,
            address=f"Address {random.randint(1, 9999)} Street"
        )
    
    def generate_customer(self, customer_id: str, location: Location) -> Customer:
        """Generate a random customer"""
        name = random.choice(self.CUSTOMER_NAMES)
        
        # Generate preferred time windows (most customers prefer evenings)
        preferred_windows = []
        if random.random() > 0.3:  # 70% have preferences
            # Morning window
            if random.random() > 0.6:
                morning_start = datetime.now().replace(hour=9, minute=0, second=0)
                morning_end = morning_start + timedelta(hours=2)
                preferred_windows.append(TimeWindow(start=morning_start, end=morning_end))
            
            # Evening window
            if random.random() > 0.4:
                evening_start = datetime.now().replace(hour=17, minute=0, second=0)
                evening_end = evening_start + timedelta(hours=3)
                preferred_windows.append(TimeWindow(start=evening_start, end=evening_end))
        
        return Customer(
            id=customer_id,
            name=name,
            location=location,
            phone=f"+1-555-{random.randint(1000, 9999)}",
            email=f"{name.lower().replace(' ', '.')}@email.com",
            preferred_time_windows=preferred_windows,
            delivery_notes=random.choice([
                "Ring doorbell",
                "Leave at door",
                "Call upon arrival",
                "Apartment buzzer: 123",
                None
            ])
        )
    
    def generate_package(self, package_id: str) -> Package:
        """Generate a random package"""
        return Package(
            id=package_id,
            weight_kg=random.uniform(0.5, 25.0),
            volume_m3=random.uniform(0.001, 0.1),
            fragile=random.random() > 0.7,
            requires_signature=random.random() > 0.6,
            special_instructions=random.choice([
                "Handle with care",
                "Keep upright",
                "Temperature sensitive",
                None,
                None
            ])
        )
    
    def generate_delivery(
        self,
        delivery_id: str,
        customer: Customer,
        base_time: datetime
    ) -> Delivery:
        """Generate a random delivery"""
        # Generate 1-3 packages per delivery
        num_packages = random.randint(1, 3)
        packages = [
            self.generate_package(f"{delivery_id}_pkg_{i}")
            for i in range(num_packages)
        ]
        
        # Generate time window (2-4 hours)
        window_duration = random.randint(2, 4)
        window_start = base_time + timedelta(hours=random.randint(0, 8))
        window_end = window_start + timedelta(hours=window_duration)
        
        return Delivery(
            id=delivery_id,
            customer=customer,
            packages=packages,
            time_window=TimeWindow(start=window_start, end=window_end),
            service_time_minutes=random.randint(3, 10),
            priority=random.randint(1, 10),
            status=DeliveryStatus.PENDING
        )
    
    def generate_vehicle(self, vehicle_id: str, depot: Location) -> Vehicle:
        """Generate a random vehicle"""
        vehicle_types = [
            (VehicleType.VAN, 1000, 10, 0.6),
            (VehicleType.TRUCK, 2000, 20, 0.8),
            (VehicleType.CAR, 500, 5, 0.4),
            (VehicleType.BIKE, 50, 0.5, 0.2)
        ]
        
        vehicle_type, capacity_kg, capacity_m3, cost_per_km = random.choice(vehicle_types)
        
        # Vehicles available from 8 AM to 8 PM
        available_from = datetime.now().replace(hour=8, minute=0, second=0)
        available_until = datetime.now().replace(hour=20, minute=0, second=0)
        
        return Vehicle(
            id=vehicle_id,
            type=vehicle_type,
            capacity_kg=capacity_kg,
            capacity_m3=capacity_m3,
            current_location=depot,
            available_from=available_from,
            available_until=available_until,
            driver_name=random.choice(self.CUSTOMER_NAMES),
            driver_phone=f"+1-555-{random.randint(1000, 9999)}",
            average_speed_kmh=random.uniform(35, 50),
            cost_per_km=cost_per_km
        )
    
    def generate_scenario(self, scenario_id: str) -> OptimizationRequest:
        """
        Generate a complete scenario with deliveries and vehicles
        
        Args:
            scenario_id: One of: urban_delivery, suburban_routes, emergency_rerouting, multi_vehicle
            
        Returns:
            OptimizationRequest ready for optimization
        """
        scenarios = {
            "urban_delivery": (50, 5, 5.0),  # 50 stops, 5 vehicles, 5km radius
            "suburban_routes": (30, 3, 15.0),  # 30 stops, 3 vehicles, 15km radius
            "emergency_rerouting": (40, 4, 8.0),  # 40 stops, 4 vehicles, 8km radius
            "multi_vehicle": (100, 10, 12.0)  # 100 stops, 10 vehicles, 12km radius
        }
        
        if scenario_id not in scenarios:
            scenario_id = "urban_delivery"
        
        num_deliveries, num_vehicles, radius = scenarios[scenario_id]
        
        # Generate deliveries
        deliveries = []
        base_time = datetime.now()
        
        for i in range(num_deliveries):
            location = self.generate_location_near(self.CITY_CENTER, radius)
            customer = self.generate_customer(f"cust_{i}", location)
            delivery = self.generate_delivery(f"del_{i}", customer, base_time)
            deliveries.append(delivery)
        
        # Generate vehicles
        vehicles = []
        for i in range(num_vehicles):
            vehicle = self.generate_vehicle(f"vehicle_{i}", self.CITY_CENTER)
            vehicles.append(vehicle)
        
        return OptimizationRequest(
            deliveries=deliveries,
            vehicles=vehicles,
            depot_location=self.CITY_CENTER,
            optimization_goal="minimize_cost",
            consider_traffic=True,
            consider_weather=True,
            time_limit_seconds=30
        )
    
    def generate_all_scenarios(self) -> dict[str, OptimizationRequest]:
        """Generate all demo scenarios"""
        return {
            "urban_delivery": self.generate_scenario("urban_delivery"),
            "suburban_routes": self.generate_scenario("suburban_routes"),
            "emergency_rerouting": self.generate_scenario("emergency_rerouting"),
            "multi_vehicle": self.generate_scenario("multi_vehicle")
        }


# Global demo data generator instance
demo_generator = DemoDataGenerator()


def get_demo_scenario(scenario_id: str = "urban_delivery") -> OptimizationRequest:
    """
    Get a demo scenario by ID
    
    Args:
        scenario_id: Scenario identifier
        
    Returns:
        OptimizationRequest for the scenario
    """
    return demo_generator.generate_scenario(scenario_id)