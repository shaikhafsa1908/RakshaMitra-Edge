# Starts RakshaMitra Edge (project owner: HAFSA SHAIK). Run after the first-time install described in README.md.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $root "backend")
if (-not (Test-Path ".venv\Scripts\Activate.ps1")) { Write-Error "Create the virtual environment first (see README.md)."; exit 1 }
if (-not (Test-Path (Join-Path $root "frontend\dist\index.html"))) { Write-Warning "Frontend not built. Run 'npm install; npm run build' in frontend." }
. .\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
