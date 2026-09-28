# Audit des erreurs — 25 septembre 2026

Inspection des configurations, des journaux du 23 et du 25 septembre, du code C++ des plugins et des exports Blueprint déjà présents dans Saved/AuditNameplate. Le journal récent indique UE 5.8.3. Aucun lancement de jeu, compilation, cook ou test multijoueur effectué. Aucun asset ni réglage modifié. Les exports anciens ne garantissent pas l'état actuel des assets.

## Constats

### 1. Configuration obsolète déclenchant une erreur au démarrage — confirmé, P2

`Config/DefaultEngine.ini:24` définit `r.Mobile.VirtualTextures=False`. Les deux démarrages récents déclenchent un « Handled ensure » : `Saved/Logs/osiris_mission_oasis_2.log:608` et `Saved/Logs/osiris_mission_oasis.log:759`. Le moteur demande désormais `r.VirtualTextures` dans les configurations propres aux plateformes. Ce n'est pas un crash fatal : le démarrage continue.

Correction : retirer la variable obsolète et, si nécessaire, reporter l'intention mobile dans la configuration de plateforme. Vérifier sa disparition au prochain démarrage.

### 2. Lobby absent de la liste explicite de cuisson — risque, P2

`Config/DefaultGame.ini:107` et `108` ne listent que LvlMenu et Lvl_FirstPerson. `Content/Lobby/Lvl_Lobby.umap` existe et l'asset WBP_MultiplayerMenu contient une référence textuelle à Lvl_Lobby. L'absence du lobby du paquet final n'est pas démontrée : d'autres dépendances peuvent l'inclure.

Correction proposée : déclarer les trois chemins complets `/Game/LvlMenu`, `/Game/Lobby/Lvl_Lobby`, `/Game/FirstPerson/Lvl_FirstPerson`, puis tester menu → lobby → partie dans un paquet neuf.

### 3. Référence Steam déréférencée sans validation — défaut de code, P2 conditionnel

Dans `Plugins/AdvancedSteamSessions/Source/AdvancedSteamSessions/Private/SteamRequestGroupOfficersCallbackProxy.cpp`, Activate utilise directement `GroupUniqueID.UniqueNetId->GetBytes()` si SteamAPI_Init réussit. Une entrée vide peut provoquer une assertion ou un crash. FBPUniqueNetId supporte aussi un pointeur direct via GetUniqueNetId(), ignoré ici.

Correction : résoudre et valider l'identifiant, son type Steam et sa taille avant lecture ; transmettre OnFailure en cas d'entrée invalide. Tester notamment une entrée vide. Aucun appel de ce nœud par le gameplay n'a été établi ; DefaultPlatformService est actuellement NULL.

### 4. Requête Workshop pouvant rester sans résultat Blueprint — défaut de code, P2 conditionnel

Dans `Plugins/AdvancedSteamSessions/Source/AdvancedSteamSessions/Private/SteamWSRequestUGCDetailsCallbackProxy.cpp`, OnUGCRequestUGCDetails ne diffuse aucun événement lorsque SteamAPI_Init réussit mais GetQueryUGCResult retourne false. La fonction atteint sa fin avec OnFailure commenté. Tout appelant attendant Success ou Failure reste alors sans notification.

Correction : garantir une issue Failure sur cette branche. Tester l'échec de récupération des détails. L'utilisation de ce nœud dans le jeu n'est pas établie.

### 5. Ramassage de deux objets proches — défaut dans l'export ancien, état actuel à vérifier

`Saved/AuditNameplate/BP_Pickup.graph.txt` relie EndOverlap directement à bPlayerNearby=false puis à la remise à zéro de NearbyPickup, sans comparaison avec l'objet actuellement sélectionné. Scénario : entrer dans A puis B, sortir de A tout en restant dans B ; A efface la référence à B. L'interaction peut devenir indisponible jusqu'à une nouvelle entrée dans la zone.

Correction : gérer l'ensemble des objets proches et recalculer la cible ; au minimum, empêcher un objet de supprimer la référence à un autre. Ce constat porte sur un export déjà présent, pas sur une nouvelle lecture du graphe dans l'éditeur.

### 6. Animation alien : lecture d'un Pawn absent — erreur historique confirmée

`Saved/Logs/osiris_mission_oasis-backup-2026.09.23-23.16.32.log:6814` signale Accessed None sur TryGetPawnOwner dans ABP_Alien. Le contexte est un SkeletalMeshActor dans un monde transitoire, compatible avec une prévisualisation ; aucune panne en partie n'est démontrée.

Correction : protéger le résultat de TryGetPawnOwner avant de lire ses propriétés et prévoir un état neutre sans Pawn.

## Éléments non retenus comme bugs actuels du gameplay

- L'ancien rapport mentionne OwnerPawn dans WBP_PlayerNameplate. Les exports disponibles contiennent maintenant des contrôles IsValid sur OwnerPawn et PlayerState ; les journaux récents examinés ne reproduisent pas cette erreur. Ne pas la déclarer encore active sans reproduction.
- Les déconnexions historiques « Host closed the connection » ne prouvent pas à elles seules un bug : elles peuvent accompagner l'arrêt de l'hôte.
- Les messages UnifiedErrorTest et Condition failed au démarrage ne permettent pas d'attribuer un échec au gameplay sans identifier les tests concernés.
- Les réglages graphiques seuls ne prouvent pas un problème de performance.
- La lecture de l'état Git a échoué parce que git-lfs est introuvable dans l'environnement de commande ; l'état propre ou modifié du dépôt n'a donc pas été confirmé.

## Vérifications prioritaires

1. Redémarrage sans l'ensure de configuration.
2. Paquet neuf : menu → lobby → partie, avec hôte et client.
3. Ramassage avec deux objets dont les zones se chevauchent.
4. Si les fonctions Steam sont utilisées : identifiant vide et récupération Workshop en échec.
5. Prévisualisation et jeu avec ABP_Alien, puis contrôle du journal.
