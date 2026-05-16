"""
Core route optimization engine using OR-Tools
"""
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

from models import (
    Customer, Package, Delivery, Vehicle, Route, RouteStop, Location,OptimizationRequest, OptimizationResult
)


class RouteOptimizer:
    """Advanced route optimization using Google OR-Tools"""
    
    def __init__(self):
        self.distance_matrix: Optional[np.ndarray] = None
        self.time_matrix: Optional[np.ndarray] = None
        
    def optimize(self, request: OptimizationRequest) -> OptimizationResult:
        """
        Optimize delivery routes for multiple vehicles
        
        Args:
            request: Optimization request with deliveries and vehicles
            
        Returns:
            OptimizationResult with optimized routes
        """
        start_time = datetime.now()
        
        try:
            # Prepare data
            data = self._prepare_data(request)
            
            # Create routing model
            manager = pywrapcp.RoutingIndexManager(
                len(data['distance_matrix']),
                len(request.vehicles),
                data['depot']
            )
            routing = pywrapcp.RoutingModel(manager)
            
            # Define cost callback
            def distance_callback(from_index, to_index):
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                return data['distance_matrix'][from_node][to_node]
            
            transit_callback_index = routing.RegisterTransitCallback(distance_callback)
            routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
            
            # Add capacity constraints
            self._add_capacity_constraints(routing, manager, data, request)
            
            # Add time window constraints
            self._add_time_window_constraints(routing, manager, data, request)
            
            # Set search parameters
            search_parameters = pywrapcp.DefaultRoutingSearchParameters()
            search_parameters.first_solution_strategy = (
                routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
            )
            search_parameters.local_search_metaheuristic = (
                routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
            )
            search_parameters.time_limit.seconds = request.time_limit_seconds
            
            # Solve
            solution = routing.SolveWithParameters(search_parameters)
            
            if solution:
                routes = self._extract_routes(
                    manager, routing, solution, request, data
                )
                
                optimization_time = (datetime.now() - start_time).total_seconds()
                
                return OptimizationResult(
                    routes=routes,
                    unassigned_deliveries=[],
                    total_distance_km=sum(r.total_distance_km for r in routes),
                    total_cost=sum(r.estimated_cost for r in routes),
                    total_duration_minutes=sum(r.total_duration_minutes for r in routes),
                    optimization_time_seconds=optimization_time,
                    success=True,
                    message="Optimization completed successfully"
                )
            else:
                return OptimizationResult(
                    routes=[],
                    unassigned_deliveries=request.deliveries,
                    total_distance_km=0,
                    total_cost=0,
                    total_duration_minutes=0,
                    optimization_time_seconds=(datetime.now() - start_time).total_seconds(),
                    success=False,
                    message="No solution found"
                )
                
        except Exception as e:
            return OptimizationResult(
                routes=[],
                unassigned_deliveries=request.deliveries,
                total_distance_km=0,
                total_cost=0,
                total_duration_minutes=0,
                optimization_time_seconds=(datetime.now() - start_time).total_seconds(),
                success=False,
                message=f"Optimization failed: {str(e)}"
            )
    
    def _prepare_data(self, request: OptimizationRequest) -> Dict:
        """Prepare data structures for optimization"""
        # Create list of all locations (depot + deliveries)
        locations = [request.depot_location]
        locations.extend([d.customer.location for d in request.deliveries])
        
        # Calculate distance matrix
        n = len(locations)
        distance_matrix = np.zeros((n, n))
        time_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    dist = self._calculate_distance(locations[i], locations[j])
                    distance_matrix[i][j] = int(dist * 1000)  # Convert to meters
                    # Assume average speed of 40 km/h
                    time_matrix[i][j] = int((dist / 40) * 60)  # Convert to minutes
        
        # Prepare demands (package weights)
        demands = [0]  # Depot has no demand
        demands.extend([
            int(sum([p.weight_kg for p in d.packages]))
            for d in request.deliveries
        ])
        
        # Vehicle capacities
        vehicle_capacities = [int(v.capacity_kg) for v in request.vehicles]
        
        return {
            'distance_matrix': distance_matrix.astype(int),
            'time_matrix': time_matrix.astype(int),
            'demands': demands,
            'vehicle_capacities': vehicle_capacities,
            'depot': 0,
            'num_vehicles': len(request.vehicles),
            'locations': locations
        }
    
    def _calculate_distance(self, loc1: Location, loc2: Location) -> float:
        """
        Calculate distance between two locations using Haversine formula
        
        Returns:
            Distance in kilometers
        """
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Earth's radius in kilometers
        
        lat1, lon1 = radians(loc1.latitude), radians(loc1.longitude)
        lat2, lon2 = radians(loc2.latitude), radians(loc2.longitude)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c
    
    def _add_capacity_constraints(
        self, 
        routing: pywrapcp.RoutingModel,
        manager: pywrapcp.RoutingIndexManager,
        data: Dict,
        request: OptimizationRequest
    ):
        """Add vehicle capacity constraints"""
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return data['demands'][from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            data['vehicle_capacities'],
            True,  # start cumul to zero
            'Capacity'
        )
    
    def _add_time_window_constraints(
        self,
        routing: pywrapcp.RoutingModel,
        manager: pywrapcp.RoutingIndexManager,
        data: Dict,
        request: OptimizationRequest
    ):
        """Add time window constraints"""
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return data['time_matrix'][from_node][to_node]
        
        time_callback_index = routing.RegisterTransitCallback(time_callback)
        
        # Add time dimension
        routing.AddDimension(
            time_callback_index,
            30,  # allow waiting time
            180,  # maximum time per vehicle (3 hours)
            False,  # Don't force start cumul to zero
            'Time'
        )
        
        time_dimension = routing.GetDimensionOrDie('Time')
        
        # Add time window constraints for each delivery
        for i, delivery in enumerate(request.deliveries):
            index = manager.NodeToIndex(i + 1)  # +1 because depot is 0
            start_minutes = int((delivery.time_window.start - datetime.now()).total_seconds() / 60)
            end_minutes = int((delivery.time_window.end - datetime.now()).total_seconds() / 60)
            time_dimension.CumulVar(index).SetRange(max(0, start_minutes), max(0, end_minutes))
    
    def _extract_routes(
        self,
        manager: pywrapcp.RoutingIndexManager,
        routing: pywrapcp.RoutingModel,
        solution,
        request: OptimizationRequest,
        data: Dict
    ) -> List[Route]:
        """Extract routes from solution"""
        routes = []
        
        for vehicle_id in range(len(request.vehicles)):
            route_stops = []
            index = routing.Start(vehicle_id)
            route_distance = 0
            current_time = request.vehicles[vehicle_id].available_from
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                
                if node_index > 0:  # Skip depot
                    delivery = request.deliveries[node_index - 1]
                    
                    # Calculate travel time from previous stop
                    previous_index = manager.IndexToNode(routing.Start(vehicle_id) if len(route_stops) == 0 else index)
                    travel_time = data['time_matrix'][previous_index][node_index]
                    distance = data['distance_matrix'][previous_index][node_index] / 1000  # Convert to km
                    
                    arrival_time = current_time + timedelta(minutes=int(travel_time))
                    departure_time = arrival_time + timedelta(minutes=int(delivery.service_time_minutes))  # type: ignore
                    
                    route_stop = RouteStop(
                        delivery=delivery,
                        arrival_time=arrival_time,
                        departure_time=departure_time,
                        distance_from_previous_km=distance,
                        travel_time_from_previous_minutes=travel_time
                    )
                    route_stops.append(route_stop)
                    
                    route_distance += distance
                    current_time = departure_time
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
            
            if route_stops:
                route = Route(
                    id=f"route_{vehicle_id}",
                    vehicle=request.vehicles[vehicle_id],
                    stops=route_stops,
                    total_distance_km=route_distance,
                    start_time=request.vehicles[vehicle_id].available_from,
                    end_time=current_time
                )
                route.calculate_metrics()
                routes.append(route)
        
        return routes

