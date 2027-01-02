# run_editor_capture.ps1 — full-editor session for the tick-driven harbor capture.
# UnrealEditor.exe (GUI session, ticking loop) + -ExecutePythonScript; the script
# registers a slate post-tick state machine. An external watcher polls the report
# for status and then kills ONLY the editor PID we started (never blanket taskkill).
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$cand = @("F:\Unreal_engine\UE_5.9", "F:\Unreal_engine\UE_5.8", "D:\Unreal_Engine\UE_5.9", "D:\Unreal_Engine\UE_5.8") |
    Where-Object { Test-Path (Join-Path $_ "Engine\Binaries\Win64\UnrealEditor.exe") } | Select-Object -First 1
if ($env:UE_EDITOR_GUI) { $editor = $env:UE_EDITOR_GUI }
elseif ($cand) { $editor = Join-Path $cand "Engine\Binaries\Win64\UnrealEditor.exe" }
else { throw "[FATAL] no UnrealEditor.exe found (probed UE_5.9/5.8) - set UE_EDITOR_GUI" }
Write-Output "[INFO] repo=$repo editor=$editor"
$script = "$repo\Tools\python\editor_capture_harbor.py"
$report = "$repo\Docs\generated\editor_captures_report.json"
$log = "$repo\CommandCenter\outputs\nightshift\editor_capture_full_20261228.log"

if (Test-Path $report) { Remove-Item $report -Force }
if (Test-Path $log) { Remove-Item $log -Force }

$proj = "$repo\TheCommander.uproject"
# Skill-documented invocation: -ExecutePythonScript EXITS when the script returns
# (state machine never ticks); -ExecCmds=py exec(...) keeps the full editor alive
# and ticking. Forward slashes inside the embedded path (backslashes abort with
# truncated-escape errors). Path has spaces -> whole -ExecCmds value quoted.
$execCmds = "-ExecCmds=py exec(open('C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/python/editor_capture_harbor.py').read())"
$p = Start-Process -FilePath $editor -ArgumentList @("`"$proj`"", "`"$execCmds`"", "-unattended", "-nop4", "-nosplash", "-NoSound", "-log", "-abslog=`"$log`"") -PassThru
Write-Output "EDITOR_PID=$($p.Id)"

$deadline = (Get-Date).AddMinutes(8)
$status = "TIMEOUT"
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 10
  if ($p.HasExited) { Write-Output "EDITOR_EXITED_EARLY code=$($p.ExitCode)"; break }
  if (Test-Path $report) {
    try {
      $j = Get-Content $report -Raw | ConvertFrom-Json
      if ($j.status) { $status = $j.status; Write-Output "REPORT_STATUS=$status"; break }
      $done = @($j.views | Where-Object { $_.ok }).Count
      if ($done -ge 4) { $status = "OK"; Write-Output "REPORT_STATUS=OK (4/4 views)"; break }
    } catch { }
  }
}
if (-not $p.HasExited) {
  Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
  Write-Output "EDITOR_KILLED status=$status"
} else {
  Write-Output "EDITOR_GONE status=$status"
}
Start-Sleep -Seconds 3
if (Test-Path $report) { Get-Content $report -Raw } else { Write-Output "NO REPORT WRITTEN" }
