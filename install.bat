@echo off
REM Installation script for RouteOptimizer Pro (Windows)

echo 🚀 Installing RouteOptimizer Pro...
echo.

REM Check Python version
python --version
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo ✓ Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Create data directory
echo.
echo 📁 Creating data directories...
if not exist "data\customer_models" mkdir data\customer_models

REM Copy environment file
echo.
echo ⚙️  Setting up environment...
if not exist ".env" (
    copy .env.example .env
    echo ✓ Created .env file (please edit with your API keys)
) else (
    echo ✓ .env file already exists
)

echo.
echo ✅ Installation complete!
echo.
echo Next steps:
echo 1. Edit .env file with your API keys (optional for demo)
echo 2. Run: venv\Scripts\activate
echo 3. Run: python main.py
echo 4. Open: http://localhost:8000
echo.
echo Or use Docker:
echo   docker-compose up
echo.
echo Happy optimizing! 🎯
echo.
pause

REM Made with Bob

@REM Made with Bob
