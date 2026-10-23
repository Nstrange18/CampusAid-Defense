$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:ENVIRONMENT = 'development'
if (-not (Test-Path '.env.development.local')) { throw 'Missing private development configuration. Do not use production configuration.' }
if (Get-NetTCPConnection -State Listen -LocalPort 8019 -ErrorAction SilentlyContinue) { throw 'Port 8019 is occupied. Inspect its process; do not terminate it blindly.' }
python -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8019 --no-access-log
