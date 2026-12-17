# Lance Tokyo Vibes en un double-clic sous Windows (appelé par « Lancer le jeu.bat »).
# Le jeu charge ses données par fetch() (JSON, MP3, GLB) : le navigateur l'interdit en file://,
# il faut donc un petit serveur HTTP local. Ce script :
#   1. trouve Python (.venv du projet, sinon « py » / « python » du PATH) ;
#   2. choisit un port libre à partir de 8000 ;
#   3. démarre le serveur sur 127.0.0.1 (pas visible du réseau) et attend qu'il réponde ;
#   4. ouvre le jeu dans le navigateur par défaut ;
#   5. garde la fenêtre ouverte : la fermer (ou Ctrl+C) arrête le serveur.
#   -NoBrowser : ne pas ouvrir le navigateur (tests automatiques).
param([int]$Port = 8000, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'

function Write-Log([string]$msg) { Write-Host ("[{0:HH:mm:ss}] {1}" -f (Get-Date), $msg) }

try {
    $game = (Resolve-Path (Join-Path $PSScriptRoot '..\game')).Path
    if (-not (Test-Path (Join-Path $game 'index.html'))) { throw "index.html introuvable dans $game" }

    # 1. Python
    $root = Join-Path $PSScriptRoot '..\..\..'
    $py = Join-Path $root '.venv\Scripts\python.exe'
    if (-not (Test-Path $py)) {
        $cmd = Get-Command py, python -ErrorAction SilentlyContinue | Select-Object -First 1
        $py = if ($cmd) { $cmd.Source } else { $null }
    }
    if (-not $py) { throw 'Python 3 introuvable. Installer Python depuis https://www.python.org puis relancer.' }

    # 2. Port libre (un autre serveur peut déjà occuper 8000)
    $free = $null
    for ($p = $Port; $p -lt $Port + 20; $p++) {
        $l = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, $p)
        try { $l.Start(); $l.Stop(); $free = $p; break } catch { }
    }
    if (-not $free) { throw "Aucun port libre entre $Port et $($Port + 19)." }
    $url = "http://127.0.0.1:$free/"

    # 3. Serveur (le chemin contient des espaces : guillemets explicites, PowerShell 5.1 ne les ajoute pas)
    Write-Log "Démarrage du serveur local ($py)"
    $srv = Start-Process -FilePath $py -NoNewWindow -PassThru `
        -ArgumentList @('-m', 'http.server', "$free", '--bind', '127.0.0.1', '--directory', "`"$game`"")
    $ok = $false
    for ($i = 0; $i -lt 60 -and -not $ok; $i++) {
        if ($srv.HasExited) { throw "Le serveur s'est arrêté au démarrage (code $($srv.ExitCode))." }
        try { Invoke-WebRequest $url -UseBasicParsing -Method Head -TimeoutSec 2 | Out-Null; $ok = $true }
        catch { Start-Sleep -Milliseconds 250 }
    }
    if (-not $ok) { throw "Le serveur ne répond pas sur $url." }

    # 4. Navigateur
    Write-Log "Tokyo Vibes : $url"
    if (-not $NoBrowser) { Start-Process $url }
    Write-Host ''
    Write-Host '  Le jeu est ouvert dans le navigateur.'
    Write-Host '  Laisse cette fenêtre ouverte pendant que tu joues ; ferme-la pour arrêter le serveur.'
    Write-Host ''

    # 5. Attendre la fin du serveur
    Wait-Process -Id $srv.Id
}
catch {
    Write-Host ''
    Write-Host "ERREUR : $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
