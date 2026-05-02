"""
RouteOptimizer Pro - Main Application
AI-Powered Last-Mile Delivery Optimization Platform
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from typing import List, Optional
import uvicorn
from datetime import datetime

from models import (
    OptimizationRequest, OptimizationResult, Route,
    Delivery, Vehicle, PerformanceMetrics
)
from route_optimizer import RouteOptimizer
from config import config

# Initialize optimizer
optimizer = RouteOptimizer()

# Store active routes in memory (in production, use Redis/Database)
active_routes: dict[str, Route] = {}
performance_history: List[PerformanceMetrics] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    print("Starting RouteOptimizer Pro...")
    print(f"Running on {config.APP_HOST}:{config.APP_PORT}")
    
    # Validate configuration
    if not config.validate():
        print("Warning: Some API keys are missing. Real-time features may be limited.")
    
    yield
    
    # Shutdown
    print("Shutting down RouteOptimizer Pro...")


# Initialize FastAPI app
app = FastAPI(
    title="RouteOptimizer Pro",
    description="AI-Powered Last-Mile Delivery Optimization Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "RouteOptimizer Pro",
        "version": "1.0.0",
        "description": "AI-Powered Last-Mile Delivery Optimization",
        "status": "operational",
        "features": {
            "real_time_optimization": config.ENABLE_REAL_TIME_OPTIMIZATION,
            "traffic_integration": config.ENABLE_TRAFFIC_INTEGRATION,
            "weather_integration": config.ENABLE_WEATHER_INTEGRATION,
            "customer_learning": config.ENABLE_CUSTOMER_AVAILABILITY_LEARNING
        },
        "endpoints": {
            "optimize": "/api/v1/optimize",
            "routes": "/api/v1/routes",
            "metrics": "/api/v1/metrics",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_routes": len(active_routes),
        "config_valid": config.validate()
    }


@app.post("/api/v1/optimize", response_model=OptimizationResult)
async def optimize_routes(
    request: OptimizationRequest,
    background_tasks: BackgroundTasks
):
    """
    Optimize delivery routes for multiple vehicles
    
    This endpoint takes a list of deliveries and vehicles, and returns
    optimized routes that minimize cost/time while respecting constraints.
    """
    try:
        # Validate request
        if not request.deliveries:
            raise HTTPException(status_code=400, detail="No deliveries provided")
        
        if not request.vehicles:
            raise HTTPException(status_code=400, detail="No vehicles provided")
        
        # Perform optimization
        result = optimizer.optimize(request)
        
        # Store active routes
        for route in result.routes:
            active_routes[route.id] = route
        
        # Log performance metrics in background
        if result.success:
            background_tasks.add_task(log_performance_metrics, result)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")


@app.get("/api/v1/routes", response_model=List[Route])
async def get_active_routes(vehicle_id: Optional[str] = None):
    """
    Get all active routes or filter by vehicle ID
    """
    if vehicle_id:
        filtered_routes = [
            route for route in active_routes.values() 
            if route.vehicle.id == vehicle_id
        ]
        return filtered_routes
    
    return list(active_routes.values())


@app.get("/api/v1/routes/{route_id}", response_model=Route)
async def get_route(route_id: str):
    """
    Get a specific route by ID
    """
    if route_id not in active_routes:
        raise HTTPException(status_code=404, detail="Route not found")
    
    return active_routes[route_id]


@app.delete("/api/v1/routes/{route_id}")
async def delete_route(route_id: str):
    """
    Delete/complete a route
    """
    if route_id not in active_routes:
        raise HTTPException(status_code=404, detail="Route not found")
    
    del active_routes[route_id]
    return {"message": "Route deleted successfully", "route_id": route_id}


@app.get("/api/v1/metrics", response_model=List[PerformanceMetrics])
async def get_metrics(limit: int = 100):
    """
    Get performance metrics history
    """
    return performance_history[-limit:]


@app.get("/api/v1/metrics/summary")
async def get_metrics_summary():
    """
    Get aggregated performance metrics summary
    """
    if not performance_history:
        return {
            "message": "No metrics available yet",
            "total_optimizations": 0
        }
    
    recent_metrics = performance_history[-30:]  # Last 30 optimizations
    
    return {
        "total_optimizations": len(performance_history),
        "recent_optimizations": len(recent_metrics),
        "average_distance_km": sum(m.total_distance_km for m in recent_metrics) / len(recent_metrics),
        "average_cost": sum(m.total_cost for m in recent_metrics) / len(recent_metrics),
        "total_deliveries": sum(m.total_deliveries for m in recent_metrics),
        "average_success_rate": sum(m.success_rate() for m in recent_metrics) / len(recent_metrics),
        "average_on_time_percentage": sum(m.on_time_percentage() for m in recent_metrics) / len(recent_metrics)
    }


@app.post("/api/v1/routes/{route_id}/recalculate", response_model=OptimizationResult)
async def recalculate_route(
    route_id: str,
    consider_traffic: bool = True,
    consider_weather: bool = True
):
    """
    Recalculate a specific route with current real-time data
    
    This is useful when conditions change (traffic, weather, new deliveries)
    """
    if route_id not in active_routes:
        raise HTTPException(status_code=404, detail="Route not found")
    
    route = active_routes[route_id]
    
    # Create optimization request from existing route
    request = OptimizationRequest(
        deliveries=[stop.delivery for stop in route.stops],
        vehicles=[route.vehicle],
        depot_location=route.vehicle.current_location,
        consider_traffic=consider_traffic,
        consider_weather=consider_weather,
        time_limit_seconds=config.OPTIMIZATION_TIME_LIMIT_SECONDS
    )
    
    # Re-optimize
    result = optimizer.optimize(request)
    
    # Update active route
    if result.success and result.routes:
        active_routes[route_id] = result.routes[0]
    
    return result


async def log_performance_metrics(result: OptimizationResult):
    """
    Log performance metrics for tracking
    """
    total_deliveries = sum(len(route.stops) for route in result.routes)
    
    metrics = PerformanceMetrics(
        date=datetime.now(),
        total_deliveries=total_deliveries,
        successful_deliveries=total_deliveries,  # Assume all successful for now
        failed_deliveries=0,
        on_time_deliveries=total_deliveries,  # Optimistic estimate
        average_delay_minutes=0.0,
        total_distance_km=result.total_distance_km,
        total_cost=result.total_cost
    )
    
    performance_history.append(metrics)
    
    # Keep only last 1000 metrics
    if len(performance_history) > 1000:
        performance_history.pop(0)


@app.get("/api/v1/demo/scenarios")
async def get_demo_scenarios():
    """
    Get available demo scenarios for testing
    """
    return {
        "scenarios": [
            {
                "id": "urban_delivery",
                "name": "Urban Delivery",
                "description": "50 stops in city center with traffic",
                "stops": 50,
                "vehicles": 5,
                "difficulty": "medium"
            },
            {
                "id": "suburban_routes",
                "name": "Suburban Routes",
                "description": "Spread-out deliveries with time windows",
                "stops": 30,
                "vehicles": 3,
                "difficulty": "easy"
            },
            {
                "id": "emergency_rerouting",
                "name": "Emergency Re-routing",
                "description": "Handle road closures and accidents",
                "stops": 40,
                "vehicles": 4,
                "difficulty": "hard"
            },
            {
                "id": "multi_vehicle",
                "name": "Multi-Vehicle Coordination",
                "description": "Optimize 10+ vehicles simultaneously",
                "stops": 100,
                "vehicles": 10,
                "difficulty": "expert"
            }
        ]
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=config.DEBUG,
        log_level="info"
    )

