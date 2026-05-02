"""
Customer availability learning service
Uses ML to learn customer availability patterns and predict optimal delivery times
"""
from datetime import datetime, timedelta, time
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os

from models import Customer, TimeWindow, Delivery


class CustomerLearningService:
    """Service for learning and predicting customer availability patterns"""
    
    def __init__(self):
        self.delivery_history: Dict[str, List[Dict]] = defaultdict(list)
        self.models: Dict[str, RandomForestClassifier] = {}
        self.scalers: Dict[str, StandardScaler] = {}
        self.model_path = "data/customer_models"
        
        # Create model directory if it doesn't exist
        os.makedirs(self.model_path, exist_ok=True)
    
    def record_delivery(
        self,
        customer_id: str,
        delivery_time: datetime,
        was_successful: bool,
        was_customer_available: bool
    ):
        """
        Record a delivery attempt for learning
        
        Args:
            customer_id: Unique customer identifier
            delivery_time: When the delivery was attempted
            was_successful: Whether delivery was completed
            was_customer_available: Whether customer was available
        """
        record = {
            'timestamp': delivery_time,
            'day_of_week': delivery_time.weekday(),
            'hour': delivery_time.hour,
            'minute': delivery_time.minute,
            'was_successful': was_successful,
            'was_available': was_customer_available
        }
        
        self.delivery_history[customer_id].append(record)
        
        # Retrain model if we have enough data
        if len(self.delivery_history[customer_id]) >= 10:
            self._train_customer_model(customer_id)
    
    def predict_availability(
        self,
        customer_id: str,
        delivery_time: datetime
    ) -> float:
        """
        Predict probability that customer will be available at given time
        
        Args:
            customer_id: Unique customer identifier
            delivery_time: Proposed delivery time
            
        Returns:
            Probability (0-1) that customer will be available
        """
        # If no model exists, return default probability
        if customer_id not in self.models:
            return self._get_default_availability_probability(delivery_time)
        
        # Prepare features
        features = self._extract_features(delivery_time)
        features_scaled = self.scalers[customer_id].transform([features])
        
        # Predict probability
        probability = self.models[customer_id].predict_proba(features_scaled)[0][1]
        
        return probability
    
    def get_optimal_delivery_windows(
        self,
        customer_id: str,
        date: datetime,
        window_duration_minutes: int = 120
    ) -> List[TimeWindow]:
        """
        Get optimal delivery time windows for a customer on a specific date
        
        Args:
            customer_id: Unique customer identifier
            date: Target delivery date
            window_duration_minutes: Duration of each window
            
        Returns:
            List of TimeWindow objects sorted by availability probability
        """
        # Generate candidate time windows throughout the day
        candidate_windows = []
        start_hour = 8  # Start at 8 AM
        end_hour = 20   # End at 8 PM
        
        current_time = datetime.combine(date.date(), time(start_hour, 0))
        end_time = datetime.combine(date.date(), time(end_hour, 0))
        
        while current_time < end_time:
            window_end = current_time + timedelta(minutes=window_duration_minutes)
            
            # Calculate average availability probability for this window
            samples = 6  # Sample 6 times within the window
            probabilities = []
            
            for i in range(samples):
                sample_time = current_time + timedelta(minutes=i * window_duration_minutes // samples)
                prob = self.predict_availability(customer_id, sample_time)
                probabilities.append(prob)
            
            avg_probability = sum(probabilities) / len(probabilities)
            
            candidate_windows.append({
                'window': TimeWindow(start=current_time, end=window_end),
                'probability': avg_probability
            })
            
            # Move to next window (with 50% overlap)
            current_time += timedelta(minutes=window_duration_minutes // 2)
        
        # Sort by probability (highest first)
        candidate_windows.sort(key=lambda x: x['probability'], reverse=True)
        
        # Return top 3 windows
        return [w['window'] for w in candidate_windows[:3]]
    
    def analyze_customer_patterns(self, customer_id: str) -> Dict:
        """
        Analyze historical patterns for a customer
        
        Args:
            customer_id: Unique customer identifier
            
        Returns:
            Dictionary with pattern analysis
        """
        if customer_id not in self.delivery_history:
            return {
                "total_deliveries": 0,
                "success_rate": 0.0,
                "preferred_days": [],
                "preferred_hours": [],
                "insights": "Insufficient data for analysis"
            }
        
        history = self.delivery_history[customer_id]
        
        # Calculate success rate
        successful = sum(1 for d in history if d['was_successful'])
        success_rate = successful / len(history) if history else 0.0
        
        # Find preferred days
        day_counts = defaultdict(int)
        day_success = defaultdict(list)
        
        for delivery in history:
            day = delivery['day_of_week']
            day_counts[day] += 1
            day_success[day].append(delivery['was_available'])
        
        # Calculate success rate per day
        day_stats = []
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in range(7):
            if day in day_success:
                rate = sum(day_success[day]) / len(day_success[day])
                day_stats.append((day_names[day], rate, day_counts[day]))
        
        day_stats.sort(key=lambda x: x[1], reverse=True)
        preferred_days = [d[0] for d in day_stats[:3]]
        
        # Find preferred hours
        hour_counts = defaultdict(int)
        hour_success = defaultdict(list)
        
        for delivery in history:
            hour = delivery['hour']
            hour_counts[hour] += 1
            hour_success[hour].append(delivery['was_available'])
        
        hour_stats = []
        for hour in range(24):
            if hour in hour_success:
                rate = sum(hour_success[hour]) / len(hour_success[hour])
                hour_stats.append((hour, rate, hour_counts[hour]))
        
        hour_stats.sort(key=lambda x: x[1], reverse=True)
        preferred_hours = [f"{h[0]:02d}:00-{h[0]+1:02d}:00" for h in hour_stats[:3]]
        
        # Generate insights
        insights = []
        if success_rate > 0.8:
            insights.append("High success rate - customer is generally available")
        elif success_rate < 0.5:
            insights.append("Low success rate - consider adjusting delivery times")
        
        if preferred_days:
            insights.append(f"Best days: {', '.join(preferred_days)}")
        
        if preferred_hours:
            insights.append(f"Best hours: {', '.join(preferred_hours)}")
        
        return {
            "total_deliveries": len(history),
            "success_rate": round(success_rate * 100, 1),
            "preferred_days": preferred_days,
            "preferred_hours": preferred_hours,
            "insights": " | ".join(insights) if insights else "Continue collecting data"
        }
    
    def _train_customer_model(self, customer_id: str):
        """Train ML model for a specific customer"""
        history = self.delivery_history[customer_id]
        
        if len(history) < 10:
            return  # Need at least 10 data points
        
        # Prepare training data
        X = []
        y = []
        
        for record in history:
            features = self._extract_features(record['timestamp'])
            X.append(features)
            y.append(1 if record['was_available'] else 0)
        
        X = np.array(X)
        y = np.array(y)
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Train model
        model = RandomForestClassifier(
            n_estimators=50,
            max_depth=5,
            random_state=42
        )
        model.fit(X_scaled, y)
        
        # Store model and scaler
        self.models[customer_id] = model
        self.scalers[customer_id] = scaler
        
        # Save to disk
        self._save_model(customer_id)
    
    def _extract_features(self, dt: datetime) -> List[float]:
        """Extract features from datetime for ML model"""
        return [
            dt.weekday(),  # Day of week (0-6)
            dt.hour,  # Hour (0-23)
            dt.minute / 60.0,  # Minute as fraction of hour
            1 if dt.weekday() < 5 else 0,  # Is weekday
            1 if 9 <= dt.hour <= 17 else 0,  # Is business hours
            1 if 12 <= dt.hour <= 14 else 0,  # Is lunch time
            1 if 17 <= dt.hour <= 20 else 0,  # Is evening
        ]
    
    def _get_default_availability_probability(self, delivery_time: datetime) -> float:
        """
        Get default availability probability based on general patterns
        """
        hour = delivery_time.hour
        is_weekday = delivery_time.weekday() < 5
        
        # Higher probability during evenings and weekends
        if is_weekday:
            if 9 <= hour <= 17:
                return 0.4  # Low during work hours
            elif 17 <= hour <= 20:
                return 0.8  # High in evening
            else:
                return 0.6  # Medium otherwise
        else:
            if 10 <= hour <= 20:
                return 0.85  # High on weekends during day
            else:
                return 0.6  # Medium otherwise
    
    def _save_model(self, customer_id: str):
        """Save model and scaler to disk"""
        if customer_id in self.models:
            model_file = os.path.join(self.model_path, f"{customer_id}_model.pkl")
            scaler_file = os.path.join(self.model_path, f"{customer_id}_scaler.pkl")
            
            with open(model_file, 'wb') as f:
                pickle.dump(self.models[customer_id], f)
            
            with open(scaler_file, 'wb') as f:
                pickle.dump(self.scalers[customer_id], f)
    
    def _load_model(self, customer_id: str) -> bool:
        """Load model and scaler from disk"""
        model_file = os.path.join(self.model_path, f"{customer_id}_model.pkl")
        scaler_file = os.path.join(self.model_path, f"{customer_id}_scaler.pkl")
        
        if os.path.exists(model_file) and os.path.exists(scaler_file):
            with open(model_file, 'rb') as f:
                self.models[customer_id] = pickle.load(f)
            
            with open(scaler_file, 'rb') as f:
                self.scalers[customer_id] = pickle.load(f)
            
            return True
        
        return False


# Global customer learning service instance
customer_learning_service = CustomerLearningService()