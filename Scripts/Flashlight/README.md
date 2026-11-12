# Lampe tenue en main

Le modèle fourni `horror_game_flashlight_download_game-ready.glb` est intégré dans `/Game/Characters/Player/Equipment/Flashlight/Supplied/SM_HorrorFlashlight`. La longueur est réglée à 22 cm ; la poignée sert de pivot. Le GLB original, les textures extraites et l’attribution sont conservés dans `SourceAssets/Flashlight/Supplied/`.

La touche **1** équipe ou range la lampe. Elle est équipée au démarrage. Aucun faisceau ni SpotLight n’est ajouté. Le matériau conserve la texture émissive de la lentille du modèle fourni.

`FlashlightEquipment`, hérité de `BP_FirstPersonCharacter`, réplique l’état depuis le serveur. Chaque machine attache son visuel au socket `hand_r` du corps animé. Thibaud utilise son vrai corps pour le joueur et les observateurs ; le mannequin utilise son mesh de première personne pour le propriétaire et son mesh complet pour les autres joueurs. Les réglages de caméra et d’accroupissement existants sont conservés.

Les copies `A_FlashlightGrip_Manny` et `A_FlashlightGrip_MetaHuman` apportent une pose de bras droit et de doigts adaptée à une poignée cylindrique. `ABP_Unarmed` et `ABP_Unarmed_Meta` mélangent ce bras avec la locomotion existante via `FlashlightGripAlpha`. La prise tourne la paume de l’autre côté, selon le réglage demandé ; la lentille reste dirigée vers l’avant. Le poignet garde sa rotation de référence ; le coude est plié et la rotation de prise est portée par l’avant-bras entier. Les variantes `_Owner` conservent les longueurs originales des os. Un décalage de cadrage du bras est appliqué uniquement au joueur local après retargeting, pour tenir compte de sa caméra existante. Les observateurs conservent la pose extérieure. `ABP_FP_Copy` ajoute aussi la fermeture des doigts du mannequin en première personne, en conservant son mouvement de bras. Les animations sources restent intactes. Les nouveaux MetaHumans utilisant cet Animation Blueprint héritent de l’équipement ; un squelette différent demande aussi de retargeter cette pose et son Animation Blueprint.

## Réinstallation

1. Compiler le module C++ du projet puis redémarrer Unreal.
2. Exécuter `Scripts/Flashlight/import_supplied_model.py` avec Python pour régénérer les sources normalisées à partir du GLB fourni.
3. Exécuter `Scripts/Flashlight/install.py` dans un éditeur Unreal complet (les importations OBJ nécessitent Slate).

`GripAdjustment` sur le composant permet une correction propre à chaque personnage. Le modèle utilise +X vers la lentille et +Z vers le bouton ; l’alignement automatique place cet axe dans le sens de la prise.

## Vérifications

- Alignement du poignet et de la main : `Scripts/Flashlight/validate_arm.py`, rapport `Saved/Flashlight/arm_alignment.json`.
- Compilation du module C++ : `Saved/Flashlight/build.log`.
- Test PIE à deux joueurs : `Scripts/Flashlight/test_multiplayer.py`, rapport dans `Saved/Flashlight/Multiplayer/report.json`. Vérifie RPC client, état répliqué, disparition/réapparition, mélange de pose, attache à la main, déplacement accroupi et absence de SpotLight.
- Captures avec la caméra réelle du joueur et un observateur : `Scripts/Flashlight/test_visual.py`, dans `Saved/Flashlight/Visual/`.
- Sauvegardes des Blueprints avant installation : `Saved/Flashlight/BackupBeforeFlashlight/`.

Le test multijoueur utilise uniquement la carte isolée `/Game/Developers/OsirisFlashlightTests/L_FlashlightNetworkTest`.
