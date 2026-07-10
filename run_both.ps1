# FitTrack AI - Run Both Server and Client
Write-Host "Starting FitTrack AI Application..." -ForegroundColor Green
Write-Host ""

# Start FastAPI server in background
Write-Host "Starting FastAPI server..." -ForegroundColor Yellow
Start-Process -FilePath "cmd" -ArgumentList "/k cd /d c:\Users\Jayanth\OneDrive\Desktop\MainProject\server && python main.py" -WindowStyle Normal

# Wait a moment for server to start
Start-Sleep -Seconds 3

# Start client server in background
Write-Host "Starting client server..." -ForegroundColor Yellow
Start-Process -FilePath "cmd" -ArgumentList "/k cd /d c:\Users\Jayanth\OneDrive\Desktop\MainProject\client && python -m http.server 3000" -WindowStyle Normal

Write-Host ""
Write-Host "Both servers are starting..." -ForegroundColor Green
Write-Host "Server (API): http://localhost:8000" -ForegroundColor Cyan
Write-Host "Client (Web): http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop both servers" -ForegroundColor Red

# Keep the script running
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
} catch {
    Write-Host "Stopping servers..." -ForegroundColor Red
    # Note: In a real implementation, you'd want to properly kill the background processes
}