# Lampe tenue en main

Le modèle fourni `horror_game_flashlight_download_game-ready.glb` est intégré dans `/Game/Characters/Player/Equipment/Flashlight/Supplied/SM_HorrorFlashlight`. La longueur est réglée à 22 cm ; la poignée sert de pivot. Le GLB original, les textures extraites et l’attribution sont conservés dans `SourceAssets/Flashlight/Supplied/`.

La touche **F** équipe ou range la lampe sur Thibaud ; le mannequin conserve la touche **1**. Elle est équipée au démarrage. Aucun faisceau ni SpotLight n’est ajouté. Le matériau conserve la texture émissive de la lentille du modèle fourni.

Sur Thibaud, la tête suit l'inclinaison du regard avec ou sans lampe. Pour les autres
joueurs, le bras droit suit ce regard lorsque la lampe est équipée, et revient à la locomotion normale
quand elle est rangée. Le même mélange conserve marche, course et déplacement
accroupi. Les cheveux utilisent leurs bindings au visage ; `ABP_ThibaudFaceFollow`
recopie les os du corps vers le visage. Aucun décalage artificiel de l'épaule n'est
appliqué au corps humain en vue locale. La lentille de la lampe est calibrée sur la direction
du regard au moment de l'équipement puis suit la main animée.

Les poses humaines utilisent les translations de référence du mesh de Thibaud,
sans appliquer une seconde fois le retargeting du squelette partagé. La caméra
humaine et ses animations de première personne proviennent du commit d'avant la
lampe, `0d7f5407` (`Animation/PreFlashlight`, `pre_flashlight_view.json`). Le visage et
les cheveux restent visibles aux autres joueurs. Le LODSync humain reste au niveau
détaillé 0 pour stabiliser les yeux et les mèches quand le cadrage change. Les grooms
ont leurs propres limites de rendu. En première personne debout, le corps humain
utilise désormais la même pose de prise et la même lampe attachée à sa vraie main
que les observateurs. L'ancien IK local à cibles nulles reste désactivé. La lampe
est masquée pour le propriétaire accroupi, comme son corps, afin d'éviter un objet
flottant. La caméra historique, l'accroupissement actuel et la commande F
sont conservés. Le mannequin garde sa présentation initiale.

`Scripts/Characters/fix_human_flashlight.py` réinstalle uniquement ces réglages humains
après compilation C++. `Scripts/Characters/test_human_flashlight.py` teste en PIE
16 combinaisons (repos, marche, course, accroupissement ; lampe équipée/rangée ;
regard haut/bas). Rapport et captures : `Saved/CharacterSetup/HumanFlashlight/`.
`test_human_presentation.py` vérifie la différence de présentation entre propriétaire
et observateur dans un PIE à deux joueurs, ainsi que les cheveux et les yeux sous
cinq angles. Rapport : `Saved/CharacterSetup/HumanPresentation/report.json`.

`FlashlightEquipment`, hérité de `BP_FirstPersonCharacter`, réplique l’état depuis le serveur. Chaque machine attache son visuel au socket `hand_r` du corps animé. Thibaud utilise son vrai corps pour le joueur et les observateurs ; le mannequin utilise son mesh de première personne pour le propriétaire et son mesh complet pour les autres joueurs. Les réglages du mannequin restent inchangés.

Les copies `A_FlashlightGrip_Manny` et `A_FlashlightGrip_MetaHuman` apportent une pose de bras droit et de doigts adaptée à une poignée cylindrique. `ABP_Unarmed` et `ABP_Unarmed_Meta` mélangent ce bras avec la locomotion existante via `FlashlightGripAlpha`. La prise tourne la paume de l’autre côté, selon le réglage demandé ; la lentille reste dirigée vers l’avant. Le poignet garde sa rotation de référence ; le coude est plié et la rotation de prise est portée par l’avant-bras entier. Les variantes `_Owner` conservent les longueurs originales des os. Un décalage de cadrage du bras est appliqué uniquement au joueur local après retargeting, pour tenir compte de sa caméra existante. Les observateurs conservent la pose extérieure. `ABP_FP_Copy` ajoute aussi la fermeture des doigts du mannequin en première personne, en conservant son mouvement de bras. Les animations sources restent intactes. Les nouveaux MetaHumans utilisant cet Animation Blueprint héritent de l’équipement ; un squelette différent demande aussi de retargeter cette pose et son Animation Blueprint.

## Prise fermée de Thibaud

`close_human_grip.py` referme les quatre doigts et oppose le pouce autour du
corps cylindrique de la lampe. La rangée des articulations suit son axe, avec
un avant-bras relevé et un poignet presque neutre. Les deux poses humaines
utilisent les proportions de Thibaud. `fix_human_flashlight.py` réapplique cette
correction après la préparation des poses.

`test_closed_grip.py` vérifie en PIE à deux joueurs l’équipement, le rangement,
la marche, l’accroupissement et le port du Medkit en même temps que la lampe.
Les gros plans et le rapport sont écrits dans `Saved/FlashlightGrip/PIE`.

## Réinstallation

1. Compiler le module C++ du projet puis redémarrer Unreal.
2. Exécuter `Scripts/Flashlight/import_supplied_model.py` avec Python pour régénérer les sources normalisées à partir du GLB fourni.
3. Exécuter `Scripts/Flashlight/install.py` dans un éditeur Unreal complet (les importations OBJ nécessitent Slate).
4. Réappliquer `Scripts/Characters/fix_human_flashlight.py` pour la pose, le visage et le suivi du regard de Thibaud.

`GripAdjustment` sur le composant permet une correction propre à chaque personnage. Le modèle utilise +X vers la lentille et +Z vers le bouton ; l’alignement automatique place cet axe dans le sens de la prise.

## Vérifications

- Alignement du poignet et de la main : `Scripts/Flashlight/validate_arm.py`, rapport `Saved/Flashlight/arm_alignment.json`.
- Compilation du module C++ : `Saved/Flashlight/build.log`.
- Test PIE à deux joueurs : `Scripts/Flashlight/test_multiplayer.py`, rapport dans `Saved/Flashlight/Multiplayer/report.json`. Vérifie RPC client, état répliqué, disparition/réapparition, mélange de pose, attache à la main, déplacement accroupi et absence de SpotLight.
- Captures avec la caméra réelle du joueur et un observateur : `Scripts/Flashlight/test_visual.py`, dans `Saved/Flashlight/Visual/`.
- Sauvegardes des Blueprints avant installation : `Saved/Flashlight/BackupBeforeFlashlight/`.

Le test multijoueur utilise uniquement la carte isolée `/Game/Developers/OsirisFlashlightTests/L_FlashlightNetworkTest`.
