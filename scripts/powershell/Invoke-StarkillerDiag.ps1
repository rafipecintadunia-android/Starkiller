<#
.SYNOPSIS
    Skrip diagnostik environment untuk Starkiller & PowerShell Core.
#>
param (
    [string]$ApiUrl = "http://localhost:1337"
)

Write-Host "=== Starkiller PowerShell Diagnostics ===" -ForegroundColor Cyan
Write-Host "PowerShell Version : $($PSVersionTable.PSVersion)"
Write-Host "OS Platform        : $($PSVersionTable.OS)"
Write-Host "Target Endpoint    : $ApiUrl"

try {
    $response = Invoke-WebRequest -Uri $ApiUrl -TimeoutSec 3 -UseBasicParsing -ErrorAction Stop
    Write-Host "[OK] Endpoint merespons dengan status: $($response.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "[INFO] Endpoint belum aktif atau tidak dapat dijangkau." -ForegroundColor Yellow
}
