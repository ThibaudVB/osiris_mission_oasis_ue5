# Quatre liaisons extérieures — 3 novembre 2026

Map sauvegardée : `/Game/FirstPerson/Lvl_FirstPerson`.

Quatre couloirs en L relient les quartiers voisins. Chaque virage à 90° abrite une salle de transition avec deux sas. Les voûtes, panneaux et consoles reprennent le couloir modèle isolé à l'écart de la station dans cette même scène. Le modèle d'origine est conservé.

| Liaison | Connexions | Construction | Ambiance |
| --- | --- | --- | --- |
| Nord-est | Électrique → ventilation | Galerie large, trois conduites, salle technique à voûte | Froid cyan, brume légère |
| Nord-ouest | Moteur → pièces détachées | Galerie haute, portiques rapprochés, poste de maintenance | Ambre et contre-jours froids |
| Sud-ouest | Atelier → stockage | Passage de service plus étroit, plafond bas, consoles décalées | Vert désaturé, brume légère |
| Sud-est | Pompes → réception | Galerie de manutention, travées espacées, équipements latéraux | Chaud et balises de secours rouges |

278 acteurs ajoutés, dont 30 lumières, 12 volumes locaux de post-traitement, un volume global léger et deux volumes de brume. Les ajouts sont organisés dans `RDC/Quatre_Liaisons`. Les assets nouveaux sont dans `/Game/FirstPerson/Corridors_20261103`.

Les 32 composants de murs d'origine remplacés aux huit raccords sont conservés sous la map, masqués et sans collision, dans `RDC/Quatre_Liaisons/Archives_Murs_Origine`. Trois équipements sont déplacés dans leur salle pour dégager les nouvelles portes. Les autres constructions existantes sont conservées.

Le projet utilise l'ancienne échelle de luminance pour l'exposition (`r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange = 0`). Les volumes locaux emploient donc des limites positives de 0,30 à 1,6, avec un biais de -0,55. Le volume global reste discret ; l'atmosphère principale est réglée localement.

## Vérifications

224 traces en lecture seule ont contrôlé les couloirs et les portes à plusieurs décalages et hauteurs, la continuité des sols et plafonds et les deux axes des salles après leur habillage. Aucun blocage ni manque de sol/plafond détecté sur ces contrôles. Les captures ont été examinées dans l'éditeur. Aucun parcours complet en jeu ni test de navigation d'IA n'est inclus dans cette validation.

Les plans, références d'acteurs, captures et rapports sont dans `Saved/Corridors`. `report.json` décrit la version finale. La copie des fichiers avant modification est dans `Saved/Corridors/Backup` ; ne pas la restaurer globalement après d'autres modifications.

## Scripts

Les scripts `prepare_*` génèrent les géométries OBJ et les requêtes MCP utilisées pour cette intervention. Les OBJ comportent des UV à échelle physique. Le client dans `Scripts/MapPolish/mcp_client.py` initialise une nouvelle session après chaque redémarrage de l'éditeur. Il n'ouvre pas Unreal.

Ces requêtes ont déjà été appliquées. Les relancer sur cette map créerait des doublons. Les rapports d'application fournissent les références des acteurs pour des modifications ciblées ou un retour arrière.

Le démarrage sur Mac est documenté dans `Docs/DEMARRAGE_MAC.md`. Le lanceur `Lancer_Osiris.command` vérifie les modules puis ouvre Unreal avec le MCP local sur le port 8000 ; `--check-only` vérifie les modules sans ouvrir d'éditeur.
