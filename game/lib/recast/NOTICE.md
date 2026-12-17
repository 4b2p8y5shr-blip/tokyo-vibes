# recast-navigation (WebAssembly)

Fichiers copiés sans modification depuis le paquet npm `recast-navigation` 0.44.0 (installé dans `tools/recast-nav/`) :

| Fichier ici | Origine |
|---|---|
| `core.mjs` | `@recast-navigation/core/dist/index.mjs` |
| `recast-navigation.wasm.js`, `recast-navigation.wasm.wasm` | `@recast-navigation/wasm/dist/` |

- **recast-navigation-js** (portage WebAssembly) : https://github.com/isaac-mason/recast-navigation-js. Licence MIT, voir `LICENSE`.
- **Recast & Detour** (code C++ compilé dans le `.wasm`) : https://github.com/recastnavigation/recastnavigation. Licence zlib, © 2009-2010 Mikko Mononen.

Le jeu charge ces fichiers par l'importmap de `game/index.html` (`@recast-navigation/core` et `@recast-navigation/wasm`).
Le navmesh lui-même est précalculé par `scripts/09_navmesh.py` dans `game/navmesh3k.bin`.
