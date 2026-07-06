@echo off
echo ========================================
echo INGRES CHATBOT - QUICK START
echo ========================================
echo.
echo Starting Backend Server...
echo.
cd /d "d:\INGRES CHATBOT"
start cmd /k "py backend/main.py"
echo.
echo Backend started on http://localhost:8000
echo.
echo ========================================
echo NEXT STEPS:
echo ========================================
echo.
echo 1. Setup Frontend (first time only):
echo    cd frontend
echo    npm install
echo.
echo 2. Start Frontend:
echo    cd frontend
echo    npm run dev
echo.
echo 3. Open browser: http://localhost:5173
echo.
echo ========================================
pause
