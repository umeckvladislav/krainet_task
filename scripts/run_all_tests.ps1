# Usage: .\scripts\run_all_tests.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "=== 1. Local unit tests (no Docker) ===" -ForegroundColor Cyan
py -3 scripts\run_local_tests.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "`n=== 2. Docker / API ===" -ForegroundColor Cyan
$docker = Get-Command docker -ErrorAction SilentlyContinue
if (-not $docker) {
    Write-Host "Docker not in PATH." -ForegroundColor Yellow
    Write-Host "Setup WSL: Admin PowerShell -> .\scripts\setup_wsl.ps1 -> reboot"
    exit 0
}

docker info 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker installed but engine not running. Open Docker Desktop." -ForegroundColor Yellow
    exit 0
}

Write-Host "Starting containers..."
docker compose up --build -d
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "API integration test..."
py -3 scripts\test_api_integration.py
exit $LASTEXITCODE
