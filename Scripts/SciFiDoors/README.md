# Portes automatiques sci-fi — 5 novembre 2026

Carte : `/Game/FirstPerson/Lvl_FirstPerson`.

30 ensembles sont installés dans `RDC/Portes_Automatiques` : 10 entrées de salles, 4 sas de quartiers et 16 passages des quatre liaisons extérieures. Ils réutilisent les meshes et matériaux sci-fi déjà présents dans le projet (`SM_Doorway_01`, `SM_Door_half_01`) ; aucun téléchargement ni changement de licence n'est nécessaire. Les portes et éléments de décor isolés hors de ces passages ne sont pas modifiés.

Chaque ensemble possède deux vantaux coulissants, un détecteur de présence des deux côtés, une animation adoucie de 1,15 s et une fermeture 2 s après le départ du dernier Pawn. Le détecteur porte à 280 cm devant et derrière la porte. Joueurs et IA ayant une collision Pawn l'activent. Une présence pendant la fermeture provoque la réouverture. Le blocage physique est libéré lorsque l'ouverture atteint 65 % et rétabli à la fermeture complète ; les vantaux mobiles ne poussent pas les personnages.

La décision est prise par le serveur. Un état répliqué contient les positions initiale/finale et l'heure serveur du mouvement ; chaque client reconstruit la même animation. Un client arrivant après la fin du mouvement ne rejoue pas le son. Les portes immobiles ne font pas de Tick ; le serveur contrôle la présence toutes les 0,1 s.

Blueprint réutilisable : `/Game/FirstPerson/SciFiDoors/BP_OsirisAutomaticDoor`. Les dimensions, durée, distance de détection, délai et sons sont réglables dans les détails. La géométrie est adaptée à l'ouverture existante (vantaux couvrant 142 × 222 cm). Conserver une échelle uniforme pour que le détecteur corresponde correctement au cadre.

Les sons mono `Door_Open` et `Door_Close` sont des créations procédurales originales : moteur, souffle pneumatique et verrou. Ils utilisent la spatialisation, l'atténuation et l'occlusion Unreal. Sources WAV et générateur conservés dans `SourceAssets/SciFiDoors` et `make_audio.py`.

## Validation

- Compilation Unreal Engine 5.8.4 Editor Win64 réussie.
- `Osiris.Doors.ProximityAndSafety` : test moteur réussi, avec présence, animation intermédiaire, ouverture complète, collision, second Pawn, délai, réentrée et destruction du Pawn.
- `validate.py` recharge les données enregistrées et contrôle les 30 positions, les composants, les sons et la réplication.
- Rapports : `Saved/SciFiDoors/installation.json`, `validation.json`, `Tests/index.json`.
- Une session réseau hôte/client et un build distribué n'ont pas été testés. Le code de réplication est présent ; le test fonctionnel s'exécute dans un monde local isolé.

## Sauvegarde et scripts

Les cadres d'origine sont conservés 200 m sous la carte, masqués et sans collision, dans `RDC/Portes_Automatiques/Archives_Cadres_Origine`. La copie avant intervention est dans `Saved/SciFiDoors/BackupBeforeInstallation`. Ne pas restaurer globalement cette copie après de nouvelles modifications de la carte.

`install.py` est idempotent pour une installation complète et refuse une installation partielle. `archive_originals.py` conserve la correction d'archivage des acteurs externes. `preview.py` recharge la carte, valide l'installation et cadre le sas logistique pour une capture ; lancer uniquement après sauvegarde de la session en cours. Les scripts Unreal sont exécutables avec le plugin PythonScriptPlugin.
