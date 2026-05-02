"""
Unit tests for RouteOptimizer Pro
"""
import pytest
from datetime import datetime, timedelta
from models import (
    Location, Customer, Package, Delivery, Vehicle,
    TimeWindow, VehicleType, OptimizationRequest
)
from route_optimizer import RouteOptimizer


class TestRouteOptimizer:
    """Test suite for route optimization"""
    
    @pytest.fixture
    def depot_location(self):
        """Fixture for depot location"""
        return Location(latitude=40.7128, longitude=-74.0060, address="Depot")
    
    @pytest.fixture
    def sample_customer(self):
        """Fixture for sample customer"""
        return Customer(
            id="cust_1",
            name="John Doe",
            location=Location(latitude=40.7580, longitude=-73.9855, address="Times Square"),
            phone="+1-555-1234",
            email="john@example.com"
        )
    
    @pytest.fixture
    def sample_package(self):
        """Fixture for sample package"""
        return Package(
            id="pkg_1",
            weight_kg=5.0,
            volume_m3=0.01,
            fragile=False,
            requires_signature=True
        )
    
    @pytest.fixture
    def sample_delivery(self, sample_customer, sample_package):
        """Fixture for sample delivery"""
        now = datetime.now()
        return Delivery(
            id="del_1",
            customer=sample_customer,
            packages=[sample_package],
            time_window=TimeWindow(
                start=now + timedelta(hours=1),
                end=now + timedelta(hours=4)
            ),
            service_time_minutes=5,
            priority=5
        )
    
    @pytest.fixture
    def sample_vehicle(self, depot_location):
        """Fixture for sample vehicle"""
        now = datetime.now()
        return Vehicle(
            id="vehicle_1",
            type=VehicleType.VAN,
            capacity_kg=1000,
            capacity_m3=10,
            current_location=depot_location,
            available_from=now,
            available_until=now + timedelta(hours=8),
            driver_name="Driver 1",
            average_speed_kmh=40.0,
            cost_per_km=0.5
        )
    
    def test_optimizer_initialization(self):
        """Test optimizer can be initialized"""
        optimizer = RouteOptimizer()
        assert optimizer is not None
        assert optimizer.distance_matrix is None
        assert optimizer.time_matrix is None
    
    def test_distance_calculation(self, depot_location):
        """Test Haversine distance calculation"""
        optimizer = RouteOptimizer()
        
        loc1 = depot_location
        loc2 = Location(latitude=40.7580, longitude=-73.9855)
        
        distance = optimizer._calculate_distance(loc1, loc2)
        
        assert distance > 0
        assert distance < 10  # Should be less than 10km for these NYC locations
    
    def test_optimization_with_single_delivery(
        self,
        depot_location,
        sample_delivery,
        sample_vehicle
    ):
        """Test optimization with a single delivery"""
        optimizer = RouteOptimizer()
        
        request = OptimizationRequest(
            deliveries=[sample_delivery],
            vehicles=[sample_vehicle],
            depot_location=depot_location,
            optimization_goal="minimize_cost",
            time_limit_seconds=10
        )
        
        result = optimizer.optimize(request)
        
        assert result.success
        assert len(result.routes) > 0
        assert result.total_distance_km > 0
        assert result.total_cost > 0
    
    def test_optimization_with_multiple_deliveries(
        self,
        depot_location,
        sample_customer,
        sample_package,
        sample_vehicle
    ):
        """Test optimization with multiple deliveries"""
        optimizer = RouteOptimizer()
        
        # Create multiple deliveries
        now = datetime.now()
        deliveries = []
        
        for i in range(5):
            customer = Customer(
                id=f"cust_{i}",
                name=f"Customer {i}",
                location=Location(
                    latitude=40.7128 + (i * 0.01),
                    longitude=-74.0060 + (i * 0.01)
                )
            )
            
            delivery = Delivery(
                id=f"del_{i}",
                customer=customer,
                packages=[sample_package],
                time_window=TimeWindow(
                    start=now + timedelta(hours=1),
                    end=now + timedelta(hours=6)
                ),
                service_time_minutes=5,
                priority=5
            )
            deliveries.append(delivery)
        
        request = OptimizationRequest(
            deliveries=deliveries,
            vehicles=[sample_vehicle],
            depot_location=depot_location,
            time_limit_seconds=15
        )
        
        result = optimizer.optimize(request)
        
        assert result.success
        assert len(result.routes) > 0
        assert result.routes[0].total_deliveries == 5


class TestModels:
    """Test suite for data models"""
    
    def test_location_to_tuple(self):
        """Test location conversion to tuple"""
        loc = Location(latitude=40.7128, longitude=-74.0060)
        assert loc.to_tuple() == (40.7128, -74.0060)
    
    def test_time_window_validation(self):
        """Test time window validation"""
        now = datetime.now()
        
        # Valid time window
        valid_window = TimeWindow(
            start=now,
            end=now + timedelta(hours=2)
        )
        assert valid_window.is_valid()
        
        # Invalid time window
        invalid_window = TimeWindow(
            start=now + timedelta(hours=2),
            end=now
        )
        assert not invalid_window.is_valid()
    
    def test_time_window_duration(self):
        """Test time window duration calculation"""
        now = datetime.now()
        window = TimeWindow(
            start=now,
            end=now + timedelta(hours=2)
        )
        assert window.duration_minutes() == 120
    
    def test_route_metrics_calculation(self):
        """Test route metrics calculation"""
        from models import Route, RouteStop
        
        depot_location = Location(latitude=40.7128, longitude=-74.0060, address="Depot")
        now = datetime.now()
        vehicle = Vehicle(
            id="v1",
            type=VehicleType.VAN,
            capacity_kg=1000,
            capacity_m3=10,
            current_location=depot_location,
            available_from=now,
            available_until=now + timedelta(hours=8),
            cost_per_km=0.5
        )
        
        customer = Customer(
            id="c1",
            name="Test Customer",
            location=Location(latitude=40.7580, longitude=-73.9855)
        )
        
        delivery = Delivery(
            id="d1",
            customer=customer,
            packages=[Package(id="p1", weight_kg=5.0, volume_m3=0.01)],
            time_window=TimeWindow(start=now, end=now + timedelta(hours=2)),
            service_time_minutes=5
        )
        
        stop = RouteStop(
            delivery=delivery,
            arrival_time=now + timedelta(minutes=30),
            departure_time=now + timedelta(minutes=35),
            distance_from_previous_km=5.0,
            travel_time_from_previous_minutes=30
        )
        
        route = Route(
            id="r1",
            vehicle=vehicle,
            stops=[stop],
            start_time=now,
            end_time=now + timedelta(hours=1)
        )
        
        route.calculate_metrics()
        
        assert route.total_deliveries == 1
        assert route.total_distance_km == 5.0
        assert route.estimated_cost == 2.5  # 5km * 0.5


class TestDemoData:
    """Test suite for demo data generation"""
    
    def test_demo_generator_initialization(self):
        """Test demo data generator can be initialized"""
        from demo_data import DemoDataGenerator
        
        generator = DemoDataGenerator()
        assert generator is not None
    
    def test_generate_location_near(self):
        """Test location generation near a point"""
        from demo_data import DemoDataGenerator
        
        generator = DemoDataGenerator()
        center = Location(latitude=40.7128, longitude=-74.0060)
        
        new_location = generator.generate_location_near(center, max_distance_km=5.0)
        
        assert new_location is not None
        assert abs(new_location.latitude - center.latitude) < 0.1
        assert abs(new_location.longitude - center.longitude) < 0.1
    
    def test_generate_scenario(self):
        """Test scenario generation"""
        from demo_data import get_demo_scenario
        
        scenario = get_demo_scenario("urban_delivery")
        
        assert scenario is not None
        assert len(scenario.deliveries) > 0
        assert len(scenario.vehicles) > 0
        assert scenario.depot_location is not None