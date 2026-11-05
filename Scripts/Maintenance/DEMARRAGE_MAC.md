# Démarrage du projet sur Mac

Double-cliquer sur `Lancer_Osiris.command` à la racine du projet. Le lanceur
compile le module avec Unreal Engine 5.8 puis ouvre le projet uniquement si
la compilation a réussi. Fermer l'éditeur avant de reconstruire du C++.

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
