# Run as Administrator: right-click PowerShell -> Run as administrator
# Enables WSL2 components for Docker Desktop
#
# If scripts are blocked:
#   Set-ExecutionPolicy -Scope Process Bypass -Force
#   .\scripts\setup_wsl.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== Secret Santa: WSL2 setup ===" -ForegroundColor Cyan
Write-Host ""

$features = @(
    "VirtualMachinePlatform",
    "Microsoft-Windows-Subsystem-Linux"
)

foreach ($feature in $features) {
    Write-Host "Enabling Windows feature: $feature"
    $result = Start-Process -FilePath "dism.exe" -ArgumentList "/online", "/enable-feature", "/featurename:$feature", "/all", "/norestart" -Wait -PassThru -NoNewWindow
    if ($result.ExitCode -ne 0 -and $result.ExitCode -ne 3010) {
        Write-Host "DISM returned code $($result.ExitCode) for $feature (3010 = reboot required, OK)" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "REBOOT your PC now (required)." -ForegroundColor Yellow
Write-Host ""
Write-Host "After reboot, open PowerShell (Admin) and run:"
Write-Host "  cd d:\testovoe\secret_santa"
Write-Host "  Set-ExecutionPolicy -Scope Process Bypass -Force"
Write-Host "  .\scripts\setup_wsl_after_reboot.ps1"
Write-Host ""
Write-Host "If wsl install still fails, try:"
Write-Host "  winget install Microsoft.WSL"
Write-Host ""
Write-Host "Then:"
Write-Host "  1. Start Docker Desktop"
Write-Host "  2. Settings -> General -> Use the WSL 2 based engine"
Write-Host "  3. cd d:\testovoe\secret_santa"
Write-Host "  4. docker compose up --build"
