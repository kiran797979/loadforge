param(
  [ValidateSet('smoke','stress')][string]$Profile = 'smoke',
  [string]$K6 = 'k6',
  [string]$Python = 'py'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $root
$server = $null
try {
  $server = Start-Process -FilePath $Python -ArgumentList '-3.12','fixture/server.py' -PassThru -WindowStyle Hidden
  $ready = $false
  for ($i = 0; $i -lt 50; $i++) {
    try { if ((Invoke-RestMethod 'http://127.0.0.1:8790/health').ok) { $ready = $true; break } } catch {}
    Start-Sleep -Milliseconds 100
  }
  if (-not $ready) { throw 'Fixture did not start' }
  New-Item -ItemType Directory -Force -Path 'results/raw' | Out-Null
  $env:PROFILE = $Profile
  & $K6 run --summary-export "results/raw/$Profile.json" load.js
  if ($LASTEXITCODE -ne 0) { throw "k6 $Profile thresholds failed" }
  & $Python -3.12 report.py "results/raw/$Profile.json" "results/$Profile.html"
  if ($LASTEXITCODE -ne 0) { throw 'Report generation failed' }
} finally {
  if ($server) { Stop-Process -Id $server.Id -ErrorAction SilentlyContinue }
  Pop-Location
}
