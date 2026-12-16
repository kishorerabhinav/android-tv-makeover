# Step 1: connect to the TV over Wi-Fi and print what it is.
# Usage: scripts\connect.ps1 -TvHost 192.168.1.50
param([string]$TvHost)
. "$PSScriptRoot\common.ps1"
Get-Adb
$script:Tv = Resolve-Tv $TvHost
& $Adb disconnect $script:Tv *> $null
& $Adb connect $script:Tv
Write-Host 'If the TV asks "Allow network debugging?", tick "Always allow" and choose Allow.' -ForegroundColor Yellow
foreach ($i in 1..40) {
    if (((& $Adb -s $script:Tv get-state 2>&1) -join '') -match '^device') { break }
    Start-Sleep 3
}
if (((& $Adb -s $script:Tv get-state 2>&1) -join '') -notmatch '^device') { throw 'not authorized: run again and press Allow on the TV' }
Write-Host ''
Write-Host ('Model:        ' + (Tv 'getprop ro.product.model'))
Write-Host ('Device/board: ' + (Tv 'getprop ro.product.device') + ' / ' + (Tv 'getprop ro.board.platform'))
Write-Host ('Android:      ' + (Tv 'getprop ro.build.version.release') + ' (SDK ' + (Tv 'getprop ro.build.version.sdk') + ')')
Write-Host ('Fingerprint:  ' + (Tv 'getprop ro.build.fingerprint'))
Write-Host ('Launcher:     ' + ((Tv 'cmd package resolve-activity --brief -c android.intent.category.HOME -a android.intent.action.MAIN') -split "`n")[-1])
