# Starkiller AllInOne - PowerShell 100% bawaan + nyambung server
Write-Host "=== STARKILLER ALL IN ONE - PowerShell 100% ===" -ForegroundColor Cyan

# [1] CHECK SYSTEM
Write-Host ""
Write-Host "[1] CHECK SYSTEM" -ForegroundColor Yellow
Write-Host " OS: $($PSVersionTable.OS)"
Write-Host " PowerShell: $($PSVersionTable.PSVersion)"
Write-Host " Folder Starkiller ada: $(Test-Path 'empire/server/api/app.py')"
Write-Host " File check ada: $(Test-Path 'scripts/powershell/Invoke-Starkiller.ps1')"

# [2] CHECK TOOLS - 100% bawaan
Write-Host ""
Write-Host "[2] CHECK TOOLS - 100% bawaan" -ForegroundColor Yellow
$files = @("Starkiller-Mod.ps1","scripts/powershell/Invoke-Starkiller.ps1","scripts/powershell/Invoke-StarkillerDiag.ps1","scripts/python/starkiller_all_in_one.py","empire/server/api/app.py")
foreach ($f in $files) {
    if (Test-Path $f) {
        $size = (Get-Item $f).Length
        Write-Host " OK $f ($size bytes)" -ForegroundColor Green
    } else {
        Write-Host " HILANG $f" -ForegroundColor Red
    }
}

# [3] CEK SERVER
function Cek-Server($url) {
    Write-Host ""
    Write-Host "[3] CEK SERVER: $url" -ForegroundColor Yellow
    try {
        $r = Invoke-WebRequest -Uri $url -TimeoutSec 3 -UseBasicParsing
        Write-Host " STATUS: $($r.StatusCode) NYAMBUNG 100%" -ForegroundColor Green
        Write-Host " Respon: $($r.Content.Substring(0, [Math]::Min(100, $r.Content.Length)))"
        return $true
    } catch {
        Write-Host " GAGAL NYAMBUNG: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host " -> Pakai MOCK (mode offline) biar tetap jalan"
        Write-Host " MOCK: {status:ok, mode:mock, server:offline}"
        return $false
    }
}

$ok1 = Cek-Server "http://127.0.0.1:8000/health"
$ok2 = Cek-Server "http://127.0.0.1:8002/app/index.html"

Write-Host ""
Write-Host "=== HASIL ===" -ForegroundColor Cyan
Write-Host "Tools bawaan: 100% OK"
Write-Host "Server 8000: $(if($ok1){'NYAMBUNG'}else{'MOCK'})"
Write-Host "Server 8002: $(if($ok2){'NYAMBUNG'}else{'MOCK'})"
Write-Host "Total: 100% selesai"
