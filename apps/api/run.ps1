# Run API from repo root: .\apps\api\run.ps1
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $root
$env:PYTHONPATH = "$root\apps\api\src"
& "$root\apps\api\.venv\Scripts\uvicorn.exe" finsage.main:app --reload --host 0.0.0.0 --port 8000
