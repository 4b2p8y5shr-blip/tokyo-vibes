# Publier Tokyo Vibes sur GitHub (et y jouer en ligne)

Le dépôt GitHub contient ce dossier `app/tokyo-vibes-v1/`. GitHub Pages sert le jeu (`game/`) à l'adresse
`https://<compte>.github.io/<dépôt>/`. Aucun serveur à installer : n'importe qui ouvre le lien et joue.

**Publication actuelle (2026-12-17) :**
- dépôt : https://github.com/4b2p8y5shr-blip/tokyo-vibes
- jeu : https://4b2p8y5shr-blip.github.io/tokyo-vibes/
- Vérifiée en ligne : 131 fichiers chargés, aucune requête en échec, aucune erreur dans la console. La partie démarre.

## Ce qui est déjà prêt
- `.github/workflows/pages.yml` : à chaque push sur `main`, GitHub publie `game/` sur Pages.
- `.gitignore` : exclut `build/` (fichiers générés) et le splat de test inactif (`game/splats/*.splat`). Le dépôt fait environ 70 Mo et aucun fichier ne dépasse 10,4 Mo (limite GitHub : 100 Mo par fichier).
- `tools/check_pages.py` simule Pages avant publication :
  - jeu servi dans un sous-dossier ;
  - noms de fichiers sensibles à la casse ;
  - fichiers exclus absents.

  Il échoue en cas d'erreur JS ou de fichier introuvable. Dernier résultat (2026-12-17) : 182 fichiers, 67,6 Mo, aucune erreur.
- Tous les chemins du jeu sont relatifs. three.js et les polices viennent de CDN publics.

## Première publication
1. Sur github.com, créer un dépôt **public**, par exemple `tokyo-vibes`, sans README : le dossier en a déjà un. Pages est gratuit pour les dépôts publics.
2. Envoyer le contenu de `app/tokyo-vibes-v1/` sur la branche `main`, au choix :
   - **GitHub Desktop**, le plus simple sans ligne de commande :
     1. File › Add local repository › ce dossier ;
     2. accepter « create a repository » ;
     3. Commit to main ;
     4. Publish repository, en décochant « Keep this code private ».
   - **Git en ligne de commande**, depuis ce dossier :
     ```
     git init -b main
     git add .
     git commit -m "Tokyo Vibes, version web"
     git remote add origin https://github.com/<compte>/tokyo-vibes.git
     git push -u origin main
     ```
   - L'envoi par glisser-déposer sur le site de GitHub est déconseillé. Il est limité à 100 fichiers par envoi, alors que le jeu en compte environ 200. Il ignore aussi le `.gitignore` et le dossier caché `.github/`.
3. Dans le dépôt, ouvrir Settings › Pages › Build and deployment et choisir **Source = GitHub Actions**.
4. Ouvrir l'onglet **Actions**. Le workflow « Publier le jeu sur GitHub Pages » tourne pendant 1 à 2 minutes. S'il a échoué parce que Pages n'était pas encore activé, le relancer avec Re-run.
5. Le lien du jeu s'affiche dans le résumé du workflow et dans Settings › Pages. Remplacer `https://<compte>.github.io/<dépôt>/` dans `README.md` par ce lien.

## Mettre à jour
Modifier `game/`, puis lancer les contrôles de `CLAUDE.md` et `python3 tools/check_pages.py`. Ensuite commit et push sur `main` : la nouvelle version est en ligne 1 à 2 minutes plus tard. Le navigateur peut garder l'ancienne en cache ; dans ce cas, faire Ctrl+F5.

## Limites
- Premier chargement : environ 68 Mo à télécharger. Le navigateur les met ensuite en cache.
- GitHub Pages : site de 1 Go maximum et environ 100 Go de trafic par mois (limite indicative). C'est largement suffisant pour partager le jeu.
- Le jeu a besoin de WebGL 2 et d'une carte graphique correcte. Sur téléphone, il n'est pas prévu pour : il se joue au clavier et à la souris.
