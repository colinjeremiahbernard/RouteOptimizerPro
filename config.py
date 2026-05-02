"""
Configuration management for RouteOptimizer Pro
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration"""
    
    # API Keys
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    OPENWEATHER_API_KEY: str = os.getenv("OPENWEATHER_API_KEY", "")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/routeoptimizer")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Application
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # Optimization Parameters
    MAX_VEHICLES: int = int(os.getenv("MAX_VEHICLES", "50"))
    MAX_STOPS_PER_ROUTE: int = int(os.getenv("MAX_STOPS_PER_ROUTE", "100"))
    OPTIMIZATION_TIME_LIMIT_SECONDS: int = int(os.getenv("OPTIMIZATION_TIME_LIMIT_SECONDS", "30"))
    
    # Update Intervals (seconds)
    TRAFFIC_UPDATE_INTERVAL: int = int(os.getenv("TRAFFIC_UPDATE_INTERVAL", "300"))
    WEATHER_UPDATE_INTERVAL: int = int(os.getenv("WEATHER_UPDATE_INTERVAL", "600"))
    ROUTE_RECALCULATION_INTERVAL: int = int(os.getenv("ROUTE_RECALCULATION_INTERVAL", "180"))
    
    # Performance Thresholds
    MAX_ROUTE_DURATION_HOURS: int = int(os.getenv("MAX_ROUTE_DURATION_HOURS", "10"))
    MAX_DELIVERY_DELAY_MINUTES: int = int(os.getenv("MAX_DELIVERY_DELAY_MINUTES", "30"))
    TARGET_ON_TIME_PERCENTAGE: int = int(os.getenv("TARGET_ON_TIME_PERCENTAGE", "95"))
    
    # Feature Flags
    ENABLE_REAL_TIME_OPTIMIZATION: bool = os.getenv("ENABLE_REAL_TIME_OPTIMIZATION", "True").lower() == "true"
    ENABLE_CUSTOMER_AVAILABILITY_LEARNING: bool = os.getenv("ENABLE_CUSTOMER_AVAILABILITY_LEARNING", "True").lower() == "true"
    ENABLE_WEATHER_INTEGRATION: bool = os.getenv("ENABLE_WEATHER_INTEGRATION", "True").lower() == "true"
    ENABLE_TRAFFIC_INTEGRATION: bool = os.getenv("ENABLE_TRAFFIC_INTEGRATION", "True").lower() == "true"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration"""
        missing_keys = []
        if not cls.GOOGLE_MAPS_API_KEY:
            missing_keys.append("GOOGLE_MAPS_API_KEY")
        if not cls.OPENWEATHER_API_KEY:
            missing_keys.append("OPENWEATHER_API_KEY")
        
        if missing_keys:
            print(f"Warning: Missing API keys: {', '.join(missing_keys)}. Real-time features may be limited.")
        
        return True


# Create global config instance
config = Config()
