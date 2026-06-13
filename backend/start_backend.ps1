# Start the AI Carbon Emission backend (FastAPI + Uvicorn)
$ErrorActionPreference = "Stop"

$BackendDir = $PSScriptRoot
Set-Location $BackendDir

Write-Host "Starting backend from: $BackendDir" -ForegroundColor Cyan

# Create virtual environment if it does not exist
if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
. .\venv\Scripts\Activate.ps1

# Install / update dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pymongo python-dotenv torch requests

# Optional: create .env if missing
if (-not (Test-Path ".\.env")) {
    @"
MONGO_URI=mongodb://localhost:27017/
"@ | Set-Content -Path ".\.env" -Encoding UTF8
    Write-Host "Created .env with default MongoDB URI." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Backend running at: http://localhost:8000" -ForegroundColor Green
Write-Host "API docs:           http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop." -ForegroundColor Gray
Write-Host ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000
