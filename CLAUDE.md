# Tokyo Vibes — consignes pour Claude Code

Tokyo Vibes est un jeu 3D d'exploration de Shinjuku (Three.js 0.160), sans build, contenu dans un seul fichier : `game/index.html`.

**À lire avant toute modification :**
- `docs/SPEC_FONCTIONNELLE.md` : ce que fait le jeu, les règles à ne pas casser (§17).
- `docs/HANDOFF_TECHNIQUE.md` : l'architecture, l'index des sections, les conventions et les pièges (§7).

**Règles :**
- L'interface reste **en français**. Pas de personnage, marque ni logo existants.
- Les **crédits des données** doivent rester visibles : OSM, Overture, PLATEAU.
- Le code de jeu reste dans `game/index.html`, sans bundler. Les fichiers de données restent à côté.
- Fais des modifications locales dans le style dense existant. Ne reformate pas le fichier en entier.
- **Après chaque modification :**
  1. `python3 tools/check_syntax.py`
  2. `python3 tools/make_debug_build.py`
  3. `python3 tools/smoke_test.py` (`SWIFTSHADER=1` sans GPU)
  4. Vérifie les contrôles de non-régression (handoff, §8).
- **Pour lancer le jeu :** `tools/serve.sh`, puis ouvrir http://localhost:8000.
- **Publication :** GitHub Pages publie `game/` à chaque push sur `main` (`.github/workflows/pages.yml`). Avant de pousser, lancer `python3 tools/check_pages.py` : il vérifie le sous-dossier, la casse des noms de fichiers et les fichiers exclus. Garder des chemins relatifs, et des noms de fichiers dont la casse correspond exactement au code. Le mode d'emploi est dans `docs/PUBLICATION_GITHUB.md`.
