param(
    [switch]$SkipFrontendInstall
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendDir = Join-Path $root "frontend"
$backendDir = Join-Path $root "backend"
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

Push-Location $frontendDir
if (-not $SkipFrontendInstall) {
    Write-Host "==> Installing frontend dependencies..."
    npm install
} else {
    Write-Host "==> Skipping frontend install"
}
Pop-Location

Write-Host "==> Starting backend on http://localhost:8000"
$backendJob = Start-Job -Name "phishing-lab-backend" -ScriptBlock {
    param($backendDirArg, $pythonExeArg)
    Set-Location $backendDirArg
    & $pythonExeArg -m uvicorn app.main:app --reload --port 8000
} -ArgumentList $backendDir, $pythonExe

Start-Sleep -Seconds 2

try {
    Write-Host "==> Starting frontend on http://localhost:5173"
    Write-Host "==> Press Ctrl+C to stop both servers"
    Push-Location $frontendDir
    npm run dev
    Pop-Location
} finally {
    if (Get-Job -Id $backendJob.Id -ErrorAction SilentlyContinue) {
        Write-Host "==> Stopping backend"
        Stop-Job -Id $backendJob.Id -ErrorAction SilentlyContinue
        Receive-Job -Id $backendJob.Id -Keep -ErrorAction SilentlyContinue | Out-Host
        Remove-Job -Id $backendJob.Id -Force -ErrorAction SilentlyContinue
    }
}
