# Tokyo Vibes — Spécification fonctionnelle

Version du jeu décrite : **v21** (décembre 2026). Ce document décrit **ce que le jeu fait** pour le joueur. Le fonctionnement technique est dans [`HANDOFF_TECHNIQUE.md`](HANDOFF_TECHNIQUE.md).

Conventions :
- « **DOIT** » marque un comportement en place qu'une évolution ne doit pas casser.
- « *(évolution)* » marque une idée qui n'est pas encore faite.

---

## 1. Vision

Tokyo Vibes est un **jeu d'exploration urbaine en 3D, à la troisième personne, dans le navigateur**. Il se joue dans **1 km² du vrai quartier de Shinjuku (Tokyo)**, reproduit à l'échelle 1:1 à partir de données cartographiques ouvertes.

L'ambiance passe avant le défi : flâner, cycle jour/nuit, néons, pluie, radio, boutiques. Une couche « bac à sable » s'y ajoute : voler des voitures, se battre, tirer, fuir la police.

- **Public :** joueur occasionnel, adulte (violence légère, pas de sang).
- **Langue :** toute l'interface est **en français**. Les enseignes et les noms de lieux sont en japonais, avec une transcription romaji ou anglaise.
- **Plateformes :**
  - navigateur de bureau récent avec WebGL2 (Chrome, Edge, Firefox, Safari) ;
  - tablette ou téléphone en mode tactile simplifié.
- **Distribution :** un dossier statique (une page `index.html` et ses fichiers de données) servi en HTTP. Il n'y a ni serveur de jeu, ni compte, ni réseau multijoueur.

## 2. Boucle de jeu

1. Le joueur apparaît sur la place de la **sortie est de la gare de Shinjuku**, à 16 h 30, avec ¥ 5 000.
2. L'objectif affiché est de **trouver les 23 cadeaux** (🎁 x / 23) :
   - un dans chacune des 16 boutiques ;
   - un au sommet de la Tokyu Kabukicho Tower ;
   - un sur la terrasse de l'appartement ;
   - le reste dans les rues.
   Une flèche indique la distance au cadeau le plus proche.
3. Les objectifs secondaires sont les **22 succès** (§13) et la **découverte des lieux** sur la grande carte.
4. Le joueur gagne de l'argent en ramassant des pièces dans les rues. Il le dépense dans les boutiques : nourriture pour l'énergie, vêtements, objets.
5. Il n'y a pas d'écran de fin. Le jeu est un bac à sable sans limite de temps. Le meilleur score et les succès sont sauvegardés dans le navigateur.

## 3. Écran titre et menus

- **Écran titre :**
  - logo et trois entrées : Jouer, Mission, À propos ;
  - navigation au clavier avec les flèches, validation avec Entrée ou Espace ;
  - le bouton Jouer reste désactivé tant que le chargement n'est pas fini ; une ligne de statut affiche « Chargement… » puis « Prêt. Appuie sur Entrée ».
- **Panneau Mission :** explique l'objectif des cadeaux, le point de départ et le cycle jour/nuit.
- **Panneau À propos :**
  - commandes ;
  - description de la carte réelle ;
  - **crédits des données, obligatoires** : « © OpenStreetMap contributors (ODbL) · Overture Maps (ODbL) · MLIT Project PLATEAU (CC BY 4.0) — via open-earth-3d ».
- **Pause** (Échap ou P) : met le jeu en pause et affiche le menu.

## 4. Commandes

| Action | Clavier / souris | Tactile |
|---|---|---|
| Avancer, reculer, tourner | ↑ ↓ ← → ou W A S D (ou Z Q S D, la touche physique compte) | boutons fléchés |
| Courir | Maj (consomme de l'énergie ; impossible si l'on a faim) | — |
| Sauter / frein à main | Espace | — |
| Interagir : entrer ou sortir d'un véhicule, entrer dans une boutique, ascenseur, métro, parler | E ou Entrée | bouton « action » |
| Klaxon (voiture) / sonnette (vélo) | H | — |
| Radio suivante | N | bouton radio |
| Inventaire | I ou Tab | bouton sac |
| Succès | T | — |
| Grande carte | M | — |
| Menu de triche | K | — |
| Coup de poing | F ou clic gauche (poings en main) | — |
| Viser / tirer | clic droit maintenu pour viser, clic gauche pour tirer ; molette en visée pour changer d'arme | — |
| Choisir une arme | 1 à 4 | — |
| Recharger | X | — |
| Pluie oui/non | R | — |
| Son oui/non | O | — |
| Qualité graphique | G (Standard → Élevée → Ultra) | — |
| Pause | Échap ou P | — |
| Caméra | souris (orbite) | glisser |

Une barre d'aide en bas de l'écran rappelle les touches.

## 5. Le monde : Shinjuku réel

### 5.1 Emprise et échelle
- **Carré de 1 000 × 1 000 m** (±500 m) centré sur Shinjuku-est.
  - Axe X : vers l'est. Axe Z : vers le sud. Nord en haut sur les cartes.
  - 1 unité = 1 mètre.
- **Quartiers couverts :**
  - gare de Shinjuku (sortie est, place de l'écran Alta) ;
  - Kabukicho, avec Ichibangai, la rue centrale, le cinéma Toho et la Tokyu Kabukicho Tower ;
  - Golden Gai ;
  - Omoide Yokocho, le long des voies ;
  - Isetan et Shinjuku 3-chome ;
  - Shinjuku 2-chome ;
  - coin nord-est de **Shinjuku Gyoen**.
- **Au-delà de la limite :**
  - une silhouette de tours réelles (« skyline ») habille l'horizon ;
  - on ne peut pas sortir du carré ;
  - les grandes avenues qui sortent de la zone sont bouclées par des **barrages de police**.

### 5.2 Rues
- **Réseau réel :** 563 tronçons issus d'OpenStreetMap, avec leur classe (de l'autoroute urbaine à la ruelle), leur largeur, leur nombre de voies et les sens uniques.
- **Noms :** les rues portent leur nom réel, en japonais et en romaji.
  - Quand le joueur s'en approche, le nom s'affiche en bas à gauche : « 📍 靖国通り · Yasukuni-dori ».
  - Des plaques bleues de nom de rue sont posées aux carrefours.
- **Équipements :**
  - trottoirs, bordures, passages piétons ;
  - marquages au sol (lignes jaunes centrales, flèches) ;
  - feux tricolores aux carrefours équipés ;
  - lampadaires, distributeurs automatiques, poubelles, cônes, vélos garés.
- **Circulation à gauche** (Japon).

### 5.3 Bâtiments
- **2 670 bâtiments** reproduisent leur **emprise réelle** et leur **hauteur réelle** (données PLATEAU / Overture).
- Les façades sont **génériques**. Ce n'est pas une reproduction photographique : Street View ne peut pas être utilisé.
- **20 types d'immeubles japonais** (étape 10), modélisés dans Blender puis cuits en textures : mur-rideau, granit, mansions à balcons (garde-corps plein, barreaudage, verre), zakkyo carrelé, hôtel d'affaires, coursive extérieure, béton Shōwa à grilles, danchi, bardage à clin, parking à persiennes, grand magasin, hôtel de loisirs…
  - Le type dépend de l'usage PLATEAU, de la hauteur et d'un tirage fixe par bâtiment. Une étiquette OSM parking, hôtel ou entrepôt l'emporte.
  - La nuit, les fenêtres s'allument pièce par pièce.
- Les toits portent des édicules d'escalier, des réservoirs d'eau sur châssis, des tours de refroidissement, des groupes de clim, des antennes et des grillages, placés selon des règles.
- Au pied des immeubles en bord de rue : vitrines, enseignes, balcons, auvents, parapets de toit, climatiseurs.
- Les bâtiments sont des **obstacles solides**. Seuls les intérieurs des boutiques, de l'appartement et de la tour sont accessibles.

### 5.4 Voies ferrées et Shinkansen (v21)
- **Viaduc fermé :**
  - toutes les voies ferrées réelles (JR, Seibu) et leurs quais sont posés sur un **viaduc en béton fermé** de 7,2 m de haut, avec un parapet ;
  - les espaces entre les voies sont comblés, la zone forme un seul bloc ;
  - le joueur, les véhicules et les PNJ **NE DOIVENT PAS** pouvoir y accéder.
- **Passages sous le viaduc :**
  - Koshu-kaido (sud), Ome-kaido et Yasukuni-dori (nord) **passent dessous**, trottoirs compris ;
  - ce sont les seuls passages entre l'ouest (Omoide Yokocho) et le reste de la carte ;
  - depuis les niveaux (étapes 8 et 10), Koshu-kaido **passe au-dessus des voies**, comme en réalité. Voitures et piétons circulent sur le tablier ; au sol, les voies restent fermées ;
  - des escaliers générés relient les dalles de la gare aux trottoirs, jamais du côté des voies.
- **Shinkansen :**
  - **deux rames** de 8 voitures (≈ 200 m), au profil type N700 : blanc, bande bleue, long nez aplati, phares, pantographes ;
  - elles traversent la carte sur deux voies parallèles, **une dans chaque sens**, à 85–110 km/h, sans arrêt ;
  - délai de 18 à 43 s entre deux passages ;
  - fenêtres éclairées la nuit, grondement sonore au passage près du joueur ;
  - elles sont **décoratives** : on ne peut pas monter dedans et elles n'ont pas de collision avec le joueur.

### 5.5 Lieux notables

| Lieu | Contenu |
|---|---|
| Sortie est de la gare | Point de départ et de réapparition. |
| Tokyu Kabukicho Tower (225 m) | Un **ascenseur** au pied de la tour, côté rue (« E : monter »), mène au **Sky deck**, une plateforme vitrée qui dépasse du toit côté gare. On y a une vue sur toute la ville et on y trouve un cadeau. |
| Résidence Fujimi | Appartement-terrasse en hauteur, près du Gyoen : intérieur meublé, ascenseur, terrasse, cadeau. La terrasse regarde vers le mont Fuji (coucher de soleil vers 17 h 30–18 h). |
| Parking tagué | Parking à pièces avec un mur graffité au fond et du monde (§13). |
| Bar NIJI 虹 (2-chome) | **Wei et Lucas** trinquent devant, avec des dialogues doublés et des drapeaux arc-en-ciel sur les lampadaires voisins. |
| 4 bouches du métro « Neon line » | Shinjuku, Shinjuku-sanchome, Seibu-Shinjuku, Kabukicho (§9). |
| Shinjuku Gyoen (coin) | Pelouses et arbres (sakura, pins, érables) dans le contour réel. |
| Golden Gai, Omoide Yokocho, Ichibangai, Toho, Isetan, Alta | Lieux à découvrir sur la carte ; trois d'entre eux donnent des succès. |

## 6. Le personnage et ses déplacements

- **Héros :** personnage humain articulé et animé par capture de mouvement : marche, course, saut, conduite, vélo, combat.
- **Apparence :** personnalisable au salon (§10.3). Les vêtements achetés en boutique se portent depuis l'inventaire.
- **À pied :**
  - marche ou course ; un saut court ;
  - collision avec les bâtiments, le mobilier et les murs du viaduc : le joueur glisse le long des murs.
- **Énergie (0–100) :**
  - elle baisse lentement, plus vite en courant ;
  - à 0, le personnage **a faim** et ne peut plus courir jusqu'à ce qu'il mange ;
  - une jauge verte → jaune → rouge sous l'argent la montre.
- **Santé (0–100) :**
  - les coups, les balles et les voitures la font baisser ;
  - à 0, c'est **« K.O. »** : fondu au noir, réapparition à la gare, frais d'hôpital égaux à 10 % de l'argent (500 ¥ minimum).
- **Météo :**
  - pluie déclenchable avec R : sol mouillé, gouttes, PNJ avec parapluies ;
  - le parapluie s'achète au konbini et s'équipe depuis l'inventaire.

## 7. Véhicules

### 7.1 Voitures
- **Circulation :**
  - environ 44 voitures circulent sur le vrai réseau, roulent à gauche, respectent les feux et changent de tronçon aux carrefours ;
  - environ 46 voitures sont garées le long des rues.
- **Voitures détaillées :** différents gabarits (citadine, berline, van…), conducteurs visibles, phares la nuit.
- **Voler une voiture :** E près d'une voiture.
  - Une voiture garée : on monte directement.
  - Une voiture avec conducteur : **carjacking**. Le héros éjecte le conducteur et le délit fait monter le niveau de recherche.
- **Voiture de départ :** un coupé rouge garé près du point de départ.
- **Conduite :**
  - accélération, frein, frein à main (Espace) ;
  - collisions avec les bâtiments, le viaduc et les autres voitures ;
  - **la voiture renverse les piétons**, qui tombent en ragdoll et se relèvent ;
  - klaxon (H) : les piétons s'écartent ;
  - autoradio (§12).

### 7.2 Vélos
- Des vélos sont garés en ville ; on les prend avec E.
- Des cyclistes PNJ roulent sur la chaussée.
- Sonnette avec H.

## 8. Habitants (PNJ)

- **Piétons :** environ 520 piétons réalistes (230 avec `?crowd=0`).
  - Ils marchent sur les trottoirs du vrai réseau, attendent au feu rouge piéton et traversent sur les passages.
  - Ils sont plus nombreux sur les grandes artères, dans les rues piétonnes, près des gares et des lieux touristiques.
  - Ils flânent aussi dans les ruelles piétonnes et sur les parvis des gares et des lieux connus.
  - Près du joueur, la foule est gérée par Recast/Detour : les piétons s'évitent, contournent le mobilier et le joueur, et ne se traversent plus.
  - Ils fuient en cas de danger : coups de feu, voiture qui fonce.
  - Ils ont des **points de vie**. Frappés ou percutés, ils tombent (ragdoll). Mis K.O., ils restent au sol un moment puis réapparaissent ailleurs.
- **Conversations de rue :** des groupes discutent sur les trottoirs, avec des voix enregistrées.
- **Wei et Lucas :** personnages scénarisés devant le bar NIJI.
  - Quand le joueur approche, une scène de dialogue doublée se lance.
  - Ils sont **immunisés** contre les coups, comme le bar NIJI.
- **Animaux :**
  - 19 chats errants : on peut les caresser, ou les nourrir avec une friandise ;
  - des pigeons s'envolent quand on approche.

## 9. Métro « Neon line »

- **Accès :** 4 bouches de métro (logo orange « N ») aux emplacements des vraies stations.
- **Voyage :**
  - E devant une bouche : descente au quai souterrain ;
  - une rame arrive et le joueur monte ; elle dessert les 4 stations en boucle et un écran LCD annonce le prochain arrêt ;
  - le joueur descend à la station de son choix et ressort par sa bouche.
- Succès « Prendre le métro souterrain ».

## 10. Économie et boutiques

### 10.1 Argent
- **Départ :** ¥ 5 000.
- **Gains :** pièces ramassées dans les rues et les ruelles, qui réapparaissent avec le temps.
- **Pertes :**
  - amende si arrêté (1 500 ¥ par étoile) ;
  - frais d'hôpital si K.O.

### 10.2 Boutiques
- **Accès :** 16 boutiques installées dans de vrais immeubles en bord de rue. Chacune a une enseigne propre, un intérieur avec vendeur ou vendeuse, un comptoir et un cadeau caché. On entre par la porte avec E.
- **Achat :** une interface liste les articles. Navigation au clavier ou à la souris, puis achat.
- **Catalogue :**

| Boutique | Enseigne | Articles (prix ¥) |
|---|---|---|
| konbini | MART 24 | Onigiri 160 · Thé vert 150 · Parapluie 600 · Friandise pour chat 200 |
| ramen | ラーメン一番 | Ramen tonkotsu 900 (mangé sur place) · Gyoza 400 |
| arcade | GAME ネオン | Partie de pince 100 (1 chance sur 3 de gagner une peluche renard) |
| izakaya | 居酒屋たぬき | Yakitori 500 · Edamame 300 |
| boutique | MODE 東京 | Manteau 12 000 |
| cafe | CAFÉ 雨 | Latte matcha 580 · Shortcake 480 |
| kitsune | KITSUNE 狐 | T-shirt 3 500 · Masque de renard 2 200 |
| papillon | PAPILLON 蝶 | Broche papillon 2 000 |
| knit | AMIMONO 編み物 | Pull 6 000 · Écharpe 2 500 · **Écharpe tricotée par Wei** 4 800 |
| bar | NIJI 虹 · Bar | Cocktail arc-en-ciel 1 000 |
| sushi | 寿司 まぐろ | Assortiment 1 500 |
| manga | MANGA 本屋 | Manga « Neon Ronin » t.1 500 |
| hana | HANA 花 | Bouquet 1 200 |
| taiyaki | たい焼き 金魚 | Taiyaki 250 |
| neko | NEKO 猫カフェ | Latte chat 700 · Friandise 200 |
| salon | STYLE 美容室 | Changement de look (§10.3) |

### 10.3 Inventaire et objets
- **Ouverture :** I ou Tab.
- **Utilisation selon le type d'objet :**
  - nourriture : rend de l'énergie ;
  - vêtement : on le porte ou l'enlève ;
  - masque : on le met ou l'enlève ;
  - parapluie : on l'ouvre ou le ferme ;
  - friandise : on la donne à un chat proche ;
  - bouquet : on l'offre ;
  - manga : on le lit ;
  - objet de collection : affiche sa description.
- **Salon STYLE :** coupe et couleur de cheveux, vêtements de base, teint. Le look est sauvegardé.

## 11. Combat, armes et police

### 11.1 Mains nues
- Enchaînement **jab → cross → crochet** (F ou clic gauche), avec animation de tout le corps.
- Un coup qui touche fait perdre des PV à la cible, qui recule ou tombe.

### 11.2 Armes à feu
- **Trouver une arme :** les armes et les boîtes de munitions sont **cachées en ville** (objets lumineux). Une arme trouvée donne le succès « Armé jusqu'aux dents ».
- **Viser :** clic droit maintenu, épaule au-dessus de la caméra. L'**aide à la visée** verrouille la cible la plus proche du réticule.
- **Tirer :** clic gauche. Les balles s'arrêtent sur les bâtiments.
- **Recharger :** X. Les munitions sont limitées : chargeur plus réserve.

| Arme | Chargeur | Dégâts | Cadence | Portée | Notes |
|---|---|---|---|---|---|
| Poings | — | — | — | contact | combo 3 coups |
| Pistolet | 12 | 34 | 0,24 s | 70 m | une main, précis |
| Mitraillette | 30 | 16 | 0,085 s | 55 m | automatique, deux mains |
| Fusil à pompe | 6 | 14 × 8 plombs | 0,85 s | 26 m | dispersion large |

- Tirer en public fait fuir les piétons et augmente le niveau de recherche.

### 11.3 Police
- **Niveau de recherche :** 0 à 5 étoiles ★, affiché en haut de l'écran.
  - Il monte avec les délits : coups, vol de voiture, tirs, piétons blessés.
  - Il redescend si l'on reste hors de vue assez longtemps.
- **Patrouilles :**
  - à partir d'une étoile, des voitures de police (gyrophares rouge et bleu, sirène) apparaissent ;
  - elles **prennent le plus court chemin par les vraies rues** pour rejoindre le joueur ;
  - des policiers à pied interviennent et tirent aux niveaux élevés.
- **Arrestation (« busted ») :** si la police immobilise le joueur, fondu au noir, amende, réapparition à la gare, recherche remise à zéro.
- **Barrages :**
  - des barrages fixes (voitures et agents) bloquent chaque grande avenue en limite de carte ;
  - s'en approcher déclenche un coup de sifflet et un message de refus.

## 12. Audio

- **Ambiance :** ville, pas, pluie, oiseaux, carillon des passages piétons.
- **Effets :** klaxons, sirènes, coups, tirs, achats, Shinkansen.
- **Voix enregistrées :** conversations de rue, vendeurs, Wei et Lucas.
- **Radio :** elle joue en voiture.
  - 4 stations, décrites dans `radio/radio.json` : NEON FM, LO-FI 東京, KABUKI BEATS, MA RADIO (vide, pour ajouter sa musique).
  - N change de station, avec un jingle (« ident »).
  - **Le joueur peut ajouter ses propres MP3** en les déposant dans `radio/` puis en les déclarant dans le JSON.
- Le son se coupe avec O.

## 13. Succès (22)

Ils sont sauvegardés dans le navigateur et consultables avec T. Une notification s'affiche quand un succès est débloqué.

| id | Titre | Condition |
|---|---|---|
| armed | Armé jusqu'aux dents | Ramasser une arme |
| wanted3 | Ennemi public | Atteindre 3 étoiles |
| escape | Semer la police | Rester hors de vue de la police 7 s + 3 s par étoile |
| busted | Menottes | Être arrêté |
| couple | Trouver Wei et Lucas | Les rejoindre devant le bar NIJI |
| bouquet | Acheter un bouquet | Chez HANA |
| scarfJ | Écharpe de Wei | L'acheter chez AMIMONO |
| fuji | Coucher de soleil sur le Fuji | Être sur la terrasse de l'appartement pendant la lumière dorée du soir |
| gifts | Tous les cadeaux | 23 / 23 |
| car | Voler une voiture | Monter dans une voiture |
| bike | Enfourcher un vélo | Prendre un vélo |
| goldengai | Golden Gai | Passer à moins de 35 m du lieu |
| ramen | Manger un ramen | Au comptoir |
| cat | Caresser un chat | — |
| gyoen | Flâner à Shinjuku Gyoen | Entrer à pied dans le jardin |
| tower | Tokyu Kabukicho Tower | Monter au Sky deck |
| toho | Une séance au Toho | Passer à moins de 45 m du cinéma |
| parking | Parking tagué | Le trouver |
| police | Refoulé par un barrage | S'approcher d'un barrage |
| omoide | Omoide Yokocho | Passer à moins de 30 m du lieu |
| subway | Prendre le métro | Faire un trajet |
| style | Changer de look | Au salon |

## 14. Interface (HUD)

- **En haut à gauche :**
  - argent ;
  - jauges de santé et d'énergie ;
  - compteur de succès (x / 22) ;
  - compteur de cadeaux (🎁 x / 23).
- **En haut au centre :** flèche et distance vers le cadeau le plus proche ; étoiles de recherche.
- **En haut à droite :**
  - **mini-carte** de 260 m autour du joueur, nord en haut. Elle montre les vraies rues (largeur selon la classe), les bâtiments, le parc, le viaduc, les voies, les boutiques (en rose), les cadeaux (en jaune), le trafic, la police (clignotante), le métro, la tour et le joueur (flèche) ;
  - l'**horloge** (☀ ou ☾ hh:mm) ;
  - la légende.
- **En bas à gauche :** mode de déplacement (À pied, voiture, vélo) et nom de la rue courante.
- **En bas à droite :** arme en main et munitions.
- **Toasts :** messages courts au centre, par exemple « 🚨 Recherché ★★ », un succès, une invite d'action.
- **Noms de lieux en 3D :** un grand libellé apparaît quand on entre dans un lieu nommé, par exemple « 歌舞伎町一番街 · Kabukicho Ichibangai ».
- **Grande carte (M) :**
  - toute la zone avec les noms des rues ;
  - les lieux découverts (icône et nom) ou à découvrir (« ? ») et un compteur « Lieux découverts x / N » ;
  - la boucle du métro, les barrages et le joueur ;
  - les crédits des données.
- **Menu de triche (K) :**
  - téléportation vers une liste de lieux (départ, tour, appartement, lieux réels, Gyoen, parking, barrage, bar, boutiques, stations de métro) ;
  - réglage de l'argent ;
  - options de vitesse et de nourriture.

## 15. Temps, lumière et graphismes

- **Cycle jour/nuit continu**, horloge visible. La partie commence à 16 h 30.
  - Ciel dynamique, soleil et ombres orientés selon l'heure.
  - La nuit : néons, enseignes, fenêtres et lampadaires allumés.
  - Le mont Fuji est visible à l'ouest au coucher du soleil.
- **Rendu :** ombres douces (PCSS), occlusion ambiante (N8AO), bloom, brouillard.
- **Qualité :** 3 niveaux (G) : Standard, Élevée, Ultra.
  - Si les FPS restent sous 26, la qualité **baisse automatiquement**, sauf si le joueur l'a choisie lui-même.
  - Le choix est sauvegardé.
- **Budget de référence :** environ 2,4 M triangles et 550 appels de dessin en Standard. L'objectif est **30 FPS ou plus sur un portable récent** avec une puce graphique intégrée.

## 16. Sauvegarde (localStorage)

| Clé | Contenu |
|---|---|
| `tokyoVibesAch` | Succès débloqués |
| `tokyoVibesLook` | Apparence du héros |
| `tokyoVibesMap` | Lieux découverts |
| `tv_gfx` | Niveau graphique choisi |
| `neon-tokyo-best` | Meilleur score |

L'argent, l'inventaire et la position **ne sont pas** sauvegardés : chaque partie repart à zéro.

## 17. Contraintes et règles à respecter

1. **Fidélité géographique :** les rues, les noms de rue, l'emprise et la hauteur des bâtiments viennent des données réelles. Ne pas déplacer de vraies rues. Les éléments inventés (boutiques, appartement, parking) se placent sur de vrais bâtiments ou de vraies parcelles.
2. **Crédits des données :** ils doivent rester visibles (À propos et grande carte). Les licences ODbL et CC BY 4.0 l'exigent.
3. **Pas d'images Street View** ni de contenu protégé :
   - aucun personnage, logo ou marque existant (par exemple pas de Godzilla sur le Toho) ;
   - les enseignes sont inventées.
4. **Accès interdits :** le joueur ne doit pas pouvoir sortir de la carte, entrer dans les bâtiments pleins ni monter sur le viaduc.
5. **Personnages immunisés :** Wei, Lucas et le bar NIJI ne peuvent pas être frappés.
6. **Interface :** en français. Pas de sang ni de gore.
7. **Chargement :** le jeu doit fonctionner servi en statique (HTTP), sans étape de build.

## 18. Fonctions retirées (historique)

En v20, ces fonctions ont été retirées pour coller au vrai Shinjuku :
- le métro aérien en boucle et ses gares, où l'on pouvait monter ;
- la grande roue ;
- l'horloge de Ginza ;
- la rivière avec ses bateaux ;
- les ponts gardés, remplacés par les barrages.

En v21, ont été retirées les lanternes rouges et les fils électriques qui flottaient au-dessus des ruelles.

Le code contient encore des **fonctions vides** (« stubs ») pour ces systèmes. Voir le handoff technique.

## 19. Pistes d'évolution (backlog)

*(évolution)* : idées notées, pas encore faites.
- Remplacer les façades génériques par des façades par quartier : Kabukicho très néon, 2-chome plus bas, bureaux à l'ouest.
- Ajouter la gare de Shinjuku comme volume bâti sur le viaduc (quais couverts, verrière), et des trains JR qui s'arrêtent à quai.
- Ajouter des escaliers ou des passerelles piétonnes réelles (passage est-ouest), au lieu de passer seulement par les avenues.
- Ajouter des missions courtes : livraison, course-poursuite, photo de lieux.
- Sauvegarder l'argent, l'inventaire et la position.
- Mettre une collision des balles contre le viaduc (aujourd'hui elles le traversent).
- Optimiser : LOD des bâtiments éloignés, instanciation des façades.
- Agrandir la carte vers l'ouest (gratte-ciels de Nishi-Shinjuku) en gardant le pipeline de données.
