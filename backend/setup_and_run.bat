@echo off
echo ========================================
echo TMA Backend - Setup and Run
echo ========================================
echo.

echo [1/4] Checking Redis...
docker exec -it redis redis-cli ping >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Redis is not running!
    echo Please start Redis first:
    echo   - Windows: Run redis-server.exe
    echo   - Docker: docker run -d -p 6379:6379 redis:latest
    pause
    exit /b 1
)
echo Redis is running!
echo.

echo [2/4] Installing dependencies...
pip install flask flask-sqlalchemy flask-jwt-extended flask-cors flask-mail celery redis werkzeug
echo.

echo [3/4] Starting Flask Backend...
start "Flask Backend" cmd /k "python app.py"
timeout /t 3 >nul
echo Backend started on http://localhost:5000
echo.

echo [4/4] Starting Celery Worker and Beat...
start "Celery Worker" cmd /k "celery -A celery_worker.celery worker --loglevel=info --pool=solo"
timeout /t 2 >nul
start "Celery Beat" cmd /k "celery -A celery_worker.celery beat --loglevel=info"
echo.

echo ========================================
echo All services started!
echo ========================================
echo Backend:      http://localhost:5000
echo Admin Login:  admin@tma.com / Admin@123
echo.
echo Check the opened windows for logs.
echo Press any key to exit...
pause >nul
