# Personnages MetaHuman jouables — Osiris

## Configuration actuelle : skin et tête visibles

À la demande de l’utilisateur, les Blueprints ont été restaurés depuis la sauvegarde `Saved/CharacterSetup/BackupBeforeVerticalCamera/` : caméra attachée au socket `head` du mesh de première personne et accroupissement de cette version. Les modifications ultérieures qui rattachaient la caméra à la capsule ou masquaient le corps pendant l’accroupissement ont été retirées.

Le corps MetaHuman, les vêtements, le visage et les cheveux de Thibaud sont maintenant visibles, y compris pour son propre joueur. Les couches mannequin servant à l’animation restent masquées pour ne pas superposer deux skins. Elles continuent à actualiser leurs os pour alimenter la caméra et les animations.

Fermer puis rouvrir Unreal pour charger les Blueprints restaurés. Le comportement de caméra de cette ancienne version est volontairement conservé.

La version précédant cette restauration est sauvegardée dans `Saved/CharacterSetup/BackupBeforeRestoreVisibleHead/` avec les anciens scripts.

## Ajouter un MetaHuman

1. Créer le MetaHuman à partir du scan et assembler son Blueprint complet dans Unreal.
2. Sélectionner le Blueprint assemblé `BP_Nom` dans le navigateur de contenu.
3. Exécuter `Scripts/Characters/add_selected_metahuman.py` via **Tools / Outils → Execute Python Script**.
4. Le script crée `/Game/Characters/Player/Playable/BP_Playable_Nom` et l’ajoute au catalogue du lobby.
5. Tester marche, course, saut, accroupissement et retour debout. Adapter le retargeting si les proportions du corps le nécessitent.

Le Blueprint source est conservé. La copie conserve la construction du MetaHuman, ses meshes, son DNA, ses vêtements, ses cheveux et son LOD. Elle hérite du gameplay existant via `BP_OsirisMetaHumanBase` et affiche son skin complet, tête comprise.

L’outil refuse un squelette incompatible avec `ABP_Unarmed_Meta`. Dans ce cas, retargeter cet Animation Blueprint et ses animations vers le nouveau Body puis fournir son chemin :

```python
import sys, unreal
sys.path.insert(0, unreal.Paths.project_dir() + 'Scripts/Characters')
from metahuman_playable import add_metahuman

add_metahuman(
    '/Game/MetaHumans/Alice/BP_Alice',
    'Alice',
    description='Membre de l’équipage',
    animation_blueprint='/Game/MetaHumans/Alice/Animation/ABP_Unarmed_Alice',
)
```

Les Blueprints avec un BeginPlay/Tick personnalisé doivent appeler leur parent. Le scan crée l’apparence ; l’assemblage et le retargeting restent nécessaires. Les expressions faciales et le lip-sync demandent leurs propres animations ou captures.

## Vérification et entretien

`validate.py` vérifie la compilation, le socket de caméra restauré, le retour au placement initial et la visibilité du skin et de la tête. Rapport : `Saved/CharacterSetup/restored_skin_head_validation.json`.

`restore_skin_visibility.py` réapplique seulement les réglages de visibilité du skin complet. `fix_camera.py` est maintenant un point d’entrée compatible vers ce script : il ne réinstalle plus le déplacement vertical ni le masquage local. `prepare_metahumans.py` prépare la base de gameplay commune.

## Lampe en main

L’équipement lampe est hérité du personnage de base. Les MetaHumans utilisant `ABP_Unarmed_Meta` disposent aussi de sa pose de bras et de doigts. Pour un autre squelette, retargeter également la pose `A_FlashlightGrip_MetaHuman` et conserver le mélange du bras droit dans l’Animation Blueprint. Voir `Scripts/Flashlight/README.md` pour les réglages et les tests.
