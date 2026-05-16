# pylint: disable=broad-exception-caught
"""
Real-time traffic integration service
Fetches and processes traffic data from Google Maps API
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import googlemaps
from models import Location, TrafficCondition
from config import config


class TrafficService:
    """Service for fetching and processing real-time traffic data"""
    
    def __init__(self):
        self.client = None
        self.cache: Dict[str, TrafficCondition] = {}
        self.cache_duration = timedelta(seconds=config.TRAFFIC_UPDATE_INTERVAL)
        
        if config.GOOGLE_MAPS_API_KEY:
            try:
                self.client = googlemaps.Client(key=config.GOOGLE_MAPS_API_KEY)
            except Exception as e:
                print(f"Warning: Failed to initialize Google Maps client: {e}")
    
    def get_traffic_conditions(
        self, 
        origin: Location, 
        destination: Location,
        departure_time: Optional[datetime] = None
    ) -> TrafficCondition:
        """
        Get traffic conditions between two locations
        
        Args:
            origin: Starting location
            destination: Ending location
            departure_time: When the trip will start (default: now)
            
        Returns:
            TrafficCondition with current traffic data
        """
        # Check cache first
        cache_key = f"{origin.latitude},{origin.longitude}-{destination.latitude},{destination.longitude}"
        
        if cache_key in self.cache:
            cached = self.cache[cache_key]
            if datetime.now() - cached.timestamp < self.cache_duration:
                return cached
        
        # If no API client, return default traffic condition
        if not self.client:
            return self._get_default_traffic_condition(origin, destination)
        
        try:
            # Get directions with traffic
            if departure_time is None:
                departure_time = datetime.now()
            
            directions = self.client.directions( # type: ignore
                origin=(origin.latitude, origin.longitude),
                destination=(destination.latitude, destination.longitude),
                mode="driving",
                departure_time=departure_time,
                traffic_model="best_guess"
            )
            
            if not directions:
                return self._get_default_traffic_condition(origin, destination)
            
            # Extract traffic information
            leg = directions[0]['legs'][0]
            duration = leg['duration']['value']  # seconds
            duration_in_traffic = leg.get('duration_in_traffic', {}).get('value', duration)
            
            # Calculate congestion level (0 = free flow, 1 = gridlock)
            congestion_ratio = duration_in_traffic / duration if duration > 0 else 1.0
            congestion_level = min(1.0, max(0.0, (congestion_ratio - 1.0) * 2))
            
            # Calculate average speed
            distance_km = leg['distance']['value'] / 1000
            time_hours = duration_in_traffic / 3600
            average_speed = distance_km / time_hours if time_hours > 0 else 40.0
            
            # Check for incidents
            incidents = []
            if 'warnings' in directions[0]:
                incidents = directions[0]['warnings']
            
            traffic_condition = TrafficCondition(
                location=origin,
                congestion_level=congestion_level,
                average_speed_kmh=average_speed,
                timestamp=datetime.now(),
                incidents=incidents
            )
            
            # Cache the result
            self.cache[cache_key] = traffic_condition
            
            return traffic_condition
            
        except Exception as e:
            print(f"Error fetching traffic data: {e}")
            return self._get_default_traffic_condition(origin, destination)
    
    def get_route_traffic_analysis(
        self,
        waypoints: List[Location],
        departure_time: Optional[datetime] = None
    ) -> Dict:
        """
        Analyze traffic conditions for an entire route
        
        Args:
            waypoints: List of locations in the route
            departure_time: When the trip will start
            
        Returns:
            Dictionary with traffic analysis
        """
        if len(waypoints) < 2:
            return {
                "total_segments": 0,
                "average_congestion": 0.0,
                "high_traffic_segments": 0,
                "estimated_delay_minutes": 0
            }
        
        traffic_conditions = []
        current_time = departure_time or datetime.now()
        
        for i in range(len(waypoints) - 1):
            condition = self.get_traffic_conditions(
                waypoints[i],
                waypoints[i + 1],
                current_time
            )
            traffic_conditions.append(condition)
            
            # Update current time for next segment
            # Estimate 5 minutes per segment + service time
            current_time += timedelta(minutes=10)
        
        # Calculate statistics
        avg_congestion = sum(c.congestion_level for c in traffic_conditions) / len(traffic_conditions)
        high_traffic_segments = sum(1 for c in traffic_conditions if c.congestion_level > 0.6)
        
        # Estimate delay based on congestion
        estimated_delay = sum(
            c.congestion_level * 10  # 10 minutes delay per high congestion segment
            for c in traffic_conditions
        )
        
        return {
            "total_segments": len(traffic_conditions),
            "average_congestion": round(avg_congestion, 2),
            "high_traffic_segments": high_traffic_segments,
            "estimated_delay_minutes": int(estimated_delay),
            "conditions": traffic_conditions
        }
    
    def _get_default_traffic_condition(
        self,
        origin: Location,
        destination: Location
    ) -> TrafficCondition:
        """
        Return default traffic condition when API is unavailable
        """
        return TrafficCondition(
            location=origin,
            congestion_level=0.3,  # Assume moderate traffic
            average_speed_kmh=40.0,
            timestamp=datetime.now(),
            incidents=[]
        )
    
    def get_optimal_departure_time(
        self,
        origin: Location,
        destination: Location,
        time_window_start: datetime,
        time_window_end: datetime
    ) -> datetime:
        """
        Find the optimal departure time within a time window to minimize traffic
        
        Args:
            origin: Starting location
            destination: Ending location
            time_window_start: Earliest possible departure
            time_window_end: Latest possible departure
            
        Returns:
            Optimal departure time
        """
        if not self.client:
            return time_window_start
        
        # Sample traffic at different times
        sample_times = []
        current = time_window_start
        interval = timedelta(minutes=30)
        
        while current <= time_window_end:
            sample_times.append(current)
            current += interval
        
        # Get traffic for each sample time
        best_time = time_window_start
        best_congestion = float('inf')
        
        for sample_time in sample_times:
            condition = self.get_traffic_conditions(origin, destination, sample_time)
            if condition.congestion_level < best_congestion:
                best_congestion = condition.congestion_level
                best_time = sample_time
        
        return best_time
    
    def clear_cache(self):
        """Clear the traffic data cache"""
        self.cache.clear()


# Global traffic service instance
traffic_service = TrafficService()