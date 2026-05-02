# 📦 Installation Guide - RouteOptimizer Pro

## Understanding Import Errors

**Important:** If you see red import errors in your IDE before installation, this is **completely normal**! The dependencies haven't been installed yet. These errors will disappear after running the installation steps below.

## Prerequisites

- **Python 3.11 or higher**
- **pip** (Python package manager)
- **Git** (for cloning the repository)
- **Docker** (optional, but recommended)

## Installation Methods

### Method 1: Automated Installation (Recommended)

#### On Windows:
```bash
# Double-click install.bat or run:
install.bat
```

#### On macOS/Linux:
```bash
# Make script executable
chmod +x install.sh

# Run installation
./install.sh
```

### Method 2: Manual Installation

#### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/RouteOptimizerPro.git
cd RouteOptimizerPro
```

#### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
# Upgrade pip first
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

This will install:
- FastAPI & Uvicorn (API framework)
- Google OR-Tools (optimization engine)
- scikit-learn (machine learning)
- Streamlit (dashboard)
- googlemaps (traffic data)
- requests (HTTP client)
- And all other dependencies

#### Step 4: Setup Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys (optional for demo)
# You can use any text editor
```

#### Step 5: Create Data Directories
```bash
mkdir -p data/customer_models
```

### Method 3: Docker (Easiest)

```bash
# Clone repository
git clone https://github.com/yourusername/RouteOptimizerPro.git
cd RouteOptimizerPro

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up
```

That's it! Everything is configured automatically.

## Verifying Installation

### Check Python Version
```bash
python --version
# Should show Python 3.11 or higher
```

### Check Installed Packages
```bash
pip list
# Should show all packages from requirements.txt
```

### Test Import
```bash
python -c "import fastapi; import ortools; import sklearn; print('✅ All imports successful!')"
```

## Running the Application

### Start API Server
```bash
# Make sure virtual environment is activated
python main.py
```

Expected output:
```
🚀 Starting RouteOptimizer Pro...
📍 Running on 0.0.0.0:8000
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Start Dashboard (in new terminal)
```bash
# Activate virtual environment first
streamlit run dashboard.py
```

Expected output:
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

### Access Application
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501

## Troubleshooting

### Import Errors in IDE

**Problem:** Red squiggly lines under imports
**Solution:** 
1. Make sure you've run `pip install -r requirements.txt`
2. Select the correct Python interpreter in your IDE
3. In VS Code: `Ctrl+Shift+P` → "Python: Select Interpreter" → Choose `venv`

### Module Not Found Errors

**Problem:** `ModuleNotFoundError: No module named 'fastapi'`
**Solution:**
```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Port Already in Use

**Problem:** `Address already in use`
**Solution:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

### Permission Denied (Linux/macOS)

**Problem:** Cannot execute install.sh
**Solution:**
```bash
chmod +x install.sh
./install.sh
```

### Docker Issues

**Problem:** Docker containers won't start
**Solution:**
```bash
# Clean up and rebuild
docker-compose down -v
docker-compose up --build
```

## IDE Configuration

### VS Code

1. Install Python extension
2. Select interpreter: `Ctrl+Shift+P` → "Python: Select Interpreter"
3. Choose `./venv/bin/python` (or `.\venv\Scripts\python.exe` on Windows)
4. Reload window: `Ctrl+Shift+P` → "Developer: Reload Window"

### PyCharm

1. Go to Settings → Project → Python Interpreter
2. Click gear icon → Add
3. Select "Existing environment"
4. Choose `venv/bin/python` (or `venv\Scripts\python.exe` on Windows)
5. Click OK

## Environment Variables

Edit `.env` file with your API keys:

```env
# Optional - for real traffic data
GOOGLE_MAPS_API_KEY=your_key_here

# Optional - for real weather data
OPENWEATHER_API_KEY=your_key_here

# Application settings (defaults work fine)
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=True
```

**Note:** The application works without API keys using simulated data for demos!

## Testing Installation

```bash
# Run tests
pytest tests/ -v

# Should see all tests passing
```

## Next Steps

1. ✅ Installation complete
2. 📖 Read [QUICKSTART.md](QUICKSTART.md) for usage guide
3. 🎯 Try demo scenarios in the dashboard
4. 📚 Check API docs at http://localhost:8000/docs

## Getting Help

- Check [QUICKSTART.md](QUICKSTART.md) for usage
- Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for technical details
- Review [PITCH.md](PITCH.md) for project overview

## Summary

After installation, you should have:
- ✅ Virtual environment with all dependencies
- ✅ Environment configuration file
- ✅ Data directories created
- ✅ No import errors in IDE
- ✅ Application ready to run

**Ready to optimize! 🚀**

---

*Made with ❤️ and Bob*