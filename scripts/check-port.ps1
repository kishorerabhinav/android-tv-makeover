# Last step: after switching off network debugging on the TV, prove nobody can connect to it any more.
# Usage: scripts\check-port.ps1 -TvHost 192.168.1.50
param([string]$TvHost)
. "$PSScriptRoot\common.ps1"
$t = Resolve-Tv $TvHost
$ip, $port = $t -split ':'
if (Test-Path $Adb) { & $Adb disconnect $t *> $null; & $Adb kill-server *> $null }
$ping = Test-Connection -ComputerName $ip -Count 2 -Quiet
$c = New-Object Net.Sockets.TcpClient
try {
    $open = $c.ConnectAsync($ip, [int]$port).Wait(3000) -and $c.Connected
} catch { $open = $false } finally { $c.Close() }
Write-Host ("TV reachable on the network: " + $(if ($ping) { 'yes' } else { 'no (is it on?)' }))
if ($open) { Write-Host "Port $port is OPEN: network debugging is still on. Switch it off in Developer options." -ForegroundColor Red; exit 1 }
Write-Host "Port $port is CLOSED: network debugging is off. Done." -ForegroundColor Green
