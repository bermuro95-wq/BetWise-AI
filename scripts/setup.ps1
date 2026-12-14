# BetWise AI — Windows Setup Script
# Run from project root: .\scripts\setup.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "=== BetWise AI Setup ===" -ForegroundColor Cyan
Write-Host "Project root: $Root"

# Check Python
Write-Host "`n[1/4] Checking Python..." -ForegroundColor Yellow
try {
    $py = python --version 2>&1
    Write-Host "  Found: $py"
} catch {
    Write-Host "  ERROR: Python not found. Install Python 3.11+ from python.org" -ForegroundColor Red
    exit 1
}

# Check Node
Write-Host "`n[2/4] Checking Node.js..." -ForegroundColor Yellow
try {
    $node = node --version 2>&1
    Write-Host "  Found: $node"
} catch {
    Write-Host "  ERROR: Node.js not found. Install Node 18+ LTS from nodejs.org" -ForegroundColor Red
    exit 1
}

# API venv + deps
Write-Host "`n[3/4] Setting up Python API..." -ForegroundColor Yellow
$apiDir = Join-Path $Root "services\api"
Set-Location $apiDir
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
Write-Host "  API dependencies installed."

# Web deps
Write-Host "`n[4/4] Setting up Next.js web app..." -ForegroundColor Yellow
$webDir = Join-Path $Root "apps\web"
Set-Location $webDir
if (-not (Test-Path "node_modules")) {
    npm install
}
Write-Host "  Web dependencies installed."

# Mobile (optional)
$mobileDir = Join-Path $Root "apps\mobile"
if (Test-Path (Join-Path $mobileDir "package.json")) {
    Write-Host "`n[Optional] Mobile app deps..." -ForegroundColor Yellow
    Set-Location $mobileDir
    if (-not (Test-Path "node_modules")) {
        npm install
    }
}

# .env
Set-Location $Root
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "`nCreated .env from .env.example" -ForegroundColor Green
}

Write-Host "`n=== Setup complete ===" -ForegroundColor Green
Write-Host "Run: .\scripts\start.ps1"
