# 🚀 Quick Start Guide - RouteOptimizer Pro

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional, but recommended)
- Google Maps API Key (optional, for real traffic data)
- OpenWeatherMap API Key (optional, for real weather data)

## Installation Methods

### Method 1: Docker (Recommended) 🐳

The easiest way to get started:

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/RouteOptimizerPro.git
cd RouteOptimizerPro

# 2. Set up environment variables
cp .env.example .env
# Edit .env with your API keys (optional for demo)

# 3. Start all services
docker-compose up

# 4. Access the application
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Dashboard: http://localhost:8501
```

That's it! The application is now running with:
- FastAPI backend on port 8000
- Streamlit dashboard on port 8501
- PostgreSQL database
- Redis cache

### Method 2: Manual Installation 💻

For development or if you prefer not to use Docker:

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/RouteOptimizerPro.git
cd RouteOptimizerPro

# 2. Create and activate virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env with your API keys (optional for demo)

# 5. Run the API server
python main.py

# 6. In a new terminal, run the dashboard
streamlit run dashboard.py
```

Access the application:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

## First Steps

### 1. Check API Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2026-05-01T19:00:00",
  "active_routes": 0,
  "config_valid": true
}
```

### 2. Try a Demo Scenario

Open your browser and go to http://localhost:8501

1. Navigate to "Route Optimization" page
2. Select a demo scenario (e.g., "Urban Delivery")
3. Click "Optimize Routes"
4. View the optimized routes on the interactive map!

### 3. Use the API Directly

```bash
# Get available demo scenarios
curl http://localhost:8000/api/v1/demo/scenarios

# Optimize a route (using Python)
python -c "
from demo_data import get_demo_scenario
import requests

scenario = get_demo_scenario('urban_delivery')
response = requests.post(
    'http://localhost:8000/api/v1/optimize',
    json=scenario.model_dump()
)
print(response.json())
"
```

## Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test file
pytest tests/test_route_optimizer.py -v
```

## API Documentation

Once the API is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Demo Scenarios

The platform includes 4 pre-built demo scenarios:

1. **Urban Delivery** (Medium)
   - 50 stops in city center
   - 5 vehicles
   - High traffic conditions

2. **Suburban Routes** (Easy)
   - 30 stops spread out
   - 3 vehicles
   - Time window constraints

3. **Emergency Re-routing** (Hard)
   - 40 stops with obstacles
   - 4 vehicles
   - Dynamic conditions

4. **Multi-Vehicle Coordination** (Expert)
   - 100 stops
   - 10 vehicles
   - Complex optimization

## Configuration

Edit `.env` file to customize:

```env
# API Keys (optional for demo)
GOOGLE_MAPS_API_KEY=your_key_here
OPENWEATHER_API_KEY=your_key_here

# Application Settings
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=True

# Optimization Parameters
MAX_VEHICLES=50
MAX_STOPS_PER_ROUTE=100
OPTIMIZATION_TIME_LIMIT_SECONDS=30

# Feature Flags
ENABLE_REAL_TIME_OPTIMIZATION=True
ENABLE_TRAFFIC_INTEGRATION=True
ENABLE_WEATHER_INTEGRATION=True
ENABLE_CUSTOMER_AVAILABILITY_LEARNING=True
```

## Troubleshooting

### Port Already in Use

```bash
# Find and kill process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Docker Issues

```bash
# Clean up and restart
docker-compose down -v
docker-compose up --build
```

## Next Steps

1. **Explore the Dashboard**: Try different scenarios and see the optimizations
2. **Read the API Docs**: http://localhost:8000/docs
3. **Check the Pitch**: See [PITCH.md](PITCH.md) for the full story
4. **Customize**: Modify scenarios in `demo_data.py`
5. **Integrate**: Use the API in your own applications

## Support

- **Documentation**: See [README.md](README.md)
- **Issues**: Open an issue on GitHub
- **Questions**: Check the API documentation

## What's Included

✅ FastAPI backend with 15+ endpoints
✅ Real-time traffic integration
✅ Weather service integration
✅ ML-powered customer learning
✅ Interactive Streamlit dashboard
✅ 4 demo scenarios
✅ Docker deployment
✅ Comprehensive tests
✅ Full API documentation

**Ready to optimize! 🚀**

---

*Made with ❤️ and Bob*