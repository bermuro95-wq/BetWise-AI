# BetWise AI — Start API + Web
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "=== Starting BetWise AI ===" -ForegroundColor Cyan

# Start API in new window
$apiCmd = @"
cd '$Root\services\api'
if (Test-Path .venv\Scripts\Activate.ps1) { .\.venv\Scripts\Activate.ps1 }
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $apiCmd
Write-Host "API starting on http://localhost:8000" -ForegroundColor Green

Start-Sleep -Seconds 2

# Start Web in new window
$webCmd = @"
cd '$Root\apps\web'
npm run dev
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $webCmd
Write-Host "Web starting on http://localhost:3000" -ForegroundColor Green

Write-Host "`nAPI Docs:  http://localhost:8000/docs"
Write-Host "Web App:   http://localhost:3000"
Write-Host "`nMobile:    cd apps\mobile && npx expo start"
Write-Host "Press Ctrl+C in each window to stop."
