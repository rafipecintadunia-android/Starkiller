# Starkiller Mod v2.0 - 100% PowerShell - FULL 7 Modul
# Defensive, read-only static scan
param([string]$Text="",[string]$File="",[string]$Url="",[string[]]$Files=@())
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Starkiller Mod v2.0 - Lumma IOC Check " -ForegroundColor Cyan
Write-Host " 100% PowerShell | 7 Modul | Defensive " -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
function Get-Modules($c){
 $mods=@()
 $m1=@(); if($c -match 'lumma'){$m1+="Lumma family reference"}
 if($c -match 'stealer'){$m1+="Stealer keyword"}
 $mods+=[PSCustomObject]@{module="1. Lumma Family";hit=($m1.Count -gt 0);findings=$m1}
 $m2=@(); if($c -match 'loader'){$m2+="Loader indicator"}
 if($c -match 'rundll32|regsvr32|mshta|powershell.*-enc'){$m2+="LOLBin / execution"}
 if($c -match '\.exe|\.dll|\.ps1'){$m2+="Executable reference"}
 $mods+=[PSCustomObject]@{module="2. Loader";hit=($m2.Count -gt 0);findings=$m2}
 $m3=@(); if($c -match 'discord'){$m3+="Discord target"}
 if($c -match 'telegram|chrome|firefox|steam'){$m3+="Browser / App target"}
 if($c -match 'wallet|metamask|binance'){$m3+="Wallet target"}
 if($c -match 'password|cookie|token|login'){$m3+="Credential target"}
 $mods+=[PSCustomObject]@{module="3. Target Apps";hit=($m3.Count -gt 0);findings=$m3}
 $m4=@(); if($c -match 'c2|beacon|callback'){$m4+="C2 indicator"}
 if($c -match 'https?://[^\s]+'){$m4+="URL found"}
 if($c -match '\b(?:\d{1,3}\.){3}\d{1,3}\b'){$m4+="IP found"}
 $mods+=[PSCustomObject]@{module="4. C2 / Network";hit=($m4.Count -gt 0);findings=$m4}
 $m5=@(); if($c -match 'exfil|webhook|upload'){$m5+="Exfil indicator"}
 if($c -match 'discord\.com/api/webhooks|api\.telegram\.org'){$m5+="Webhook exfil"}
 $mods+=[PSCustomObject]@{module="5. Exfiltration";hit=($m5.Count -gt 0);findings=$m5}
 $m6=@(); if($c -match 'frombase64|invoke-expression|base64|decode'){$m6+="Deobfuscation / Base64"}
 if($c -match '-enc|hidden|bypass'){$m6+="Evasion flag"}
 $mods+=[PSCustomObject]@{module="6. Deobfuscation";hit=($m6.Count -gt 0);findings=$m6}
 $m7=@()
 $h=[regex]::Matches($c,'\b[a-fA-F0-9]{32}\b|\b[a-fA-F0-9]{64}\b')
 if($h.Count -gt 0){$m7+="Hash IOC: $($h[0].Value)"}
 $u=[regex]::Matches($c,'https?://[^\s]+')
 if($u.Count -gt 0){$m7+="URL IOC: $($u[0].Value)"}
 if($c -match 'HKEY|HKCU|HKLM|AppData|Startup'){$m7+="Persistence / Path IOC"}
 $mods+=[PSCustomObject]@{module="7. IOC Extraction";hit=($m7.Count -gt 0);findings=$m7}
 return $mods
}
function Scan-Text($content,$name){
 $mods=Get-Modules $content
 $hit=($mods | Where-Object{$_.hit}).Count
 $color=if($hit -gt 0){"Red"}else{"Green"}
 Write-Host ""
 Write-Host "File: $name" -ForegroundColor Yellow
 Write-Host "TOTAL: $hit/7 modul kena" -ForegroundColor $color
 foreach($m in $mods){
   $c2=if($m.hit){"Red"}else{"DarkGray"}
   $icon=if($m.hit){"[X]"}else{"[ ]"}
   Write-Host "$icon $($m.module) : $($m.findings -join ', ')" -ForegroundColor $c2
 }
 $obj=[PSCustomObject]@{version="v2.0";filename=$name;hit=($hit -gt 0);modules_hit="$hit/7";modules=$mods;time=(Get-Date -Format o)}
 $stamp=Get-Date -Format "yyyy-MM-dd_HHmmss"
 $out="scan-$stamp.json"
 $obj | ConvertTo-Json -Depth 5 | Set-Content $out
 Write-Host "Saved: $out" -ForegroundColor Cyan
}
if($Url){$r=Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 15; Scan-Text $r.Content $Url}
elseif($File){Scan-Text (Get-Content $File -Raw) $File}
elseif($Files.Count -gt 0){foreach($f in $Files){Scan-Text (Get-Content $f -Raw) $f}}
elseif($Text){Scan-Text $Text "paste.txt"}
else{Write-Host 'Contoh: pwsh ./Starkiller-Mod.ps1 -Text "lumma stealer loader"'}
