# Run AFTER reboot (Administrator PowerShell)

Write-Host "=== WSL install (step 2) ===" -ForegroundColor Cyan

$wsl = Get-Command wsl.exe -ErrorAction SilentlyContinue
if (-not $wsl) {
    Write-Host "wsl.exe not found. Try:" -ForegroundColor Red
    Write-Host "  winget install Microsoft.WSL"
    Write-Host "Or: Microsoft Store -> search 'Windows Subsystem for Linux'"
    exit 1
}

Write-Host "Installing WSL (no Linux distro)..."
& wsl.exe --install --no-distribution
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "wsl --install failed. Try winget instead:" -ForegroundColor Yellow
    Write-Host "  winget install Microsoft.WSL"
    exit $LASTEXITCODE
}

& wsl.exe --set-default-version 2

Write-Host ""
Write-Host "Done. Start Docker Desktop, then:"
Write-Host "  cd d:\testovoe\secret_santa"
Write-Host "  docker compose up --build"
