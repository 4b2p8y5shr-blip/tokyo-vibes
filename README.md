# Tokyo Vibes

Jeu d'exploration urbaine en 3D dans le navigateur, situé dans 3 km² du vrai Shinjuku (Tokyo).

## Jouer
- **En ligne :** `https://<compte>.github.io/<dépôt>/`. C'est l'adresse GitHub Pages, une fois le dépôt publié (voir `docs/PUBLICATION_GITHUB.md`). Navigateur conseillé : Chrome ou Edge récent, sur un ordinateur avec une carte graphique.
- **En local (Windows) :** double-cliquer sur `Lancer le jeu.bat` (ici ou dans `game/`).
  - Il démarre un petit serveur local et ouvre le jeu dans le navigateur.
  - Garder sa fenêtre ouverte pendant la partie.
  - Double-cliquer directement sur `index.html` ne marche pas : en `file://`, le navigateur bloque le chargement des données.
- **En local (macOS / Linux) :** `tools/serve.sh`, puis ouvrir http://localhost:8000

## Pour aller plus loin
- **Ce que fait le jeu :** `docs/SPEC_FONCTIONNELLE.md`
- **Reprendre le développement :** `docs/HANDOFF_TECHNIQUE.md` et `CLAUDE.md`
- **Publier une nouvelle version :** pousser sur `main`. Le workflow `.github/workflows/pages.yml` republie `game/` sur GitHub Pages en 1 à 2 minutes. Avant de pousser, lancer `python3 tools/check_pages.py`.

## Crédits
- **Données cartographiques :** © OpenStreetMap contributors (ODbL) · Overture Maps (ODbL) · MLIT Project PLATEAU (CC BY 4.0), via open-earth-3d.
- **Bibliothèques :**
  - three.js 0.160 (MIT), chargé depuis jsDelivr ;
  - N8AO (CC0), dans `game/n8ao.js` ;
  - recast-navigation-js (MIT), dans `game/lib/recast/`, voir `LICENSE` et `NOTICE.md` ;
  - polices Google Fonts : Anton, Dela Gothic One, Zen Kaku Gothic New (SIL OFL).
