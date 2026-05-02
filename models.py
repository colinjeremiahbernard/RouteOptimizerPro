"""
Data models for RouteOptimizer Pro
"""
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from enum import Enum
from pydantic import BaseModel, Field


class DeliveryStatus(str, Enum):
    """Delivery status enumeration"""
    PENDING = "pending"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"


class VehicleType(str, Enum):
    """Vehicle type enumeration"""
    VAN = "van"
    TRUCK = "truck"
    BIKE = "bike"
    CAR = "car"


class Location(BaseModel):
    """Geographic location"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    
    def to_tuple(self) -> Tuple[float, float]:
        """Convert to (lat, lon) tuple"""
        return (self.latitude, self.longitude)


class TimeWindow(BaseModel):
    """Delivery time window"""
    start: datetime
    end: datetime
    
    def duration_minutes(self) -> int:
        """Get duration in minutes"""
        return int((self.end - self.start).total_seconds() / 60)
    
    def is_valid(self) -> bool:
        """Check if time window is valid"""
        return self.end > self.start


class Customer(BaseModel):
    """Customer information"""
    id: str
    name: str
    location: Location
    phone: Optional[str] = None
    email: Optional[str] = None
    preferred_time_windows: List[TimeWindow] = []
    delivery_notes: Optional[str] = None


class Package(BaseModel):
    """Package/delivery item"""
    id: str
    weight_kg: float = Field(..., gt=0)
    volume_m3: float = Field(..., gt=0)
    fragile: bool = False
    requires_signature: bool = False
    special_instructions: Optional[str] = None


class Delivery(BaseModel):
    """Delivery stop"""
    id: str
    customer: Customer
    packages: List[Package]
    time_window: TimeWindow
    service_time_minutes: int = Field(default=5, ge=1)
    priority: int = Field(default=1, ge=1, le=10)
    status: DeliveryStatus = DeliveryStatus.PENDING
    actual_delivery_time: Optional[datetime] = None
    notes: Optional[str] = None


class Vehicle(BaseModel):
    """Delivery vehicle"""
    id: str
    type: VehicleType
    capacity_kg: float = Field(..., gt=0)
    capacity_m3: float = Field(..., gt=0)
    current_location: Location
    available_from: datetime
    available_until: datetime
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    average_speed_kmh: float = Field(default=40.0, gt=0)
    cost_per_km: float = Field(default=0.5, ge=0)


class RouteStop(BaseModel):
    """A stop in a route"""
    delivery: Delivery
    arrival_time: datetime
    departure_time: datetime
    distance_from_previous_km: float = 0.0
    travel_time_from_previous_minutes: int = 0


class Route(BaseModel):
    """Optimized delivery route"""
    id: str
    vehicle: Vehicle
    stops: List[RouteStop]
    total_distance_km: float = 0.0
    total_duration_minutes: int = 0
    total_deliveries: int = 0
    estimated_cost: float = 0.0
    start_time: datetime
    end_time: datetime
    
    def calculate_metrics(self):
        """Calculate route metrics"""
        self.total_deliveries = len(self.stops)
        self.total_distance_km = sum(stop.distance_from_previous_km for stop in self.stops)
        self.total_duration_minutes = int((self.end_time - self.start_time).total_seconds() / 60)
        self.estimated_cost = self.total_distance_km * self.vehicle.cost_per_km


class TrafficCondition(BaseModel):
    """Real-time traffic information"""
    location: Location
    congestion_level: float = Field(..., ge=0, le=1)  # 0 = free flow, 1 = gridlock
    average_speed_kmh: float
    timestamp: datetime
    incidents: List[str] = []


class WeatherCondition(BaseModel):
    """Weather information"""
    location: Location
    temperature_celsius: float
    precipitation_mm: float = 0.0
    wind_speed_kmh: float = 0.0
    visibility_km: float = 10.0
    conditions: str  # e.g., "clear", "rain", "snow"
    timestamp: datetime
    
    def affects_delivery(self) -> bool:
        """Check if weather significantly affects delivery"""
        return (
            self.precipitation_mm > 5.0 or
            self.wind_speed_kmh > 50.0 or
            self.visibility_km < 1.0
        )


class OptimizationRequest(BaseModel):
    """Request for route optimization"""
    deliveries: List[Delivery]
    vehicles: List[Vehicle]
    depot_location: Location
    optimization_goal: str = "minimize_cost"  # or "minimize_time", "maximize_deliveries"
    consider_traffic: bool = True
    consider_weather: bool = True
    time_limit_seconds: int = 30


class OptimizationResult(BaseModel):
    """Result of route optimization"""
    routes: List[Route]
    unassigned_deliveries: List[Delivery] = []
    total_distance_km: float
    total_cost: float
    total_duration_minutes: int
    optimization_time_seconds: float
    success: bool
    message: Optional[str] = None
    
    def calculate_savings(self, baseline_distance_km: float) -> dict:
        """Calculate savings compared to baseline"""
        distance_saved = baseline_distance_km - self.total_distance_km
        percent_saved = (distance_saved / baseline_distance_km * 100) if baseline_distance_km > 0 else 0
        return {
            "distance_saved_km": distance_saved,
            "percent_saved": percent_saved,
            "cost_saved": distance_saved * 0.5  # Assuming $0.5 per km
        }


class PerformanceMetrics(BaseModel):
    """Performance tracking metrics"""
    date: datetime
    total_deliveries: int
    successful_deliveries: int
    failed_deliveries: int
    on_time_deliveries: int
    average_delay_minutes: float
    total_distance_km: float
    total_cost: float
    fuel_efficiency_km_per_liter: Optional[float] = None
    carbon_emissions_kg: Optional[float] = None
    
    def on_time_percentage(self) -> float:
        """Calculate on-time delivery percentage"""
        if self.total_deliveries == 0:
            return 0.0
        return (self.on_time_deliveries / self.total_deliveries) * 100
    
    def success_rate(self) -> float:
        """Calculate delivery success rate"""
        if self.total_deliveries == 0:
            return 0.0
        return (self.successful_deliveries / self.total_deliveries) * 100
