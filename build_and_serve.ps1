param(
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendDir = Join-Path $root "frontend"
$backendDir = Join-Path $root "backend"
$distDir = Join-Path $frontendDir "dist"
$staticDir = Join-Path $backendDir "static"
$pythonExe = Join-Path $backendDir "venv\Scripts\python.exe"

if (-not (Test-Path $frontendDir)) {
    throw "Frontend directory not found: $frontendDir"
}

if (-not (Test-Path $backendDir)) {
    throw "Backend directory not found: $backendDir"
}

if (-not (Test-Path $pythonExe)) {
    throw "Backend virtualenv Python not found: $pythonExe"
}

Write-Host "==> Installing frontend dependencies..."
Push-Location $frontendDir
if (-not $SkipInstall) {
    npm install
} else {
    Write-Host "==> Skipping frontend install"
}

Write-Host "==> Building frontend..."
npm run build
Pop-Location

if (-not (Test-Path $distDir)) {
    throw "Frontend build output not found: $distDir"
}

Write-Host "==> Copying frontend build to backend/static..."
if (Test-Path $staticDir) {
    Remove-Item $staticDir -Recurse -Force
}
New-Item -ItemType Directory -Force $staticDir | Out-Null
Copy-Item (Join-Path $distDir "*") $staticDir -Recurse -Force

Write-Host "==> Starting FastAPI with built frontend on http://localhost:8000"
Push-Location $backendDir
$env:SERVE_FRONTEND = "true"
& $pythonExe -m uvicorn app.main:app --reload --port 8000
Pop-Location
