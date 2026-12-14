param([int]$SinceMinutes = 10)
# Nightshift lane: list fresh in-engine screenshots (HighResShot PNGs) on MAIN.
# Deterministic scan of the package tree + known UE save dirs, newer than cutoff.
$dirs = @(
  (Join-Path $env:TEMP 'TheCommander_Pkg'),
  (Join-Path $env:LOCALAPPDATA 'TheCommanderGame'),
  (Join-Path $env:LOCALAPPDATA 'TheCommander'),
  (Join-Path $env:USERPROFILE 'SavedGames'),
  (Join-Path $env:USERPROFILE 'AppData\LocalLow')
)
$cutoff = (Get-Date).AddMinutes(-$SinceMinutes)
foreach ($d in $dirs) {
  if (Test-Path $d) {
    Get-ChildItem -Path $d -Recurse -Filter *.png -ErrorAction SilentlyContinue |
      Where-Object { $_.LastWriteTime -gt $cutoff } |
      ForEach-Object { Write-Output $_.FullName }
  }
}
