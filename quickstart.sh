#!/bin/bash
# Quick start script for local development

set -e

echo "🚀 Seguros CRUD Lambda - Quick Start"
echo "===================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo "⚠️  Please edit .env with your database credentials before running tests"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
pip install -q -r requirements-dev.txt
echo "✅ Dependencies installed"

# Run tests
echo ""
echo "🧪 Running tests..."
pytest tests/ -v --cov=app --cov-report=term-missing

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env with your database credentials"
echo "  2. Run 'source venv/bin/activate' to activate the virtual environment"
echo "  3. Run 'make test' to run tests"
echo "  4. Run 'make package' to create deployment package"
echo "  5. See README.md for deployment instructions"
