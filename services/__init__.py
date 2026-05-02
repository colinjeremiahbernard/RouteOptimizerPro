"""
Services package for RouteOptimizer Pro
"""
try:
    from .traffic_service import traffic_service, TrafficService
    from .weather_service import weather_service, WeatherService
    from .customer_learning_service import customer_learning_service, CustomerLearningService
    
    __all__ = [
        'traffic_service',
        'TrafficService',
        'weather_service',
        'WeatherService',
        'customer_learning_service',
        'CustomerLearningService'
    ]
except ImportError as e:
    # Dependencies not installed yet - this is expected before pip install
    print(f"Note: Some service dependencies not yet installed: {e}")
    __all__ = []