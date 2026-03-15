@echo off
REM MOMCARE Development Setup Script (Windows)
REM Initializes the project with all necessary components

echo.
echo 🚀 MOMCARE Project Setup (Windows)
echo ====================================
echo.

REM Check Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker not found. Please install Docker Desktop.
    pause
    exit /b 1
)
echo ✓ Docker found

REM Check Docker Compose
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose not found. Please update Docker Desktop.
    pause
    exit /b 1
)
echo ✓ Docker Compose found

REM Create necessary directories
echo.
echo 📁 Creating directories...
if not exist "data" mkdir data
if not exist "logs" mkdir logs
if not exist "ai\models" mkdir ai\models
if not exist "backend\logs" mkdir backend\logs
if not exist "frontend\public" mkdir frontend\public

REM Set up environment files
echo.
echo ⚙️ Setting up environment...

if not exist ".env" (
    (
        echo # Database
        echo DATABASE_URL=postgresql://momcare:momcare123@postgres:5432/momcare
        echo POSTGRES_USER=momcare
        echo POSTGRES_PASSWORD=momcare123
        echo POSTGRES_DB=momcare
        echo.
        echo # API
        echo API_HOST=0.0.0.0
        echo API_PORT=8000
        echo.
        echo # Frontend
        echo REACT_APP_API_URL=http://localhost:8000
        echo.
        echo # Environment
        echo ENVIRONMENT=development
        echo DEBUG=true
    ) > .env
    echo ✓ .env file created
) else (
    echo ⚠ .env file already exists
)

REM Start services
echo.
echo 🐳 Starting Docker services...
docker-compose down -v 2>nul
docker-compose up -d

echo.
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak

REM Print URLs
echo.
echo ✨ Setup complete!
echo.
echo 📍 Service URLs:
echo    Frontend:    http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Docs:    http://localhost:8000/docs
echo    Database:    localhost:5432
echo.
echo 📚 Next steps:
echo    1. Open http://localhost:3000 in your browser
echo    2. Register a pregnant mother
echo    3. View the CHW dashboard
echo.
echo 🛑 To stop services:
echo    docker-compose down
echo.
pause
