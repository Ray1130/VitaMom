@echo off
REM MOMCARE Application Startup Script for Windows

echo.
echo 🚀 Starting MOMCARE Stack...
echo ================================

REM Check if Docker is installed
where docker >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Docker is not installed. Please install Docker first.
    exit /b 1
)

echo ✓ Docker found

REM Check if Docker Compose is installed
where docker-compose >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo ✓ Docker Compose found

REM Create .env files if they don't exist
if not exist backend\.env (
    echo 📝 Creating backend\.env from template...
    copy backend\.env.example backend\.env
)

if not exist frontend\.env (
    echo 📝 Creating frontend\.env from template...
    copy frontend\.env.example frontend\.env
)

echo.
echo 🔨 Building images...
docker-compose build

echo.
echo 🚀 Starting services...
docker-compose up -d

echo.
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak

echo.
echo ✅ MOMCARE Stack is running!
echo ================================
echo Frontend:  http://localhost:3000
echo Backend:   http://localhost:8000
echo Database:  localhost:5432
echo ================================
echo.
echo 📖 View logs:
echo    docker-compose logs -f
echo.
echo 🛑 Stop services:
echo    docker-compose down
echo.
pause
