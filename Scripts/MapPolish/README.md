# Finition des entrées et murs circulaires — 3 novembre 2026

Map modifiée et sauvegardée : `/Game/FirstPerson/Lvl_FirstPerson`.

- Quatre liaisons entre l'anneau et les quartiers : enveloppes solides, joues, linteaux, joints et seuils continus.
- Entrée sud réalignée sur l'ouverture circulaire, décalage corrigé de 85,68 cm.
- Dix passages de salles équipés du cadre natif `SM_Doorway_01`, de joues et de seuils. Deux libellés de salles correspondent au même passage : une seule installation est conservée à cet endroit.
- Huit murs `MurExtCirculaire_*` utilisent une copie dédiée du matériau. Projection cylindrique en coordonnées monde (96 répétitions sur l'anneau, hauteur de répétition 200 cm), relief atténué à 28 %, rugosité 0,66. Le matériau d'origine reste disponible.
- 52 nouveaux acteurs, organisés dans `RDC/Polish_Entrees_20261103`. Les meshes de raccord utilisent des UV à échelle physique et une collision complexe conforme à la géométrie ; aucun volume ne barre l'ouverture.

## Assets

Les cinq meshes de finition et le matériau sont dans `/Game/FirstPerson/MapPolish_20261103`.

## Vérifications et sauvegarde

Le rapport final est `Saved/MapPolish/validation_saved.json`. Il vérifie les 14 passages physiques : traces dans l'ouverture, fermetures latérales/hautes, continuité du sol, passage d'une capsule de rayon 42 cm et demi-hauteur 96 cm. Résultat final : 182 contrôles réussis, aucun acteur attendu manquant, huit affectations de matériau vérifiées. Le Map Check Unreal ne signale aucune erreur ni aucun avertissement. Ces contrôles de collision complètent les captures visuelles ; ils ne remplacent pas une partie de jeu complète.

Les captures avant/après, les références des acteurs, le plan final et les résultats MCP se trouvent dans `Saved/MapPolish`. Une copie des fichiers FirstPerson et de ses acteurs/objets externes avant modification est conservée dans `Saved/MapPolish/Backup`. Ne pas restaurer l'ensemble de cette copie après d'autres modifications de la map : une restauration doit cibler les acteurs concernés.

## Scripts

`build_assets.py` prépare les assets et le plan ; `make_apply_request.py` prépare l'application MCP ; `validate_saved.py` est une vérification en lecture seule de la map enregistrée. Les autres scripts conservent les étapes d'inspection et de correction. Les scripts d'application constituent le journal d'une intervention déjà effectuée : ne pas les relancer sur la map modifiée, sous peine de créer des doublons. Le client MCP contient l'identifiant de la session utilisée pour cette intervention ; une nouvelle session nécessite une nouvelle initialisation MCP.
