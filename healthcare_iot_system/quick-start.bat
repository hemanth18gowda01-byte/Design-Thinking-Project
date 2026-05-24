@echo off
REM Healthcare IoT System - Quick Start Script (Windows)

echo.
echo 🏥 Healthcare IoT System - Quick Start
echo ======================================
echo.

REM Check Python installation
echo ✓ Checking Python installation...
python --version > nul 2>&1
if errorlevel 1 (
    echo ✗ Python is not installed. Please install Python 3.8+
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION% found
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
cd backend
python -m venv venv

echo ✓ Virtual environment created
echo.

REM Install dependencies
echo 📚 Installing dependencies...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
echo ✓ Dependencies installed
echo.

REM Setup environment file
echo ⚙️  Setting up environment configuration...
if not exist ".env" (
    copy .env.example .env
    echo ✓ .env file created. Please edit with your database credentials.
) else (
    echo ✓ .env file already exists
)
echo.

REM Database setup instructions
echo 🗄️  Database Setup Instructions:
echo 1. Make sure MySQL is running
echo 2. Run: mysql -u root -p ^< ..\database\schema.sql
echo 3. Or import the schema through MySQL Workbench
echo.

REM Show startup commands
echo 🚀 To start the application:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   venv\Scripts\activate
echo   python app/main.py
echo.
echo Terminal 2 (Patient Interface):
echo   cd frontend\patient
echo   python -m http.server 3000
echo.
echo Terminal 3 (Hospital Interface):
echo   cd frontend\hospital
echo   python -m http.server 3001
echo.
echo Terminal 4 (Pharmacy Interface):
echo   cd frontend\pharmacy
echo   python -m http.server 3002
echo.
echo Or use Docker:
echo   docker-compose up
echo.
echo ✅ Setup complete! Access the system at:
echo   - Backend API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - Patient: http://localhost:3000/templates/index.html
echo   - Hospital: http://localhost:3001/templates/index.html
echo   - Pharmacy: http://localhost:3002/templates/index.html
echo.
pause
