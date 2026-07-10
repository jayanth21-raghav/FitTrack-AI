@echo off
echo Starting FitTrack AI Application...
echo.

echo Starting FastAPI server...
start "FitTrack Server" cmd /k "cd /d c:\Users\Jayanth\OneDrive\Desktop\MainProject\server && python main.py"

timeout /t 3 /nobreak > nul

echo Starting client server...
start "FitTrack Client" cmd /k "cd /d c:\Users\Jayanth\OneDrive\Desktop\MainProject\client && python -m http.server 3000"

echo.
echo Both servers are starting...
echo Server: http://localhost:8000
echo Client: http://localhost:3000
echo.
echo Press any key to exit...
pause > nul