# Rangement du décor — 4 novembre 2026

Map : `/Game/FirstPerson/Lvl_FirstPerson`.

212 acteurs corrigés dans les huit salles techniques : réacteur, injection,
oxygène, recyclage d'air, traitement et distribution d'eau, atelier électrique,
batteries. Les équipements renversés sont redressés ; les collecteurs sont
horizontaux en hauteur et les branchements verticaux sont conservés. Quarante
accessoires sont regroupés dans des emplacements périphériques et reposent
sur le sol. La machine démontée de l'atelier est réduite et déplacée dans une
alcôve ; les pompes, réserves et onduleurs en collision sont décalés.

Les contrôles vérifient les bornes réelles des objets dans l'éditeur : contact
avec le sol et absence de chevauchement des 40 accessoires entre eux, avec les
équipements et avec les obstacles du relevé structurel. Il ne s'agit pas d'une
validation complète de navigation ou d'une partie de jeu.

## Résultats et restauration

Tout le suivi est dans `Saved/DecorCleanup` :

- `final_*.png` : huit vues finales ; `before_*.png` : vues avant intervention.
- `validation.json` : résultats des contrôles et références des acteurs modifiés.
- `changes.json`, `clearance_changes.json`, `group_changes.json` : transformations
  avant/après, dans l'ordre d'application. Pour revenir en arrière, reprendre
  pour chaque acteur la première transformation `before` de ces trois fichiers.
- `Backup/Content` : copie des fichiers de map et acteurs externes avant intervention.
  Ne pas restaurer cette copie globalement après de nouvelles modifications.

Les scripts sont le journal de cette intervention, à lancer depuis la racine
avec l'éditeur ouvert et son MCP sur le port 8000. **Ne pas relancer les scripts
de déplacement sur une map modifiée depuis** : ils réutilisent les relevés de
cette intervention. `capture_rooms.py` ne change que la caméra de l'éditeur.
`verify_and_save.py` vérifie puis enregistre tous les packages modifiés, suivant
l'autorisation explicite donnée pour cette intervention. Les outils MCP utilisent
des sessions fraîches à chaque lancement.

Toujours transmettre un transform complet (position, rotation, échelle) à
`set_actor_transform` : malgré sa description, les champs omis sont remis à
l'identité par cette version de l'outil.
