# Step 2: save the TV's enabled and disabled package lists before changing anything.
# Usage: scripts\backup-packages.ps1 -TvHost 192.168.1.50      -> backup\enabled-packages.txt, disabled-packages.txt
param([string]$TvHost)
. "$PSScriptRoot\common.ps1"
$script:Tv = Resolve-Tv $TvHost
$dir = Join-Path $Root 'backup'
New-Item -ItemType Directory -Force $dir | Out-Null
$en = (Tv 'pm list packages -e') -split "`n" | % { $_ -replace '^package:', '' } | ? { $_ } | Sort-Object
$dis = (Tv 'pm list packages -d') -split "`n" | % { $_ -replace '^package:', '' } | ? { $_ } | Sort-Object
$en | Set-Content -Encoding utf8 (Join-Path $dir 'enabled-packages.txt')
$dis | Set-Content -Encoding utf8 (Join-Path $dir 'disabled-packages.txt')
Write-Host "Saved $($en.Count) enabled and $($dis.Count) disabled packages to $dir" -ForegroundColor Green
