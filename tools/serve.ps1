# Sert le jeu en local sous Windows (équivalent de serve.sh). Les fetch() de JSON/MP3 exigent HTTP, pas file://.
# Usage : powershell -ExecutionPolicy Bypass -File app\tokyo-vibes-v1\tools\serve.ps1   puis ouvrir http://localhost:8000
$ErrorActionPreference = 'Stop'
$game = Join-Path $PSScriptRoot '..\game' | Resolve-Path
# Python du projet (.venv) en priorité, sinon celui du PATH (« py » ou « python »)
$root = Join-Path $PSScriptRoot '..\..\..' | Resolve-Path
$py = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { $py = (Get-Command py, python -ErrorAction SilentlyContinue | Select-Object -First 1).Source }
if (-not $py) { throw 'Python introuvable : installer Python 3 ou lancer scripts\00_setup_tools.py' }
Write-Host "Tokyo Vibes : http://localhost:8000  (dossier $game, Ctrl+C pour arrêter)"
& $py -m http.server 8000 --bind 127.0.0.1 --directory $game
