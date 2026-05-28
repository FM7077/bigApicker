$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$frontend = Join-Path $root "frontend"
$backendStatic = Join-Path $root "backend\static"

Push-Location $frontend
npm install
npm run build
Pop-Location
Write-Output "Static frontend synced to $backendStatic"
