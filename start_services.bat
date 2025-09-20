@echo off
echo Starting Cruise Ship Proxy System...

echo Starting Offshore Proxy Server...
start "Offshore Proxy" cmd /k "cd server && python proxy_server.py"

timeout /t 3 /nobreak >nul

echo Starting Ship Proxy Client...
start "Ship Proxy" cmd /k "cd client && python proxy_client.py --offshore-host=localhost --offshore-port=9999"

echo.
echo Services are starting...
echo Wait a few seconds, then test with:
echo   python simple_test.py
echo.
echo Or with curl:
echo   curl.exe -x http://localhost:8080 http://httpforever.com/
echo.
pause

