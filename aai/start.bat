@echo off
echo ========================================
echo   AAI - Accountant-AI Insights
echo   Starting all services...
echo ========================================
echo.

echo [1/4] Starting PostgreSQL + Redis (Docker)...
cd /d "%~dp0"
docker-compose up -d db redis
timeout /t 5 /nobreak >nul

echo [2/4] Running database migration...
cd /d "%~dp0backend"
python -m alembic upgrade head

echo [3/4] Seeding admin user...
python seed_admin.py

echo [4/4] Starting backend + frontend...
echo.
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:3000
echo  API Docs: http://localhost:8000/docs
echo.
echo  Login: eliran@aai.co.il / admin123
echo.
echo  Press Ctrl+C to stop all services.
echo ========================================

start "AAI Backend" cmd /c "cd /d \"%~dp0backend\" && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
start "AAI Frontend" cmd /c "cd /d \"%~dp0frontend\" && npx vite --host"

echo.
echo Services started! Opening dashboard...
timeout /t 3 /nobreak >nul
start http://localhost:3000
