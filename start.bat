@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo   Wiqaya - Health Screening Platform
echo ==========================================
docker info >nul 2>&1
if errorlevel 1 (
  echo Opening Docker Desktop, please wait...
  start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
  :waitdocker
  timeout /t 5 >nul
  docker info >nul 2>&1
  if errorlevel 1 goto waitdocker
)
if not exist .env (
  echo ERROR: .env file is missing. Copy .env.example to .env and fill it in.
  pause
  exit /b 1
)
echo Starting database, backend and frontend...
docker compose up -d --build
echo Waiting for the server...
:waitapi
timeout /t 3 >nul
curl.exe -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 goto waitapi
echo.
echo Ready!
echo   Website:  http://localhost:5173
echo   Swagger:  http://localhost:8000/docs
start http://localhost:5173
pause
