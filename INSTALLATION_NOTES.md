# Installation Notes

## Current Status

The project is being installed with the following approach:

### Dependencies Being Installed

✅ **Core Framework**
- FastAPI (API framework)
- Uvicorn (ASGI server)
- Pydantic (data validation)
- python-dotenv (environment variables)

✅ **Optimization & Routing**
- OR-Tools (Google's optimization library)
- NumPy (numerical computing)
- SciPy (scientific computing)

✅ **Geospatial & Mapping**
- geopy (geocoding)
- folium (map visualization)
- shapely (geometric operations)

✅ **Real-Time Data**
- googlemaps (traffic data)
- requests (HTTP client)

✅ **AI/ML**
- scikit-learn (machine learning)
- pandas (data analysis)

✅ **Visualization**
- plotly (interactive charts)
- streamlit (dashboard framework)
- streamlit-folium (map integration)

✅ **Testing**
- pytest (testing framework)
- pytest-asyncio (async testing)

### Database Dependencies (Optional)

The following are commented out in requirements.txt as they require additional system dependencies:

- ❌ psycopg2-binary (requires PostgreSQL)
- ❌ redis (requires Redis server)

These are only needed for production deployment with Docker. The application works fine without them for development and demos.

### Known Issues & Solutions

#### Issue 1: Import Errors Before Installation
**Problem:** Red squiggly lines in IDE before running `pip install`
**Solution:** This is normal! Run the installation and they will disappear.

#### Issue 2: scikit-learn Build Errors
**Problem:** Older versions need C++ compiler
**Solution:** Updated to scikit-learn>=1.5.0 which has pre-built wheels

#### Issue 3: psycopg2-binary Build Errors
**Problem:** Requires PostgreSQL development libraries
**Solution:** Commented out for local development, use Docker for full stack

#### Issue 4: shapely Build Errors
**Problem:** Older versions need compilation
**Solution:** Updated to shapely>=2.0.0 with pre-built wheels

### Installation Commands

**Recommended (Windows):**
```bash
install.bat
```

**Recommended (macOS/Linux):**
```bash
chmod +x install.sh
./install.sh
```

**Manual:**
```bash
pip install -r requirements.txt
```

**Docker (Full Stack):**
```bash
docker-compose up
```

### After Installation

Once installation completes, all import errors should be resolved. You can verify by:

```bash
python -c "import fastapi, ortools, sklearn, streamlit; print('✅ All imports successful!')"
```

### Running the Application

```bash
# Start API
python main.py

# Start Dashboard (in new terminal)
streamlit run dashboard.py
```

Access at:
- API: http://localhost:8000
- Dashboard: http://localhost:8501

---

*Installation in progress...*