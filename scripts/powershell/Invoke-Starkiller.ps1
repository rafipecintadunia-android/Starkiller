#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Starkiller PowerShell Health, Port & API Monitor
.DESCRIPTION
    Memeriksa environment runtime (Termux/Linux/Windows), dependency,
    port aktif (5173 & 1337), dan koneksi ke API Starkiller.
    Versi: 2026.12.08 (Unified & Fixed)
#>

[CmdletBinding()]
param (
    [Alias("Endpoint")]
    [string]$ApiUrl = "http://localhost:1337/api/version",
    [switch]$Daemon,
    [int]$Interval = 60
)

# Pastikan path logs selalu mengarah ke root proyek ~/Starkiller/logs meski dijalankan dari folder mana pun
$BaseDir = if ($PSScriptRoot) { Join-Path $PSScriptRoot "../.." } else { "." }
$LogDir = Join-Path $BaseDir "logs"

if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}
$LogFile = Join-Path $LogDir "starkiller_ps1.log"

function Write-Log {
    param (
        [string]$Message,
        [string]$Level = "INFO"
    )
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $Entry = "$Timestamp [$Level] $Message"

    switch ($Level) {
        "OK"      { Write-Host $Entry -ForegroundColor Green }
        "WARN"    { Write-Host $Entry -ForegroundColor Yellow }
        "WARNING" { Write-Host $Entry -ForegroundColor Yellow }
        "ERR"     { Write-Host $Entry -ForegroundColor Red }
        default   { Write-Host $Entry -ForegroundColor Cyan }
    }

    Add-Content -Path $LogFile -Value $Entry -Encoding UTF8
}

function Test-TcpPort {
    param (
        [string]$ServiceName,
        [string]$TargetHost = "localhost",
        [int]$Port
    )
    $TcpClient = New-Object System.Net.Sockets.TcpClient
    try {
        $AsyncResult = $TcpClient.BeginConnect($TargetHost, $Port, $null, $null)
        $Wait = $AsyncResult.AsyncWaitHandle.WaitOne(2000, $false)
        if ($Wait -and $TcpClient.Connected) {
            $TcpClient.EndConnect($AsyncResult)
            Write-Log -Message "[OK] $ServiceName aktif di ${TargetHost}:${Port}" -Level "OK"
            return $true
        } else {
            Write-Log -Message "[-] $ServiceName tidak merespons di ${TargetHost}:${Port}" -Level "WARN"
            return $false
        }
    } catch {
        Write-Log -Message "[-] $ServiceName offline di ${TargetHost}:${Port}" -Level "WARN"
        return $false
    } finally {
        $TcpClient.Close()
        $TcpClient.Dispose()
    }
}

function Test-StarkillerEnvironment {
    Write-Log -Message "=== Memulai Pengecekan Starkiller (PowerShell Core $($PSVersionTable.PSVersion)) ==="

    # Deteksi Termux / Linux / OS lain secara akurat
    if ($env:PREFIX -like "*com.termux*") {
        Write-Log -Message "Environment Terdeteksi: Android (Termux)"
    } else {
        Write-Log -Message "Environment Terdeteksi: $([System.Runtime.InteropServices.RuntimeInformation]::OSDescription)"
    }

    Write-Log -Message "--- Memeriksa Dependencies ---"
    $Tools = @("python3", "java", "node", "npm")
    foreach ($Tool in $Tools) {
        $Cmd = Get-Command $Tool -ErrorAction SilentlyContinue
        if ($Cmd) {
            Write-Log -Message "[OK] $Tool -> $($Cmd.Source)" -Level "OK"
        } else {
            Write-Log -Message "[MISSING] $Tool tidak ditemukan di PATH" -Level "WARN"
        }
    }
}

function Test-StarkillerApi {
    param ([string]$Url)
    Write-Log -Message "--- Memeriksa Port & Koneksi API ($Url) ---"

    Test-TcpPort -ServiceName "Frontend Vite" -Port 5173 | Out-Null
    Test-TcpPort -ServiceName "Backend API Socket" -Port 1337 | Out-Null

    try {
        $Response = Invoke-RestMethod -Uri $Url -Method Get -TimeoutSec 3 -ErrorAction Stop
        $JsonOutput = if ($Response -is [string]) { $Response.Trim() } else { $Response | ConvertTo-Json -Compress }
        Write-Log -Message "[+] API Aktif ($Url): $JsonOutput" -Level "OK"
        return $true
    } catch {
        Write-Log -Message "[-] Tidak dapat terhubung ke server API ($Url): $($_.Exception.Message)" -Level "WARN"
        return $false
    }
}

# --- Eksekusi Utama ---
if ($Daemon) {
    Write-Log -Message "=== Menjalankan PowerShell Monitor Daemon (interval: ${Interval}s) ==="
    while ($true) {
        Test-StarkillerApi -Url $ApiUrl | Out-Null
        Start-Sleep -Seconds $Interval
    }
} else {
    Test-StarkillerEnvironment
    Test-StarkillerApi -Url $ApiUrl | Out-Null
    Write-Log -Message "[✓] Pengecekan PowerShell selesai."
}
