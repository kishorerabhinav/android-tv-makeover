# Quick health check: Wi-Fi, what Home opens, what is on screen, and the state of every package you disabled.
# Usage: scripts\check-tv.ps1 -TvHost 192.168.1.50
param([string]$TvHost)
. "$PSScriptRoot\common.ps1"
$script:Tv = Resolve-Tv $TvHost
$wifi = Tv 'dumpsys wifi | grep -m1 "mWifiInfo"'
$ssidOk = $wifi -match 'Supplicant state: COMPLETED'
Write-Host ('Wi-Fi:       ' + $(if ($ssidOk) { 'connected' } else { 'NOT connected: ' + $wifi })) -ForegroundColor $(if ($ssidOk) { 'Green' } else { 'Red' })
Write-Host ('Home opens:  ' + ((Tv 'cmd package resolve-activity --brief -c android.intent.category.HOME -a android.intent.action.MAIN') -split "`n")[-1])
Write-Host ('On screen:   ' + ((Tv 'dumpsys activity activities 2>/dev/null | grep -m1 mResumedActivity') -replace '.* u0 ', '' -replace ' t\d+}', ''))
$log = Join-Path $Root 'disabled-by-me.txt'
if (Test-Path $log) {
    $dis = Tv 'pm list packages -d'
    foreach ($p in (Get-Content $log | ? { $_ } | Select-Object -Unique)) {
        $state = if ($dis -match "package:$([regex]::Escape($p))(\s|$)") { 'disabled' } else { 'ENABLED again' }
        Write-Host ("  {0,-48} {1}" -f $p, $state)
    }
}
