# Pet photo screensaver - installer for Android TV / Google TV, run from a Windows PC on the same Wi-Fi.
# It installs the "Photos" screensaver app, copies the pictures to it, and makes it the TV's screensaver.
# It never uninstalls or disables anything on the TV. Undo any time with Uninstall.bat.
param([string]$TvHost, [switch]$Uninstall)
$ErrorActionPreference = 'Continue'   # adb writes normal messages to stderr
$here = $PSScriptRoot
$kit = Split-Path $here -Parent
$pkg = 'com.gathin.photodream'
$uri = "content://$pkg.files"
$before = '/data/local/tmp/pet-screensaver-before'

function Say($t, $c = 'White') { Write-Host $t -ForegroundColor $c }

# 1. adb, Google's official tool for talking to Android devices. Downloaded from Google the first time.
$adb = Join-Path $kit 'platform-tools\adb.exe'
if (-not (Test-Path $adb)) {
    Say 'Downloading Google platform-tools (about 7 MB, one time only)...' Cyan
    $zip = Join-Path $env:TEMP 'platform-tools-latest-windows.zip'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile $zip -UseBasicParsing
    Expand-Archive $zip -DestinationPath $kit -Force
    Remove-Item $zip
}

function Adb { & $adb -s $script:dev @args }

# 2. Connect to the TV.
if (-not $TvHost) {
    Say ''
    Say "Type your TV's IP address (TV Settings > Network & Internet > your Wi-Fi > IP address)." Yellow
    Say 'If your TV shows "IP address & Port" under Wireless debugging, type that, e.g. 192.168.1.20:37123' Yellow
    $TvHost = (Read-Host 'TV address').Trim()
}
if ($TvHost -notmatch ':') { $TvHost = "${TvHost}:5555" }
$script:dev = $TvHost
& $adb disconnect $TvHost *> $null
$out = (& $adb connect $TvHost 2>&1) -join ' '
if ($out -notmatch 'connected to') {
    Say "Could not connect ($out)." Red
    Say 'Newer TVs need pairing once: on the TV open Developer options > Wireless debugging > Pair device with pairing code.' Yellow
    $pairAddr = (Read-Host 'Pairing IP address & Port shown on the TV (or press Enter to stop)').Trim()
    if (-not $pairAddr) { exit 1 }
    $code = (Read-Host 'Pairing code shown on the TV').Trim()
    & $adb pair $pairAddr $code
    Say 'Now type the main "IP address & Port" from the Wireless debugging screen (not the pairing one).' Yellow
    $TvHost = (Read-Host 'TV address').Trim(); $script:dev = $TvHost
    $out = (& $adb connect $TvHost 2>&1) -join ' '
    if ($out -notmatch 'connected to') { Say "Still could not connect: $out" Red; exit 1 }
}
Say 'Connected. If the TV asks "Allow USB/network debugging?", choose "Always allow" and press OK.' Cyan
$ok = $false
foreach ($i in 1..40) {
    $state = (& $adb -s $TvHost get-state 2>&1) -join ''
    if ($state -match '^device') { $ok = $true; break }
    Start-Sleep 3
}
if (-not $ok) { Say 'The TV did not allow the connection. Run Install.bat again and press Allow on the TV.' Red; exit 1 }
Say ("TV: " + ((Adb shell getprop ro.product.model) -join '').Trim() + ", Android " + ((Adb shell getprop ro.build.version.release) -join '').Trim()) Green

# Undo.
if ($Uninstall) {
    Adb shell "if [ -f $before ]; then { read c; read e; read t; } < $before; if [ `"`$c`" = null ]; then settings delete secure screensaver_components; else settings put secure screensaver_components `"`$c`"; fi; [ `"`$e`" = null ] || settings put secure screensaver_enabled `"`$e`"; [ `"`$t`" = null ] || settings put system screen_off_timeout `"`$t`"; rm -f $before; fi" | Out-Null
    Adb uninstall $pkg | Out-Null
    & $adb disconnect $TvHost | Out-Null
    Say 'Removed. The TV has its previous screensaver back.' Green
    Say 'Last step: on the TV switch off Developer options > Network/Wireless debugging.' Yellow
    exit 0
}

# 3. Install the app.
Say 'Installing the screensaver app...' Cyan
$r = (Adb install -r (Join-Path $here 'PhotoScreensaver.apk') 2>&1) -join ' '
if ($r -notmatch 'Success') { Say "Install failed: $r" Red; exit 1 }
# TCL TVs block apps from starting until allowed; harmless elsewhere.
Adb shell "appops set $pkg AUTO_START allow 2>/dev/null; appops set $pkg APP_AUTO_START allow 2>/dev/null; true" | Out-Null
# Rough location, only for the temperature on the screensaver.
Adb shell "pm grant $pkg android.permission.ACCESS_COARSE_LOCATION 2>/dev/null; true" | Out-Null

# 4. Copy the pictures into the app.
$pics = @(Get-ChildItem (Join-Path $kit 'pictures') -File | Where-Object { $_.Extension -match '^\.(jpg|jpeg|png|webp)$' } | Sort-Object Name)
foreach ($p in $pics) {
    Say "  copying $($p.Name)"
    $stage = "/data/local/tmp/pet-$($p.Name)"
    Adb push $p.FullName $stage *> $null
    Adb shell "content write --uri $uri/pictures/$($p.Name) < $stage; rm -f $stage" | Out-Null
}
Adb shell "printf 60 > /data/local/tmp/pet-seconds.txt; content write --uri $uri/seconds.txt < /data/local/tmp/pet-seconds.txt; rm -f /data/local/tmp/pet-seconds.txt" | Out-Null

# 5. Make it the screensaver, after 5 idle minutes. The old settings are kept for Uninstall.bat.
Adb shell "[ -f $before ] || { settings get secure screensaver_components; settings get secure screensaver_enabled; settings get system screen_off_timeout; } > $before; settings put secure screensaver_components $pkg/.PhotoDream; settings put secure screensaver_enabled 1; settings put system screen_off_timeout 300000" | Out-Null
$now = ((Adb shell settings get secure screensaver_components) -join '').Trim()
if ($now -ne "$pkg/com.gathin.photodream.PhotoDream" -and $now -ne "$pkg/.PhotoDream") { Say "Warning: screensaver setting reads '$now'" Yellow }

# 6. Show it now.
Adb shell am start -n "$pkg/.SlideshowActivity" | Out-Null
& $adb disconnect $TvHost | Out-Null
Say ''
Say "Done! Your screensaver is on the TV now ($($pics.Count) scenes, one a minute, with the time and temperature)." Green
Say 'Press any button on the remote to leave it. It comes back by itself after 5 minutes of no use.' Green
Say ''
Say 'Last step, for safety: on the TV switch OFF Developer options > Network debugging (or Wireless debugging).' Yellow
