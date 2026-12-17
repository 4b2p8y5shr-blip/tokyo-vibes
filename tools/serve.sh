#!/bin/sh
# Sert le jeu en local (les fetch() de JSON/MP3 exigent HTTP, pas file://). Ouvrir http://localhost:8000
cd "$(dirname "$0")/../game" && python3 -m http.server 8000
