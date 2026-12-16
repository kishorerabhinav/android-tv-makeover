# Step 3: disable ONE small batch of packages (never uninstall, never clear data), then check the TV.
# Every package disabled is added to disabled-by-me.txt and restore.bat is rewritten to re-enable them all.
#
# Usage: scripts\disable-batch.ps1 -TvHost 192.168.1.50 com.tcl.guard com.tcl.esticker com.tcl.notereminder
param([string]$TvHost, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Packages)
. "$PSScriptRoot\common.ps1"
$script:Tv = Resolve-Tv $TvHost
if (-not $Packages) { throw 'name the packages to disable' }
if ($Packages.Count -gt 6) { throw 'keep batches small (6 at most) so you know what broke if something does' }

foreach ($p in $Packages) {
    if ($Protected -contains $p) { throw "$p is protected (Home, remote, Wi-Fi, casting, voice, Play Store, Settings, inputs or updates): not disabling it" }
    foreach ($pat in $ProtectedPatterns) { if ($p -match $pat) { throw "$p looks like '$pat', which is protected: not disabling it. Edit common.ps1 only if you are sure." } }
    if (-not ((Tv "pm path $p") -match 'package:')) { throw "$p is not installed on this TV" }
}
# setupwraith can own the saved Wi-Fi network; it is protected above, but warn anyway.
$log = Join-Path $Root 'disabled-by-me.txt'
foreach ($p in $Packages) {
    $r = Tv "pm disable-user --user 0 $p"
    Write-Host "  $p -> $r"
    if ($r -match 'disabled') { Add-Content -Encoding utf8 $log $p }
}

# restore.bat: re-enables everything this script ever disabled.
$all = Get-Content $log | ? { $_ } | Select-Object -Unique
$bat = @('@echo off', 'rem Re-enables every package disabled with disable-batch.ps1.',
    'set ADB="%~dp0platform-tools\adb.exe"', "set TV=$($script:Tv)", '%ADB% connect %TV%')
$bat += $all | % { "%ADB% -s %TV% shell pm enable $_" }
$bat += 'echo Done. Reboot the TV if anything still looks off.', 'pause'
$bat | Set-Content -Encoding ascii (Join-Path $Root 'restore.bat')

Write-Host ''
& "$PSScriptRoot\check-tv.ps1" -TvHost $script:Tv
Write-Host ''
Write-Host 'Now check with the REAL remote: Home, Back, Netflix/YouTube buttons, Input. Only then do the next batch.' -ForegroundColor Yellow
