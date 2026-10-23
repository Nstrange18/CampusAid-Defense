$ErrorActionPreference = 'Stop'
Set-Location (Join-Path (Split-Path $PSScriptRoot -Parent) 'frontend')
if (-not (Test-Path '.env.development.local')) { throw 'Missing local frontend configuration.' }
$env:VITE_API_URL = 'http://127.0.0.1:8019'
$env:VITE_FRONTEND_URL = 'http://127.0.0.1:5179'
$env:VITE_OFFLINE_MODE = 'true'
node node_modules/vite/bin/vite.js --mode development --host 127.0.0.1 --port 5179 --strictPort
