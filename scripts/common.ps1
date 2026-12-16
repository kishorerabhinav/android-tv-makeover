# Shared by the other scripts: finds (or downloads) Google's adb and talks to one TV.
$ErrorActionPreference = 'Continue'   # adb prints normal messages on stderr
$Root = Split-Path $PSScriptRoot -Parent
$Adb = Join-Path $Root 'platform-tools\adb.exe'

function Get-Adb {
    if (Test-Path $Adb) { return }
    Write-Host 'Downloading Google platform-tools (about 7 MB, one time only)...' -ForegroundColor Cyan
    $zip = Join-Path $env:TEMP 'platform-tools-latest-windows.zip'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile $zip -UseBasicParsing
    Expand-Archive $zip -DestinationPath $Root -Force
    Remove-Item $zip
}

function Resolve-Tv([string]$TvHost) {
    if (-not $TvHost) { $TvHost = $env:TV_HOST }
    if (-not $TvHost) { throw 'pass -TvHost <tv ip> or set $env:TV_HOST' }
    if ($TvHost -notmatch ':') { $TvHost = "${TvHost}:5555" }
    return $TvHost
}

# Run "adb shell <cmd>" on the TV and return its output as one trimmed string.
function Tv([string]$cmd) { ((& $Adb -s $script:Tv shell $cmd 2>&1) -join "`n").Trim() }

# Packages that must never be disabled: without them Home, the remote, Wi-Fi, casting, voice, the Play Store,
# Settings, inputs/HDMI or firmware updates can break. scripts\disable-batch.ps1 refuses all of them.
$Protected = @(
    'com.google.android.tvlauncher', 'com.google.android.apps.tv.launcherx', 'com.tcl.launcherx',
    'com.google.android.tungsten.setupwraith', 'com.google.android.apps.mediashell', 'com.google.android.gms',
    'com.google.android.gsf', 'com.android.vending', 'com.google.android.katniss', 'com.google.android.tv.assistant',
    'com.tcl.assistant', 'com.android.tv.settings', 'com.android.settings', 'com.android.providers.settings',
    'com.droidlogic.tvinput', 'com.mediatek.tvinput', 'com.realtek.tv', 'com.tcl.tv', 'com.tcl.inputmethod',
    'com.android.systemui', 'android', 'com.tcl.ttvs', 'com.google.android.tv.remote.service',
    'com.google.android.tvrecommendations', 'com.android.bluetooth', 'com.android.wifi.resources'
)
$ProtectedPatterns = @('tvinput', 'hdmi', 'updater', 'ota', 'cast', 'remote', 'inputmethod', 'bluetooth', 'wifi')
