@echo off
cd /d "%~dp0"
docker compose exec -T backend python scripts/seed_demo.py 150
pause
