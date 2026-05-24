#!/bin/bash

# Healthcare IoT System - Quick Start Script
# This script automates the setup process

echo "🏥 Healthcare IoT System - Quick Start"
echo "======================================"
echo ""

# Check Python installation
echo "✓ Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 is not installed. Please install Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Python $PYTHON_VERSION found"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
cd backend
python3 -m venv venv

# Activate virtual environment
if [ -d "venv/bin" ]; then
    source venv/bin/activate
else
    source venv/Scripts/activate  # Windows
fi

echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "📚 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Setup environment file
echo "⚙️  Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ .env file created. Please edit with your database credentials."
else
    echo "✓ .env file already exists"
fi
echo ""

# Database setup instructions
echo "🗄️  Database Setup Instructions:"
echo "1. Make sure MySQL is running"
echo "2. Run: mysql -u root -p < ../database/schema.sql"
echo "3. Or import the schema through MySQL Workbench"
echo ""

# Show startup commands
echo "🚀 To start the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate  # On Windows: venv\\Scripts\\activate"
echo "  python app/main.py"
echo ""
echo "Terminal 2 (Patient Interface):"
echo "  cd frontend/patient"
echo "  python -m http.server 3000"
echo ""
echo "Terminal 3 (Hospital Interface):"
echo "  cd frontend/hospital"
echo "  python -m http.server 3001"
echo ""
echo "Terminal 4 (Pharmacy Interface):"
echo "  cd frontend/pharmacy"
echo "  python -m http.server 3002"
echo ""
echo "Or use Docker:"
echo "  docker-compose up"
echo ""
echo "✅ Setup complete! Access the system at:"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Patient: http://localhost:3000/templates/index.html"
echo "  - Hospital: http://localhost:3001/templates/index.html"
echo "  - Pharmacy: http://localhost:3002/templates/index.html"
echo ""
