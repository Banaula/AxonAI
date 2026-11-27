$root = Split-Path -Parent $MyInvocation.MyCommand.Definition

$backendPort = 8000
while ($backendPort -le 8100) {
    $listener = New-Object System.Net.Sockets.TcpListener([Net.IPAddress]::Loopback, $backendPort)
    try {
        $listener.Start()
        $listener.Stop()
        break
    }
    catch {
        $listener.Stop()
        $backendPort++
    }
}

if ($backendPort -gt 8100) {
    throw "No available backend port found between 8000 and 8100."
}

$apiTarget = "http://127.0.0.1:$backendPort"

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "         Starting AxonAI Enterprise Platform" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/3] Starting Backend Server (Port $backendPort)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\backend'; .\venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port $backendPort"

Write-Host "[2/3] Starting Frontend Server (Port 5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; `$env:AXONAI_API_TARGET='$apiTarget'; npm run dev"

Start-Sleep -Seconds 3

Write-Host "[3/3] Launching Web Browser..." -ForegroundColor Green
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "AxonAI is running smoothly!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173"
Write-Host "Backend:  $apiTarget/docs"
