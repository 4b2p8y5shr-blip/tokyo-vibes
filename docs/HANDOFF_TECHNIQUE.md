# Tokyo Vibes — Handoff technique (pour reprise par une IA / Claude Code)

À lire avec [`SPEC_FONCTIONNELLE.md`](SPEC_FONCTIONNELLE.md), qui décrit le **quoi**. Ce fichier décrit le **comment** : architecture, conventions, pièges et méthode de test.
État : **v21**, publiée en décembre 2026.

## 1. Vue d'ensemble

- **Fichier unique :** tout le code du jeu est dans **`game/index.html`** (~3 260 lignes, ~550 Ko). Il contient le HTML, le CSS et **un seul `<script type="module">`**.
  - Il n'y a ni bundler, ni build, ni TypeScript.
  - Le code est **très dense** : lignes longues, noms courts. C'est le style historique du projet. Garde-le pour les modifications locales et ne reformate pas tout le fichier, sinon les diffs deviennent illisibles.
- **Dépendances :** Three.js **0.160.0**, chargé depuis jsDelivr par un `importmap`. Addons utilisés :
  - EffectComposer, RenderPass, UnrealBloomPass, OutputPass ;
  - RoundedBoxGeometry, BufferGeometryUtils.
- **Occlusion ambiante :** N8AO, recopié dans `game/n8ao.js` et importé dynamiquement.
- **Données chargées par `fetch`** (le jeu doit donc être servi en HTTP, pas en `file://`) :

| Fichier | Rôle |
|---|---|
| `shinjuku.json` (620 Ko) | Ville réelle : routes, chemins piétons, bâtiments, voies ferrées, parc, arbres, libellés, crédits. Produit par `data-pipeline/extract.py`. |
| `humans.json` (6,5 Mo) | Modèles humains « skinnés » et leurs variantes (piétons). |
| `hero.json` (10 Mo) | Corps du héros et pièces de cheveux séparées (salon). |
| `anim.json` | Clips de capture de mouvement (marche, course, etc.). |
| `voices*.mp3` | Banques de voix (dialogues de rue, vendeurs, Wei et Lucas), découpées par horodatage. |
| `radio/radio.json` et `*.mp3` | Stations de radio, extensibles par l'utilisateur. |

- **Exécution :** `tools/serve.sh`, puis ouvrir http://localhost:8000.
- **Assets :** les modèles humains, l'animation, les voix et la musique ont été produits lors de sessions précédentes. Leur provenance et leur licence exactes **ne sont pas documentées ici**. Vérifie-les avant toute diffusion publique.

## 2. Arborescence du paquet

```
tokyo-vibes/
  CLAUDE.md                ← consignes courtes pour Claude Code
  game/                    ← LE JEU (ce qui est publié)
  docs/SPEC_FONCTIONNELLE.md
  docs/HANDOFF_TECHNIQUE.md
  tools/
    serve.sh               ← serveur HTTP local
    check_syntax.py        ← node --check du module JS
    make_debug_build.py    ← build/debug/ = game/ + crochets de test (__dbg, __camOv, __noRender)
    smoke_test.py          ← Playwright : charge, joue, captures, échoue si erreur JS
  data-pipeline/
    extract.py             ← régénère shinjuku.json depuis les sources ouvertes
    preview.py             ← rendu matplotlib de shinjuku.json (contrôle visuel)
```

## 3. Repère, unités, conventions

- **Unités :** 1 unité = 1 m.
- **Axes :**
  - **X = est**, **Z = sud**, Y = haut ;
  - nord en haut sur les cartes ;
  - le cap `th` se mesure avec `atan2(dx, dz)`.
- **Zone jouable :** |x|, |z| ≤ **`HALF` = 500**. `LIM` est la limite dure des collisions.
- **Passage des données au jeu :** x_jeu = x_données − 650 ; z_jeu = 2600 − y_données. Cette conversion est faite dans `extract.py` ; `shinjuku.json` est déjà dans le repère du jeu.
- **Hauteurs :**
  - **sol à `FY` = .15** et `groundY()` renvoie .15 partout ;
  - routes à ≥ .162, marquages à .19, voitures posées à y = .16 ;
  - viaduc : `RVH` = 7,2, rails à `RAILY` = RVH + .03.
- **Conduite à gauche :** la normale « gauche » d'une direction (fx, fz) est (fz, −fx). Voir `laneOff`.

## 4. Index des sections de `game/index.html`

Les numéros de ligne sont ceux de la v21. Les en-têtes `/* ===== … ===== */` marquent les grandes sections ; `↳` marque les sous-sections `/* ----- … ----- */`. Pour retrouver une section : `grep -n "===== nom"`.

| Ligne | Section |
|---|---|
| 250 | base |
| 272 | sky & environment |
| 306 | textures |
| 415 | merged city geometry |
| 458 | city layout: real Shinjuku (OpenStreetMap + PLATEAU data) |
| 462 | ↳ road graph |
| 476 | ↳ spatial grid of road segments |
| 490 | ↳ solids: axis boxes and building polygons in a static grid |
| 501 | ↳ generic triangle buffers |
| 528 | ↳ buildings from footprints |
| 537 | ↳ shops, parking, apartment, tower: placed on real lots |
| 623 | ↳ Résidence Fujimi (moved onto a quiet lot near the Gyoen) |
| 626 | ↳ the sky deck on top of the Tokyu Kabukicho Tower |
| 647 | ↳ Gyoen corner: lawns and a few more trees inside the real outline |
| 649 | ↳ spawn: Shinjuku Station east exit plaza |
| 652 | ↳ ground, roads, markings |
| 678 | ↳ railway (JR / Seibu): tracks on a walled viaduct, the big avenues pass underneath |
| 733 | ↳ Shinkansen running through on the viaduct (scenery only: nobody can board) |
| 787 | ↳ Shinjuku Gyoen corner + street trees from the survey |
| 791 | ↳ buildings: real footprints, PLATEAU heights, Japanese street fronts |
| 830 | ↳ street furniture along the real streets |
| 855 | ↳ blue street-name plates at junctions (Japanese name + romaji) |
| 866 | ↳ metro entrances at the real stations |
| 889 | helpers: matrices |
| 894 | street lamps (can fall) |
| 907 | traffic lights at the real signalised junctions |
| 937 | loose props: vending machines, bins, cones |
| 953 | trees |
| 1013 | characters (articulated, textured) |
| 1065 | realistic humans (skinned, mocap) |
| 1163 | enterable shops |
| 1516 | cars |
| 1623 | pedestrians |
| 1695 | particles |
| 1718 | birds |
| 1753 | gifts |
| 1780 | rain |
| 1786 | post |
| 1801 | audio |
| 1859 | radio |
| 1880 | input |
| 1892 | game state & spawn |
| 1915 | physics helpers |
| 1937 | collision resolution |
| 1961 | pedestrian ragdolls (verlet) |
| 2027 | per-frame updates |
| 2116 | actions |
| 2184 | minimap: a 260 m window of the real streets, north up |
| 2212 | Résidence Fujimi: penthouse + rooftop terrace |
| 2278 | economy: money, energy, inventory, shops |
| 2359 | stray cats |
| 2403 | street conversations |
| 2442 | bicycles: NPC cyclists + rideable bikes |
| 2511 | map edge: police roadblocks on the roads leaving the 1 km zone |
| 2535 | drivers in moving cars, the hero at the wheel, carjacking |
| 2556 | coin parking with a tagged back wall |
| 2613 | underground metro (Neon line) |
| 2681 | detailed map (M) with discoverable places |
| 2712 | hero look: bald hero bodies + separate hair pieces, the stylist UI |
| 2765 | cheat menu (K) |
| 2800 | achievements |
| 2818 | day / night |
| 2851 | police: wanted level, patrol cars, chases, arrests |
| 2976 | combat: health, melee combos, firearms with aim assist |
| 2985 | ↳ weapon meshes (barrel along +z, grip at origin) |
| 3006 | ↳ static solid grid for bullet rays |
| 3020 | ↳ target list (anything that can be hit) |
| 3027 | ↳ health |
| 3056 | ↳ melee: jab → cross → hook combo with full-body animation |
| 3118 | ↳ firearms |
| 3169 | ↳ pickups: weapons and ammo boxes hidden around the city |
| 3191 | ↳ HUD |
| 3198 | ↳ mouse: left = fire (or punch with a click), right = aim; wheel while aiming = switch weapon |
| 3214 | loop |

## 5. Structures de données clés

### Réseau routier `RNET`
- **Nœuds :** `{i, x, z, e[], deg, r, sig, X}`.
- **Arêtes :** `{i, a, b, pts, cum, len, w, hw, l, o, c, rk, v, n, en}`, avec :
  - `pts` : la polyligne ; `cum` : les longueurs cumulées ;
  - `w` / `hw` : largeur et demi-largeur ;
  - `l` : nombre de voies ; `o` : sens unique ;
  - `rk` : rang (trunk 6 … living_street 0, voir `RANK`) ;
  - `n` / `en` : nom japonais et romaji.
- **Fonctions associées :**
  - `edgeAt(e, s, out)` → [x, z, dx, dz] à l'abscisse s ;
  - `nearRoad(x, z, maxD, filter)` → objet partagé `NR {e, k, t, d, s, side, x, z}` (attention : il est réutilisé à chaque appel) ;
  - `roadGap`, `onRoad`, `RGRID` (grille spatiale).

### Solides et collisions
- **Solides :** `solids` contient des boîtes AABB ou des polygones (`polyBox(P, h, {bld})` → `.poly`). Ils sont rangés dans une grille statique construite paresseusement (`sgBuild`, `solidsNear`), avec un parcours de « queue » pour les solides ajoutés après.
- **Fonctions de collision :**
  - `free(x, z, r)` : la position est-elle libre ? Utilisé par tous les placements ;
  - `collide(x, z, r, …)` : repousse le joueur ou un véhicule ;
  - `inSolid(x, y, z)` : utilisé par les rayons et la caméra.
- **Viaduc (v21) :**
  - Il n'est **pas** dans `solids`. C'est un **champ de distance signé** sur une grille de 1 m (`RF`, exposé par `var RFD`) : `railB(x, z) < 0` signifie solide.
  - `free`, `collide` (via `railPush`), `inSolid` et `spotOK` le consultent.
  - Champs internes : `F` = intérieur du viaduc ; `G` = sous un pont routier ; `B = max(F, −G)`.
  - Le rendu (murs, tablier, dessous des ponts) est produit par *marching squares* sur ces champs.
  - Depuis le 2026-12-11, `railB(x, z, y)` prend la hauteur logique : au sol, `B0` garde les voies fermées sous les ponts routiers relevés ; au-dessus de 2,5 m, `BD` ouvre le tablier et les dalles. Tous les appels à `collide` passent `y`.

### Niveaux (`LAY`, étapes 8 et 10)
- Couches `road` (ponts routiers sur les arêtes `e.lay`), `foot` (trottoirs suspendus, dont ceux générés de part et d'autre des ponts), `area` (dalles) et `step` (escaliers OSM et escaliers générés `gen:1`).
- `LAY.y(l,x,z)` donne la hauteur logique, `LAY.at(x,z,y)` la couche atteignable (marche ≤ 0,6 m) et `LAY.ah` la hauteur d'une dalle plafonnée par la rampe voisine.
- Sur une arête relevée, les voitures de trafic (`carLy`) et les piétons (`pedGY`) prennent la hauteur du tablier.
- Escaliers générés (règle) : des dalles de plus de 3 m vers les trottoirs, jamais à moins de 14 m des voies. `?gstair=0` les retire.
- Tout objet posé sur les voies (quais, auvents, rampes lumineuses, panneaux) doit passer par `RLF.rail(mesh)`. Sinon il garde la hauteur du viaduc là où les voies sont abaissées en gare et traverse le pont du Kōshū. Le quai Shinkansen a été corrigé le 2026-12-11.

### Bâtiments
- `BLD` contient `{P (anneau CCW x,z), h, m (hauteur de base), n, k, area, cx, cz, x0..z1, keep}`.
- `keep = false` retire un bâtiment ; `clearQuad(Q)` retire **tous** ceux qui touchent un quadrilatère. **À manier avec prudence**, il a déjà supprimé des tours par erreur.
- `bEdges(b)` donne les murs, avec la normale extérieure (dz, 0, −dx). `bldAt(x, z)` ignore les volumes surélevés (m ≥ 2).
- `realBuilding(b)` génère façades, vitrines, enseignes, balcons, parapets, climatiseurs et collision.
- Les géométries sont fusionnées dans des `Bk` (seaux par matériau) et des **`GBuf`**. Ces noms évitent un conflit : `GB` et `RG` sont déjà pris par des couleurs jour/nuit.
- **Façades (étape 10) :** 20 styles `FT[0..19]`, choisis dans `realBuilding` par l'usage PLATEAU (`UT[us]`), la hauteur, un hachage fixe du bâtiment, et l'étiquette OSM `building=parking|hotel|warehouse` quand elle existe.
  - Les textures sont cuites dans Blender par `scripts/10_facades.py`, dans `game/textures/fac/fac_NN_{c,n,m,g}`. Le chargement se fait par `await` avant la construction (`FACB`).
  - `facadeB(t,i)` produit le matériau ; le canal émissif = masque `_g` × cellules allumées (`t.p`, `t.lit`). Le shader d'intérieurs `IMAP` lit les cellules 8 × 8 : garder 8 travées × 8 étages par tuile.
  - Les index 0 à 12 gardent leur rôle (`ty===0||2` : pilastres 3D, `ty===3` : bandeaux, `ft.balc` : balcons 3D). `?fac=0` ou une image manquante → façade canvas `facade(t)`.
- **Équipements de toit :** GLB `models/roof_*.glb` (`scripts/10_roof_kit_blender.py`), positions dans `RFP`, instanciés par tuile de 600 m. Repli : anciennes boîtes et `TANKS`.

### Lieux placés sur la carte réelle
- **Boutiques :** `shops`, placées via `SHOPWANT` (type et position cible) sur des murs de bâtiments en bord de rue.
  - `sh.k` = **index du type dans `Object.keys(SHOPINFO)`**. Il sert d'index dans l'atlas d'enseignes : ne pas le renuméroter autrement (bug v20 corrigé).
- **`findLot()` :** cherche une parcelle libre pour `PARK` (le parking) et l'appartement (`AX0`, `AX1`, `AZ0`, `AZ1`, `AOX`, `AOZ`, `AWX`, `ALIFT`).
  - L'intérieur de l'appartement est en coordonnées locales, groupe placé en (AWX, AH, AOZ).
  - **Parking (2026-12-11) :** `PARK` est un quadrilatère fixe `Q` sur l'esplanade au carrefour (466,9 ; 236,9), choisi par l'utilisateur d'après une capture, indépendamment des données. Côtés à moins de 6,5 m d'une rue : pas de mur.
  - **Parc sauvage `WILD` :** le vide de l'îlot autour du parking (polygone `WILD.poly`) est planté par règles déterministes (`GH`) : arbres dans `trees`, arbustes, touffes, sentier en terre, troncs (solides bas), rochers. `?wild=0` le désactive. Navmesh à recuire si on le modifie.
- **Tour :**
  - `KBT` = le bâtiment de la Tokyu Kabukicho Tower ;
  - `TC` = centre du Sky deck, en **porte-à-faux** sur le bord du toit côté gare ;
  - `DECKY` = hauteur du deck, `DECKR` = son rayon ;
  - `EVX`, `EVZ`, `EVN` = ascenseur au sol, trouvé par une recherche en anneaux d'un point libre hors bâtiments.
- **Autres positions :**
  - `SUBDEF` : 4 stations de métro ;
  - `START = {x: −248, z: −20, th: 2.875}` : sortie est ;
  - `CPLPOS` : position du couple devant le bar ;
  - `POLICE` : les barrages ;
  - `SJ.labels` : les lieux nommés (east, alta, kabukicho, ichibangai, goldengai, nichome, isetan, toho, kbtower, sanchome, gyoen, omoide), chacun avec `{x, z, ja, en}`.

### PNJ et véhicules
- **Piétons :**
  - champs : `e, s, pd, side`, avec les états walk, cross, wait, return et flee ;
  - trottoirs : `SWO` (décalage par côté) et `swPt` ;
  - fonctions : `pedNextEdge`, `pedSnap`, `pedEdgeRandom`.
  - densité : `PHOT` (gares, lieux, arrêts de bus) et `PDENS` (poids par arête), utilisés par `PEDW` et `pedNextEdge` ;
  - foule Recast/Detour (étape 9) : `CRW`, `crowdTick`, `crowdPed`, `crowdAdd`, `crowdDrop`, `crowdMe`, `roamHot`. Les piétons à moins de `CRW.R` = 95 m de la caméra sont des agents (`p.ag`), avec l'état `roam` en plus. Le navmesh est `game/navmesh3k.bin`, cuit par `scripts/09_navmesh.py` : **à recuire après toute modification des rues, des passages, des solides ou du viaduc.** `?crowd=0` désactive la foule (230 piétons). Voir `docs/etape9_foule_recast.md` à la racine du dépôt.
- **Personnages et vêtements (étape 11) :** classe `Human`, matériau `humMat` (un par instance, clé de programme `hum`).
  - La couleur vient toujours des 8 zones `slot` (0 peau, 1 cheveux, 2 haut, 3 bas, 4 chaussures, 5 accessoire, 6 chemise, 7 sombre), tirées au hasard. Les zones sont nettes : le maillage est découpé à leurs limites.
  - `humans.json` et `hero.json` ajoutent à chaque variante un bloc `uv1` (Uint16 ÷ 65 535, offset `o1` dans l'en-tête). L'ancien `uv` reste celui du visage (u > 1,5).
  - Textures `game/textures/hum/<tenue>_n.jpg` (normales tangentes, canal uv1) et `_d.jpg` (R occlusion, G couleur × 1/1,6, B rugosité × 1/2), listées dans `hum.json`. Elles sont chargées avant `HUM.ready` (et dans `loadHero` pour `hb_*`).
  - Fonctions : `humUV1`, `loadHumTex` et `humTex(mat, tenue)`, appelée par le constructeur et par `setVariant`. Le define `HUMDET` active la carte de détail dans le shader. `?hum=0` désactive les cartes.
  - Pour régénérer : `scripts/11_clothes.py`, qui relit les originaux sauvegardés dans `work/clothes/orig/`. `--restore` les remet en place.
- **Trafic :**
  - champs des voitures : `c.e, c.s, c.pd, c.li, c.lo, c.nx` ;
  - fonctions : `carEdges`, `carPose`, `nextCarEdge`, `spawnTraffic`, `updTraffic`.
- **Feux :** `INTS`, avec `lightState(I, axe)` et `pedWalk(X, axe)`.
- **Police :** voitures dans `PCARS`, agents dans `COPS`.
  - Navigation par Dijkstra sur `RNET` : `pgInit`, `pgNear`, `pgPath`, `pgRoute`.
  - Chaque voiture suit `pc.pts` (avec décalage de voie dans p[2]), recalculé toutes les 1,5 s.
- **Shinkansen :**
  - `SHK.routes` : 2 itinéraires trouvés automatiquement par Dijkstra sur le graphe des voies, avec une pénalité pour les virages et des aiguillages limités à 0,35 rad ;
  - `SHK.trains` : les rames, mises à jour par `updShinkansen(dt, D)` dans la boucle ;
  - géométrie procédurale : profil balayé, nez lofté, couleurs par sommet.
- **Affluence et parapluies (déc. 2026) :**
  - `PDH` donne l'affluence par heure (creux 0,2 vers 4 h, pointes 1 à 8 h et 18–19 h). `PDEN.k` est interpolé dans `updRfx`, × 0,85 sous la pluie.
  - Chaque piéton a un tirage `p.dk`. Si `p.dk > PDEN.k`, le piéton passe à l'état `away` (rangé en x = z = 1e5, ni dessiné, ni agent) ; il revient en `walk` sur son arête quand l'affluence remonte. Ces bascules ne se font **qu'hors champ** (à plus de 45 m et hors du frustum, ou au-delà de `PDRAW`). Les états `alley`, `chat`, les agents et les humains du pool ne partent jamais.
  - Parapluie (`drawPed`) : sous la pluie, ouvert si `p.uo < 0,88 × UMB.k`. `UMB.k` monte en ~10 s, donc les parapluies s'ouvrent progressivement. Par grand soleil, quelques ombrelles (`p.um && p.uo < 0,14`). Sinon, fermé. Le téléphone est masqué quand le parapluie est ouvert.

### Ambiance sonore de la ville (déc. 2026)
- **Section « city soundscape »**, juste après `sfx`. Tout passe par `CS.bus` → `ambG`, donc l'étouffement en intérieur (`muffle`) s'applique.
- **`csZones(x, z)`**, appelée toutes les 0,5 s à la position du joueur ou de sa voiture, renvoie des poids de 0 à 1, lissés dans `CS.w` :
  - `blvd` : route de rang ≥ 4 proche et trafic dense ;
  - `alley` : ruelle animée. Elle vient de trois sources : une rue de rang ≤ 1 ; un tracé piéton `alleys` (segments mis en cache dans `CS.aSeg`) ; ou moins de 25–70 m d'un lieu nocturne `CSLIFE` (Golden Gai, Omoide Yokocho, Kabukicho, Ichibangai, Nichōme). Ce dernier cas existe parce que les ruelles du Golden Gai ne sont pas dans les données ;
  - `crowd` : piétons dans un rayon de 40 m ;
  - `life` : proximité d'un lieu nocturne ;
  - `park` : Gyoen ou `WILD` ;
  - `sta` : gare ;
  - `under` : sous le viaduc.
- **`csTick`** règle le gain des boucles : rumeur de trafic, pneus, chaussée mouillée, murmure de foule, vent, feuillage, grondement sous le viaduc, bourdonnement des néons, réverbération. Il déclenche aussi des événements :
  - voitures qui passent, scooters, klaxons ;
  - signaux sonores des passages piétons (`pedWalk`) ;
  - fragments de voix filtrés (`csGrain`) ;
  - carillon de porte et « いらっしゃいませ » près des boutiques ;
  - arcade et verres la nuit ;
  - moineaux, corbeaux, grillons ;
  - mélodie de quai (originale) et annonce indistincte en gare ;
  - claquement des rails au passage des trains (`SHK.trains[].near`).
- Le son se coupe en pause et dans les sous-scènes. Il est réduit dans la tour et l'appartement.

### Rendu (déc. 2026)
- Les passes s'enchaînent ainsi : bloom → OutputPass → `gradeP` → `smaaP` ou `fxaaP`.
  - `gradeP` : étalonnage néon (split toning, saturation, courbe en S, vignette, grain). `?grade=0` le coupe.
  - Anticrénelage : `smaaP` (SMAA) au niveau GFX > 0, `fxaaP` (FXAA) au niveau 0 ; c'est `aaApply()` qui choisit. `?aa=0` le coupe.
- **Résolution adaptative :** `GFX.rs` vaut de 0,7 à 1, appliqué par `applyRes()`. `gfxMon` le baisse de 0,1 sous 40 fps et le remonte au-dessus de 56 fps, mais pas dans les 20 s qui suivent une baisse. Le niveau GFX ne baisse qu'une fois `rs` au minimum. `?rs=0` désactive.
- **Chaussée mouillée :**
  - `WET.k` suit la pluie et baisse la rugosité du sol et des trottoirs.
  - `RFX` dessine jusqu'à 360 traînées additives de reflets sous les lampadaires (`lampObjs`), les vitrines (`shops`) et les distributeurs (`vend`), recalculées une image sur deux. `?wet=0` les coupe.
- Écartés pour l'instant : les ombres en cascade (CSM), à cause du patch de shader PCSS et du coût sur les GPU modestes ; les textures KTX2, car il faudrait installer les outils de conversion `toktx`/`basisu`.

### État global
- `S` : état de jeu (mode, argent, énergie, inventaire, `tod` = heure, `inTower`, `inApt`, `sub`, `ui`…).
- `Pl` : position et cap du joueur.
- `WANT` : niveau de recherche.
- `ARM`, `WPN` : armes.
- `GFX` : qualité graphique.
- `DN.D` : facteur de jour (1 = plein jour, 0 = nuit) ; s'en servir pour les éclairages nocturnes.

## 6. Code mort / stubs (à nettoyer prudemment)

**Les stubs :**
- La section qui précède `helpers: matrices` (venue de `stubs.js`) définit des **stubs** pour des systèmes supprimés en v20 :
  - `STATIONS`, `STENT`, `TCARS`, `trains`, `TI`, `updTrains`, `trainCam`, `boardTrain`… (métro aérien) ;
  - `FW`, `updFerris`, `startRide` (grande roue) ;
  - `GZ`, `drawClock` (horloge de Ginza) ;
  - `GC`, `GHED`, `GSW`, `PC`, `TEA`, `pondPts`, `gyoLoop`, `BRIDGES`, `onBridge`, `bridgeH` (ancien Gyoen) ;
  - `updBoats` (no-op).
- Ils existent pour que le code appelant continue de tourner.

**Reliquats de la grille :**
- `blocks` est toujours déclaré (tableau vide), reliquat de l'ancienne ville en grille.
- `S.train` et `TI` servent encore au **métro souterrain** (`boardSubway`). Ne pas les supprimer sans vérifier.

**Méthode de nettoyage :**
- Supprimer un stub, puis lancer `grep` sur ses usages, puis `tools/check_syntax.py`, puis `tools/smoke_test.py`.

## 7. Pièges connus (lire avant de modifier)

1. **TDZ des `const`/`let` au niveau module.** Le code s'exécute de haut en bas pendant la construction de la ville.
   - Une fonction déclarée plus bas est « hoistée » et donc appelable plus tôt.
   - En revanche, si elle lit un `const` défini plus bas, elle lève une ReferenceError.
   - **Exemple v21 :** `free()` lit le viaduc via `var RFD;` (sans initialiseur !). Un `var RFD = null` placé plus bas remettait le champ à `null` après sa construction.
2. **Ordre de construction :** routes → viaduc → Shinkansen → arbres → bâtiments → mobilier → feux → … Tout placement qui appelle `free()` ou `spotOK()` doit venir **après** la construction des solides qu'il doit éviter.
   - Les bâtiments ajoutent leurs solides dans `realBuilding`, donc après le viaduc. Le placement de l'ascenseur de la tour utilise `bldAt` et `inPoly` pour cette raison.
3. **Patch de shader des ombres (PCSS) :** il modifie `THREE.ShaderChunk.shadowmap_pars_fragment` par insertion à un index. Il dépend donc de **Three 0.160** : ne pas monter de version sans le re-tester. Les ombres douces ne s'appliquent que si `shadow.radius > 8.5`.
4. **Auto-dégradation graphique :** en headless (rendu logiciel), le FPS est faible et `gfxMon` baisse la qualité. Dans les tests, poser `GFX.user = true`.
5. **`nearRoad` renvoie un objet partagé (`NR`) :** le copier si on en garde plusieurs.
6. **Enseignes de boutique :** `sh.k` doit rester l'index du type (voir §5).
7. **`clearQuad`** supprime tout bâtiment qui touche le quadrilatère. Ne pas l'utiliser près des monuments (KBT, Toho…).
8. **Matériaux double face :** `DoubleSide` exige un ordre des sommets cohérent avec la normale fournie, sinon l'éclairage s'inverse. Voir `quad()` dans la section railway.
9. **Copyright :** pas de personnage ou de marque existants dans les modèles ni les textures (voir la spec, §17).

## 8. Tester

```bash
python3 tools/check_syntax.py                 # syntaxe (node requis)
python3 tools/make_debug_build.py             # build/debug/ avec crochets
pip install playwright pillow && playwright install chromium
python3 tools/smoke_test.py                   # charge, joue 8 s, capture, code retour ≠ 0 si erreur JS
python3 tools/smoke_test.py mes_etapes.json   # scénario
```

**Options :**
- Sans GPU : `SWIFTSHADER=1`.
- Pour un Chrome spécifique : `CHROME=/chemin/chrome`.
- Sans Internet : `make_debug_build.py --local-three`, puis `cd build/debug && npm i three@0.160.0`.

**Format d'un scénario :** liste de `["nom", "code JS évalué dans la page", attente_ms]`. Un nom commençant par `_` ne produit pas de capture. Captures dans `build/shots/`.

**Crochets disponibles dans le build de debug :**
- `window.__dbg.<objet>` : getters vers `S`, `Pl`, `hero`, `cars`, `traffic`, `peds`, `shops`, `RNET`, `SJ`, `BLD`, `START`, `WANT`, `PCARS`, `COPS`, `spawnPolice`, `wantedAdd`, `GFX`, `applyGfx`, `cheatPlaces`, `cheatTeleport`, `action`, `openBigMap`, `openCheat`, `SHK`, `railB`, `SUBWAY`, `ARM`, `WPN`, `ach`, `ACHS`, `gifts`, `PARK`, `TC`, `POLICE`, `renderer`, `scene`. La liste est dans `make_debug_build.py`.
- `window.__camOv = [px, py, pz, lx, ly, lz, fov]` : caméra libre ; `null` pour la relâcher.
- `window.__noRender = true` : simulation sans rendu, plus rapide.

**Exemple de scénario :**
```json
[["_init","(()=>{const D=__dbg;D.GFX.user=true;D.GFX.lvl=0;D.applyGfx();D.S.tod=14;return 1})()",3000],
 ["_tp","(()=>{const D=__dbg,p=D.cheatPlaces()[1];D.cheatTeleport(p);return p.n})()",2500],
 ["tour","1",300],
 ["_police","(()=>{const D=__dbg;D.wantedAdd(10);D.spawnPolice();return D.PCARS.length})()",8000],
 ["poursuite","1",300]]
```

**Contrôles de non-régression recommandés après chaque modification :**
- aucune erreur JS ;
- 16 boutiques ;
- environ 70 véhicules de trafic (`NTRAF`, 44 avant l'étape 5c) ;
- environ 520 piétons (230 avec `?crowd=0`, avant l'étape 9) ;
- 2 rames de Shinkansen ;
- `railB(START.x, START.z) > 0` ;
- l'ascenseur de la tour mène au deck (`action()` près de EVX/EVZ → `S.inTower`) ;
- l'appartement et le métro sont accessibles ;
- la police rejoint le joueur ;
- marcher vers l'ouest depuis START s'arrête contre le viaduc.

## 9. Régénérer la carte (`data-pipeline/`)

**Sources (clones git, en lecture seule) :**
- https://github.com/Mira190/open-earth-3d : `web/data/shinjuku/{game,buildings,places}.json` et `cities/shinjuku/kabukicho_osm.json`. Ces fichiers proviennent d'OSM, d'Overture et de PLATEAU.
- https://github.com/ykawai6581/michi_app : `public/data/modern/shinjuku-osm.geojson`, pour les noms de rues.

**Commandes :**
```bash
git clone --filter=blob:none https://github.com/Mira190/open-earth-3d /tmp/osm/oe
git clone --filter=blob:none https://github.com/ykawai6581/michi_app /tmp/osm/michi
OE_DIR=/tmp/osm/oe MICHI_DIR=/tmp/osm/michi python3 data-pipeline/extract.py game/shinjuku.json
cd game && python3 ../data-pipeline/preview.py   # → preview.png
```

**Contenu de `shinjuku.json` :**
- `src` (crédits) et `half` ;
- `roads[{c, o, l, w, v, n, en, b, p}]` ;
- `peds` (polylignes piétonnes) ;
- `bld` (2 708 bâtiments, dont certains retirés en jeu) et `far` (884 tours de fond) ;
- `rail[{t: 'rail' | 'platform', p}]` ;
- `parks`, `trees`, `labels`.

**Après une régénération :** les positions codées en dur dans `SHOPWANT`, `SUBDEF` et `START` peuvent devoir être ajustées. Relancer le smoke test.

## 10. Publication

- **GitHub Pages (version de référence) :** https://4b2p8y5shr-blip.github.io/tokyo-vibes/. Chaque push sur `main` publie `game/`. Avant de pousser, lancer `tools/check_pages.py`. Le mode d'emploi est dans `docs/PUBLICATION_GITHUB.md`.
- **Ancien artifact :** une version plus ancienne existe sur claude.ai, sous le titre « Tokyo Vibes » (slug `7b78d836-5ca3-4444-b4f0-d35f22a4a63a`, v21).
- **Ailleurs :** on peut publier le contenu de `game/` tel quel sur n'importe quel hébergement statique (GitHub Pages, Netlify…). L'`importmap` charge Three.js depuis jsDelivr.

## 11. Historique récent

- **v18 :** voitures détaillées, conducteurs et carjacking ; coups de poing avec immunité de Wei, de Lucas et du bar NIJI ; police, niveau de recherche, poursuites.
- **v19 :** deux fois plus de polygones ; ombres PCSS, N8AO et niveaux graphiques ; nouvelle animation de combo ; points de vie des PNJ ; armes à feu avec aide à la visée ; munitions et objets à ramasser.
- **v20 :** remplacement de la ville en grille par **le vrai Shinjuku sur 1 km²** (OSM, PLATEAU) :
  - trafic, piétons, feux et police réécrits sur le graphe réel ;
  - cartes avec noms de rues ;
  - Sky deck de la Tokyu Kabukicho Tower ;
  - retrait du métro aérien, de la grande roue, de l'horloge de Ginza et de la rivière.
- **v21 :** voies sur un viaduc fermé avec passages routiers dessous ; 2 Shinkansen ; suppression des lanternes et fils flottants.
- **Déc. 2026 (GitHub Pages) :**
  - ambiance sonore par zone : boulevard, carrefour, ruelle animée, parc, gare, sous le viaduc ;
  - anticrénelage SMAA/FXAA, étalonnage néon, résolution adaptative ;
  - chaussée mouillée avec reflets ;
  - affluence selon l'heure ;
  - parapluies seulement sous la pluie.
