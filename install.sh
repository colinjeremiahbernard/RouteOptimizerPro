#!/bin/bash
# Installation script for RouteOptimizer Pro

echo "🚀 Installing RouteOptimizer Pro..."
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create data directory
echo ""
echo "📁 Creating data directories..."
mkdir -p data/customer_models

# Copy environment file
echo ""
echo "⚙️  Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env file (please edit with your API keys)"
else
    echo "✓ .env file already exists"
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys (optional for demo)"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python main.py"
echo "4. Open: http://localhost:8000"
echo ""
echo "Or use Docker:"
echo "  docker-compose up"
echo ""
echo "Happy optimizing! 🎯"

# Made with Bob