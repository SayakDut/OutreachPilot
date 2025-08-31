@echo off
echo Starting OutreachPilot API Server...
cd /d "d:\Sayak\Github Projects\OutreachPilot\apps\api"

echo Installing missing dependencies...
.venv\Scripts\python.exe -m pip install -r requirements.txt

echo Starting API server...
.venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause
