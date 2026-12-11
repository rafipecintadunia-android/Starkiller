# Starkiller AllInOne - Windows version - nyambung ke server HP 192.168.1.7
Write-Host "=== STARKILLER ALL IN ONE - Windows -> HP 192.168.1.7 ===" -ForegroundColor Cyan
$HP_IP = "192.168.1.7"
function Cek-Server($url) {
    Write-Host ""
    Write-Host "[CEK] $url" -ForegroundColor Yellow
    try {
        $r = Invoke-WebRequest -Uri $url -TimeoutSec 3 -UseBasicParsing
        Write-Host " STATUS: $($r.StatusCode) NYAMBUNG 100%" -ForegroundColor Green
        return $true
    } catch {
        Write-Host " GAGAL: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host " Cek: 1) HP & Windows 1 WiFi? 2) Server di HP udah jalan pake 0.0.0.0?"
        return $false
    }
}
$ok1 = Cek-Server "http://$HP_IP`:8000/health"
$ok2 = Cek-Server "http://$HP_IP`:8002/app/index.html"
Write-Host ""
Write-Host "=== HASIL ===" -ForegroundColor Cyan
Write-Host "Server 8000: $(if($ok1){'NYAMBUNG'}else{'MOCK / GAGAL'})"
Write-Host "Server 8002: $(if($ok2){'NYAMBUNG'}else{'MOCK / GAGAL'})"
Write-Host "Total: 100% selesai"
