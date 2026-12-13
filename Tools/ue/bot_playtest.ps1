# bot_playtest.ps1 - run ONE autonomous bot playtest round of the packaged game.
#
# The night-iteration lane's eyes: launches TheCommanderGame.exe with
# -CommanderBotPlaytest=<seconds>, waits for the game to exit itself (the bot
# logs "BOT SUMMARY" then requests a graceful exit), or kills it at timeout.
# The game log (-abslog) is the evidence; nightshift_run.py parses it.
#
# Usage:  powershell -ExecutionPolicy Bypass -File bot_playtest.ps1 [-Seconds 90] [-TimeoutSec 240]
param(
    [string]$Exe = "$env:TEMP\TheCommander_Pkg\Win64\TheCommander\Binaries\Win64\TheCommanderGame.exe",
    [string]$LogDir = "$env:TEMP\TheCommander_Pkg",
    [int]$Seconds = 90,
    [int]$TimeoutSec = 240
)

$ErrorActionPreference = "Continue"

if (-not (Test-Path $Exe)) {
    Write-Output "BOT_FAIL: exe missing: $Exe"
    exit 2
}
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

$runLog = Join-Path $LogDir "_bot_run.log"
if (Test-Path $runLog) { Remove-Item $runLog -Force }

$argv = @(
    "-CommanderBotPlaytest=$Seconds",
    "-windowed", "-ResX=1280", "-ResY=720",
    "-nosplash", "-unattended", "-nopause",
    "-log", "-abslog=$runLog"
)

$workdir = Split-Path $Exe
Write-Output "BOT_START: exe=$Exe seconds=$Seconds timeout=${TimeoutSec}s"
$p = Start-Process -FilePath $Exe -ArgumentList $argv -PassThru -WorkingDirectory $workdir

$exited = $p.WaitForExit($TimeoutSec * 1000)
if (-not $exited) {
    Write-Output "BOT_TIMEOUT: killing after ${TimeoutSec}s"
    try { $p.Kill() } catch {}
    Start-Sleep -Seconds 2
}

if (Test-Path $runLog) {
    $len = (Get-Item $runLog).Length
    Write-Output "BOT_LOG: $runLog ($len bytes)"
    exit 0
} else {
    Write-Output "BOT_FAIL: no log produced"
    exit 1
}
