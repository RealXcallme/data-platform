@echo off
chcp 65001 > nul
echo ========================================
echo   Starting Backend Server
echo ========================================
echo.

cd /d "%~dp0"
echo Current directory: %cd%
echo.

echo [1/3] Checking Django configuration...
python manage.py check
if %errorlevel% neq 0 (
    echo [ERROR] Django configuration check failed
    pause
    exit /b 1
)
echo [OK] Django configuration is valid
echo.

echo [2/3] Starting development server...
echo.

start "Django Backend" cmd /k "cd /d %~dp0 && python manage.py runserver 8000"

echo [3/3] Server starting...
echo.

timeout /t 5 /nobreak > nul

echo ========================================
echo   Server Status Check
echo ========================================
echo.

powershell -Command "Invoke-WebRequest -Uri 'http://localhost:8000/' -UseBasicParsing -TimeoutSec 5 | Select-Object StatusCode"

echo.
echo ========================================
echo   Success!
echo ========================================
echo.
echo Backend server should be running at:
echo   http://localhost:8000/
echo.
echo Press any key to exit...
pause > nul
