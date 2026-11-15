# Personnages MetaHuman jouables — Osiris

## Thibaud : lampe et suivi du regard

**F** équipe ou range la lampe. La marche, la course et le déplacement accroupi
conservent leur locomotion dans les deux états. La tête suit le regard ; pour les
autres joueurs, le bras et la lampe le suivent quand elle est équipée. La pose
extérieure relève la main d'environ 5 cm et ouvre le coude pour éloigner la prise du torse.
Le visage recopie la pose du
corps et les cheveux utilisent leurs bindings. Les poses de prise utilisent les
proportions du mesh de Thibaud, sans retargeting supplémentaire lors de leur écriture.

La première personne de Thibaud reprend les réglages du commit **0d7f5407**, avant
l'ajout de la lampe : caméra sur `head` de `FirstPersonMesh`, mêmes transformations,
FOV et animations. Les copies des Animation Blueprints d'origine sont isolées dans
`Animation/PreFlashlight` pour ne pas changer le mannequin. Le snapshot exact des
réglages est conservé dans `pre_flashlight_view.json` ; `restore_pre_flashlight_view.py`
le réapplique sans remplacer les graphes de gameplay et d'accroupissement actuels.
Les anciens cadrages de mains personnalisés et le rattachement aux yeux ont été retirés.
La pose de prise est maintenant active aussi sur le corps visible du propriétaire.
La lampe suit sa vraie main animée et reste visible debout. L'ancien IK local dont
les cibles sont nulles reste désactivé ; la caméra et la pose du mannequin sont conservées.
Quand Thibaud est accroupi, son corps, ses vêtements, son visage et ses cheveux
sont masqués uniquement pour son propre joueur via `OwnerNoSee`, ainsi que sa lampe
pour éviter un objet flottant sans main visible. Le retour debout
rétablit leurs réglages de visibilité précédents. Les autres joueurs continuent à
voir son skin, et les réglages de caméra et d'accroupissement restent inchangés.

Le composant `LODSync` de Thibaud est fixé au LOD 0 pour conserver ensemble les
yeux et les mèches détaillées, sans transition vers les cheveux simplifiés selon
le cadrage. Les grooms utilisent leurs propres limites de rendu plutôt que celles
du visage. Ce choix privilégie la stabilité visuelle du skin et coûte davantage
que les LOD simplifiés. `fix_hair_coverage.py` conserve le groom `Hair_S_Pixie`, ses
mèches, sa longueur et son binding ; il renforce seulement la couverture des brins
et des racines, avec une rasterisation stable. Le rendu des cheveux utilise quatre
échantillons MSAA par pixel au lieu d'un. La coupe et les matériaux d'origine ne
sont pas remplacés. Le mannequin conserve sa configuration.

Réinstallation ciblée : `fix_human_flashlight.py` après compilation du module.
Tests locaux : `test_human_flashlight.py`. Test à deux joueurs, contrôle de l'ancienne
caméra, de la lampe et vues du visage sous cinq angles : `test_human_presentation.py`.
`validate_pre_flashlight_restore.py` compare le snapshot et vérifie dix cycles
d'accroupissement sans dérive de caméra.
Rapports dans `Saved/CharacterSetup/`.

## T-pose après un pull contenant la lampe

Les trois Animation Blueprints héritent de la classe C++ `OsirisFlashlightAnimInstance`.
Après récupération du commit lampe, il faut reconstruire le module **avant** de rouvrir
Unreal. Une ancienne DLL peut encore charger le projet, mais ne contient pas cette
classe : les personnages restent alors en T-pose et `FlashlightEquipment` ne peut
pas être créé. Les logs indiquent `Failed to load Class ...OsirisFlashlightAnimInstance`.

Sur Windows, fermer Unreal puis exécuter `./Lancer_Osiris.ps1` dans PowerShell à la
racine du projet. Le lanceur compile puis ouvre le projet uniquement en cas de succès.
`./Lancer_Osiris.ps1 -BuildOnly` compile sans ouvrir l'éditeur.
Définir `OSIRIS_UE_ROOT` si le moteur n'est pas installé dans son dossier Epic habituel.
Sur Mac, utiliser `Lancer_Osiris.command`.

`validate_locomotion.py`, exécuté avec `-ExecutePythonScript` dans un éditeur isolé,
vérifie la compilation des Animation Blueprints et teste en PIE les deux personnages :
marche, mouvement des pieds, accroupissement, retour debout et équipement de la lampe.
Il ne sauvegarde aucun asset et ferme son éditeur en fin de test.
Rapport : `Saved/CharacterSetup/locomotion.json`.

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
