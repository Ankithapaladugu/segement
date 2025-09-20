@echo off
echo 🚢 Starting Cruise Ship Proxy System
echo ==================================

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker and try again.
    pause
    exit /b 1
)

REM Build and start services
echo 🔨 Building and starting services...
docker-compose up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check if services are running
docker-compose ps | findstr "Up" >nul
if %errorlevel% equ 0 (
    echo ✅ Services are running!
    echo.
    echo 🌐 Ship Proxy is available at: http://localhost:8080
    echo 🌐 Offshore Proxy is available at: localhost:9999
    echo.
    echo 🧪 Test the proxy with:
    echo    curl.exe -x http://localhost:8080 http://httpforever.com/
    echo.
    echo 📊 Run the test suite with:
    echo    python test_proxy.py
    echo.
    echo 📋 View logs with:
    echo    docker-compose logs -f
    echo.
    echo 🛑 Stop services with:
    echo    docker-compose down
) else (
    echo ❌ Failed to start services. Check logs with: docker-compose logs
    pause
    exit /b 1
)

pause

