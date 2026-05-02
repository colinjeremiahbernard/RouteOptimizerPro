"""
Weather integration service
Fetches and processes weather data from OpenWeatherMap API
"""
from datetime import datetime, timedelta
from typing import Dict, Optional
import requests
from models import Location, WeatherCondition
from config import config


class WeatherService:
    """Service for fetching and processing weather data"""
    
    def __init__(self):
        self.api_key = config.OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.cache: Dict[str, WeatherCondition] = {}
        self.cache_duration = timedelta(seconds=config.WEATHER_UPDATE_INTERVAL)
    
    def get_current_weather(self, location: Location) -> WeatherCondition:
        """
        Get current weather conditions for a location
        
        Args:
            location: Geographic location
            
        Returns:
            WeatherCondition with current weather data
        """
        # Check cache first
        cache_key = f"{location.latitude},{location.longitude}"
        
        if cache_key in self.cache:
            cached = self.cache[cache_key]
            if datetime.now() - cached.timestamp < self.cache_duration:
                return cached
        
        # If no API key, return default weather
        if not self.api_key:
            return self._get_default_weather(location)
        
        try:
            # Fetch weather data
            url = f"{self.base_url}/weather"
            params = {
                "lat": location.latitude,
                "lon": location.longitude,
                "appid": self.api_key,
                "units": "metric"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Parse weather data
            weather_condition = WeatherCondition(
                location=location,
                temperature_celsius=data['main']['temp'],
                precipitation_mm=data.get('rain', {}).get('1h', 0.0) + data.get('snow', {}).get('1h', 0.0),
                wind_speed_kmh=data['wind']['speed'] * 3.6,  # Convert m/s to km/h
                visibility_km=data.get('visibility', 10000) / 1000,  # Convert m to km
                conditions=data['weather'][0]['main'].lower(),
                timestamp=datetime.now()
            )
            
            # Cache the result
            self.cache[cache_key] = weather_condition
            
            return weather_condition
            
        except Exception as e:
            print(f"Error fetching weather data: {e}")
            return self._get_default_weather(location)
    
    def get_weather_forecast(
        self,
        location: Location,
        hours_ahead: int = 24
    ) -> list[WeatherCondition]:
        """
        Get weather forecast for the next N hours
        
        Args:
            location: Geographic location
            hours_ahead: Number of hours to forecast (max 120)
            
        Returns:
            List of WeatherCondition objects for each forecast period
        """
        if not self.api_key:
            # Return default forecast
            return [self._get_default_weather(location) for _ in range(min(hours_ahead // 3, 8))]
        
        try:
            url = f"{self.base_url}/forecast"
            params = {
                "lat": location.latitude,
                "lon": location.longitude,
                "appid": self.api_key,
                "units": "metric"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            forecasts = []
            for item in data['list'][:min(hours_ahead // 3, 40)]:
                forecast = WeatherCondition(
                    location=location,
                    temperature_celsius=item['main']['temp'],
                    precipitation_mm=item.get('rain', {}).get('3h', 0.0) + item.get('snow', {}).get('3h', 0.0),
                    wind_speed_kmh=item['wind']['speed'] * 3.6,
                    visibility_km=item.get('visibility', 10000) / 1000,
                    conditions=item['weather'][0]['main'].lower(),
                    timestamp=datetime.fromtimestamp(item['dt'])
                )
                forecasts.append(forecast)
            
            return forecasts
            
        except Exception as e:
            print(f"Error fetching weather forecast: {e}")
            return [self._get_default_weather(location) for _ in range(min(hours_ahead // 3, 8))]
    
    def analyze_weather_impact(self, weather: WeatherCondition) -> Dict:
        """
        Analyze how weather conditions impact delivery operations
        
        Args:
            weather: Current weather conditions
            
        Returns:
            Dictionary with impact analysis
        """
        impact_score = 0.0
        warnings = []
        speed_reduction = 0.0
        
        # Check precipitation
        if weather.precipitation_mm > 10:
            impact_score += 0.4
            warnings.append("Heavy precipitation - expect significant delays")
            speed_reduction += 0.3
        elif weather.precipitation_mm > 5:
            impact_score += 0.2
            warnings.append("Moderate precipitation - minor delays expected")
            speed_reduction += 0.15
        
        # Check wind
        if weather.wind_speed_kmh > 60:
            impact_score += 0.3
            warnings.append("Strong winds - delivery safety concerns")
            speed_reduction += 0.2
        elif weather.wind_speed_kmh > 40:
            impact_score += 0.15
            warnings.append("Moderate winds - exercise caution")
            speed_reduction += 0.1
        
        # Check visibility
        if weather.visibility_km < 1:
            impact_score += 0.3
            warnings.append("Poor visibility - significant delays expected")
            speed_reduction += 0.25
        elif weather.visibility_km < 3:
            impact_score += 0.15
            warnings.append("Reduced visibility - minor delays expected")
            speed_reduction += 0.1
        
        # Check extreme temperatures
        if weather.temperature_celsius < -10 or weather.temperature_celsius > 40:
            impact_score += 0.1
            warnings.append("Extreme temperatures - package handling concerns")
        
        # Determine severity
        if impact_score > 0.6:
            severity = "severe"
        elif impact_score > 0.3:
            severity = "moderate"
        elif impact_score > 0.1:
            severity = "minor"
        else:
            severity = "none"
        
        return {
            "impact_score": round(impact_score, 2),
            "severity": severity,
            "speed_reduction_factor": round(speed_reduction, 2),
            "warnings": warnings,
            "affects_delivery": weather.affects_delivery(),
            "recommended_action": self._get_recommended_action(severity)
        }
    
    def _get_recommended_action(self, severity: str) -> str:
        """Get recommended action based on weather severity"""
        actions = {
            "severe": "Consider postponing non-urgent deliveries. Increase safety measures.",
            "moderate": "Adjust routes to avoid worst conditions. Allow extra time.",
            "minor": "Proceed with caution. Monitor conditions.",
            "none": "Normal operations. No special precautions needed."
        }
        return actions.get(severity, "Monitor conditions closely.")
    
    def _get_default_weather(self, location: Location) -> WeatherCondition:
        """
        Return default weather condition when API is unavailable
        """
        return WeatherCondition(
            location=location,
            temperature_celsius=20.0,
            precipitation_mm=0.0,
            wind_speed_kmh=10.0,
            visibility_km=10.0,
            conditions="clear",
            timestamp=datetime.now()
        )
    
    def get_route_weather_analysis(
        self,
        locations: list[Location],
        departure_time: Optional[datetime] = None
    ) -> Dict:
        """
        Analyze weather conditions along an entire route
        
        Args:
            locations: List of locations in the route
            departure_time: When the trip will start
            
        Returns:
            Dictionary with route weather analysis
        """
        if not locations:
            return {
                "overall_severity": "none",
                "total_warnings": 0,
                "average_impact_score": 0.0
            }
        
        weather_conditions = []
        impact_analyses = []
        
        for location in locations:
            weather = self.get_current_weather(location)
            impact = self.analyze_weather_impact(weather)
            
            weather_conditions.append(weather)
            impact_analyses.append(impact)
        
        # Calculate overall statistics
        avg_impact = sum(a['impact_score'] for a in impact_analyses) / len(impact_analyses)
        total_warnings = sum(len(a['warnings']) for a in impact_analyses)
        
        # Determine overall severity
        max_severity = max(
            (a['severity'] for a in impact_analyses),
            key=lambda s: {'none': 0, 'minor': 1, 'moderate': 2, 'severe': 3}.get(s, 0)
        )
        
        return {
            "overall_severity": max_severity,
            "average_impact_score": round(avg_impact, 2),
            "total_warnings": total_warnings,
            "conditions": weather_conditions,
            "impact_analyses": impact_analyses,
            "recommendation": self._get_recommended_action(max_severity)
        }
    
    def clear_cache(self):
        """Clear the weather data cache"""
        self.cache.clear()


# Global weather service instance
weather_service = WeatherService()