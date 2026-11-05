# Alignement contre les murs — 4 novembre 2026

Cette deuxième passe répond à la demande de plaquer les gros conteneurs contre
les murs et de libérer le centre des pièces. Elle modifie 344 acteurs dans
`/Game/FirstPerson/Lvl_FirstPerson`.

- Atelier : trois armoires au mur du fond, trois au mur latéral ; raccordements
  déplacés avec les armoires, montant de porte dégagé.
- Cuves, filtres, pompes et onduleurs : ensembles replacés en périphérie, avec
  contrôle de leur encombrement et de leurs raccordements.
- 20 conteneurs et une charge abandonnée : rangées orthogonales contre les murs.
  Une paire de conteneurs identiques est empilée pour conserver la circulation.
- 40 accessoires : emplacements muraux, avec un jeu mesuré de 3 cm.
- Six caisses empilées : appui complet sur une caisse, sans interpénétration ;
  la caisse la plus haute est abaissée pour dégager une conduite existante.

Les résultats sont dans `Saved/WallAlignment` :

- `final_*.png` : huit captures finales à hauteur de joueur.
- `validation.json` : contrôles des 67 objets de rangement, zéro chevauchement
  détecté ; 84 traces dégagées dans les 14 ouvertures.
- `before.json`, `verified_scene.json` : relevés avant/après.
- `*_changes.json` : transformations successives ; `Backup/Content` : fichiers
  de la map et acteurs externes avant cette passe.

Les vérifications utilisent les bornes réelles des acteurs et les obstacles
structurels du relevé précédent. Les traces de portes ne remplacent pas un test
complet de navigation par une capsule ou une partie en jeu.

Les scripts d'application sont le journal de cette passe. Ne pas les relancer
sur une scène modifiée depuis : ils réutilisent ses relevés. Le script
`verify_wall_alignment.py` effectue uniquement des lectures et écrit son rapport.
La sauvegarde globale est une étape séparée.
