# Démarrage du projet sur Mac

Depuis Epic Games Launcher, lancer Unreal Engine 5.8 puis ouvrir
`osiris_mission_oasis` dans la sélection des projets. Le fichier `.uproject`
peut aussi être ouvert directement depuis le Finder.

Sur UE 5.8.3, garder **Load on Startup > Home Panel** en bas à gauche de
l'accueil. Ne pas sélectionner **Most Recent Project** (ancien réglage
**Always load last project on startup**).
Le démarrage sans argument suivi de la reprise automatique du dernier projet
initialise trop tôt le dossier des modules : le module est signalé manquant
alors que la compilation réussit et le trouve déjà à jour. Ouvrir le projet
depuis la sélection le relance avec son chemin explicite et charge le module.
Le réglage local d'auto-reprise a été désactivé le 13 novembre 2026 ; sa sauvegarde
est dans `Saved/LaunchFix/BeforeDisableAutoLoad/`.

`Lancer_Osiris.command` reste disponible pour reconstruire le module après des
changements C++. Il compile puis ouvre le projet uniquement si la compilation
a réussi. Fermer l'éditeur avant de reconstruire du C++.

Si macOS demande à Terminal l'accès au dossier Documents, cet accès est nécessaire
pour lire ce projet. Le lanceur ne modifie aucune autorisation macOS.

Pour compiler sans ouvrir une nouvelle fenêtre :

```sh
./Lancer_Osiris.command --build-only
```

Les journaux sont dans `Saved/Logs/BuildLauncherMac.log` et
`Saved/Logs/EditorLauncherMac.log`. Pour une autre installation du moteur,
définir `OSIRIS_UE_ROOT` avec le chemin du dossier `UE_5.8`.

## Échec du 4 novembre 2026

Le lancement depuis Epic échouait avec `Incompatible or missing module`, puis
`UnauthorizedAccessException` / `Operation not permitted` sur le dossier du projet
dans Documents. UnrealBuildTool s'arrêtait avant de compiler le C++.

Le module a été recompilé avec succès ; le démarrage direct a chargé le module et
`Lvl_FirstPerson`, dont la vérification retourne 0 erreur et 0 avertissement.
Le lanceur fournit ce démarrage direct avec recompilation préalable. Il ne change
pas les autorisations d'Epic : si son lancement reste bloqué, vérifier son accès
à Documents dans Réglages Système > Confidentialité et sécurité > Fichiers et dossiers.
