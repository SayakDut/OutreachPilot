@echo off
echo Starting OutreachPilot Frontend...
cd /d "d:\Sayak\Github Projects\OutreachPilot\apps\web"

echo Installing Node.js dependencies...
npm install

echo Starting frontend server...
npm run dev

pause
