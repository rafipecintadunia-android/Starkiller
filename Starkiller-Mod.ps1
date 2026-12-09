# Starkiller Mod - 100% PowerShell - Lumma IOC Check (defensive, read-only)
param(
  [string]$Text = "",
  [string]$File = "",
  [string]$Url = ""
)
$Patterns = @{
  "Lumma family reference" = "lumma"
  "Loader indicator" = "loader"
  "Discord target reference" = "discord"
  "C2 indicator" = "c2|command.and.control"
  "Exfil indicator" = "exfil|upload.*http|send.*data"
  "Deobfuscation" = "frombase64|invoke-expression|iex"
}
function Scan-Text($content, $name) {
  $hits = @()
  foreach ($k in $Patterns.Keys) {
    if ($content -match $Patterns[$k]) { $hits += $k }
  }
  $obj = [PSCustomObject]@{ filename=$name; hit=($hits.Count -gt 0); findings=$hits; time=(Get-Date -Format o) }
  $obj | ConvertTo-Json -Depth 3
  $log = "history.json"
  if (Test-Path $log) { $old = Get-Content $log -Raw | ConvertFrom-Json } else { $old = @() }
  @($old) + $obj | ConvertTo-Json -Depth 3 | Set-Content $log
}
if ($Url) {
  Write-Host "Fetching $Url ..."
  $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 10
  Scan-Text $r.Content $Url
} elseif ($File) {
  Scan-Text (Get-Content $File -Raw) $File
} elseif ($Text) {
  Scan-Text $Text "paste.txt"
} else {
  Write-Host "Cara pakai:"
  Write-Host '  .\Starkiller-Mod.ps1 -Text "laporan test: lumma stealer"'
  Write-Host '  .\Starkiller-Mod.ps1 -File "log.txt"'
  Write-Host '  .\Starkiller-Mod.ps1 -Url "https://en.wikipedia.org/wiki/Lumma"'
}
