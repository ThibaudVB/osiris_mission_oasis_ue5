# Analyse d’Osiris Mission Oasis — 23 septembre 2026

## Périmètre et limites

Inspection des configurations, inventaire de Content, code présent dans les plugins, logs disponibles et extraction des chaînes sérialisées de 29 assets Blueprint/Behavior Tree/Blackboard. Les chaînes extraites sont disponibles dans `Saved/BlueprintAuditStrings.json`.

Cette extraction identifie des fonctions, variables, références et commentaires ; elle ne reconstruit pas les connexions entre nœuds. Un nom `Server_` ne prouve pas que la fonction est configurée en RPC serveur. La présence de `ReceiveTick` ne prouve pas que le Tick exécute une logique. Aucun asset ni réglage du jeu n’a été modifié, aucune nouvelle session de jeu ou compilation n’a été exécutée. Les erreurs citées proviennent des logs historiques de septembre 2026 et peuvent avoir été corrigées depuis.

## Vue d’ensemble

- Projet déclaré Unreal Engine 5.7 ; le log principal indique 5.7.4. Des processus 5.8 sont ouverts sur la machine, sans preuve qu’ils concernent ce projet.
- Gameplay apparemment réalisé en Blueprints : aucun module C++ de jeu déclaré dans le `.uproject`, aucun dossier Source de jeu observé. Le C++ présent appartient aux plugins AdvancedSessions et AdvancedSteamSessions.
- 3 701 fichiers `.uasset`, 7 cartes, environ 2 320 Mio dans Content. Ce volume disque n’est ni une mesure de RAM/VRAM ni la taille du jeu empaqueté.
- Architecture correspondant à un prototype d’horreur coopératif : menu → création/recherche de session → lobby → niveau de jeu ; sélection de personnage, état prêt, inventaire, fusibles, capsule, dégâts et alien.
- Git LFS configuré pour les assets Unreal ; arbre Git propre avant cet audit.

## Cartographie des Blueprints

| Ensemble | Éléments observés | Lecture de l’architecture |
|---|---|---|
| Sessions | `WBP_MultiplayerMenu` : CreateAdvancedSession, FindSessions, JoinSession, OpenLevel, Lvl_Lobby | Gestion de session portée en partie par le widget |
| Persistance locale | `BP_HorrorGameInstance` : SelectedCharacterIndex | Conservation du choix local de personnage |
| Lobby | `BP_LobbyPlayerController` : Server_SetReadyStatus, Server_UpdateLobbySkin | Point de passage prévu pour les demandes du joueur |
| État du joueur | `BP_HorrorPlayerState` : IsReady, SelectedCharacterIndex, OnRep_IsReady, OnRep_SelectedCharacterIndex, Server_SetCharacter | État partagé organisé autour du PlayerState |
| Interface lobby | `WBP_Lobby` : PlayerArray, AllReady, HasAuthority, ExecuteConsoleCommand, `ServerTravel Lvl_FirstPerson?listen` | Le widget contient des éléments de décision du lancement de partie |
| Apparition | GameMode : RestartPlayer, DefaultPawnClass ; PlayerController : Server_RequestGameSpawn, SpawnActor, Possess, DestroyActor | Deux mécanismes d’apparition à examiner ensemble |
| Personnage | `BP_FirstPersonCharacter` : Health, IsDowned, IsDead, Revive, SecondSlotItem, HasFuse, HasMedKit, Server_Interact, Server_InsertFuse, Server_SetSpeed | Concentration du déplacement, de la survie, de l’inventaire et des interactions |
| Bruit | EmitFootstepNoise, NoiseInterval, WalkLoudness, RunLoudness, PawnMakeNoise, timer | Système de bruit de pas présent dans les données |
| Objets | `BP_Pickup` : Interact, ItemType, HasAuthority, DestroyActor | Ramassage avec intention de contrôle d’autorité |
| Objectif | `BP_Capsule` : FusesInserted, FusesRequired, IsActivated, OnRep_FusesInserted | Objectif alimenté par insertion de fusibles |
| IA | BP_AlienAIController, AIPerception, BT_Alien, BB_Alien, tâches de patrouille et attaque | Séparation contrôleur / arbre / tâches déjà en place |
| Alien | AttackRange, AttackDamage, AttackCooldown, PerformAttack, ApplyDamage | Paramètres d’attaque identifiables |
| Avatar | BP_Thibaud référence BP_FirstPersonCharacter comme parent | Réutilisation du comportement commun via héritage |

## Constats prioritaires

### 1. Erreur historique confirmée : WBP_PlayerNameplate

19 occurrences dans les logs examinés de :

`Accessed None trying to read (real) property OwnerPawn in WBP_PlayerNameplate_C`

Le nœud signalé est `Cast To BP_HorrorPlayerState`, dans EventGraph. Exemples : `Saved/Logs/osiris_mission_oasis.log:1630`, `1710`, `1821`, `1908`.

L’asset contient OwnerPawn, PlayerState, Construct, Delay et IsValid. Leur présence ne permet pas de savoir si les contrôles protègent réellement la branche fautive.

Correction à vérifier dans le graphe : affecter OwnerPawn au widget après sa création effective ; protéger séparément OwnerPawn et son PlayerState avant lecture ; déclencher la mise à jour du nom et de l’état prêt lorsque les références sont disponibles. Un délai arbitraire ne garantit pas l’ordre d’arrivée réseau. Vérifier aussi la destruction et le remplacement du Pawn pendant le changement de carte.

### 2. Risque de packaging : lobby absent de MapsToCook

`Config/DefaultGame.ini:107–108` ne liste que LvlMenu et Lvl_FirstPerson. Pourtant `WBP_MultiplayerMenu` contient Lvl_Lobby et la carte existe dans `Content/Lobby/Lvl_Lobby.umap`.

Cela ne prouve pas son absence du paquet : une autre référence ou une option de cook peut l’inclure. En revanche, l’inclusion explicite est incomplète pour le parcours observé. Ajouter et vérifier les chemins complets `/Game/LvlMenu`, `/Game/Lobby/Lvl_Lobby`, `/Game/FirstPerson/Lvl_FirstPerson`, puis tester le parcours dans une version empaquetée.

### 3. Spawn : responsabilité potentiellement répartie

`BP_FirstPersonGameMode` contient RestartPlayer et DefaultPawnClass. `BP_FirstPersonPlayerController` contient Server_RequestGameSpawn, création de Pawn, DestroyActor et Possess.

Ces éléments peuvent être intentionnels. Sans les fils d’exécution, un double spawn n’est pas établi. Vérifier l’ordre exact après connexion et voyage, avec un critère simple : un Pawn attendu par joueur, une possession correcte, choix d’avatar conservé. Préférer une seule autorité de création dans le GameMode, le contrôleur portant la demande du client.

### 4. Lancement du lobby : décision à conserver côté serveur

`WBP_Lobby` contient AllReady, PlayerArray et une commande ServerTravel. Vérifier que le serveur recalcule la condition de départ et contrôle le droit de lancement ; le widget devrait principalement afficher l’état et transmettre l’intention. La présence de HasAuthority est un indice favorable, pas une validation du graphe.

Le GameMode n’existe que sur le serveur ; l’ownership détermine aussi l’exécution des RPC. Références Epic : [Multiplayer in Blueprints](https://dev.epicgames.com/documentation/en-us/unreal-engine/multiplayer-in-blueprints?application_version=4.27), [Actor Owner and Owning Connection](https://dev.epicgames.com/documentation/unreal-engine/actor-owner-and-owning-connection-in-unreal-engine).

### 5. Réseau configuré sur NULL

`Config/DefaultEngine.ini:276` sélectionne `DefaultPlatformService=NULL`, avec IpNetDriver. La présence du plugin AdvancedSteamSessions ne signifie donc pas que Steam est le service utilisé. Cohérent pour des essais locaux ; vérifier le service attendu avant de valider le parcours de jeu à distance.

## Maintenabilité et performance

- **Personnage central chargé** : déplacements, caméra, état de santé, objets, bruit et UI se retrouvent dans BP_FirstPersonCharacter. Extraire progressivement inventaire, santé et interactions dans des composants réduirait les dépendances et faciliterait les tests réseau.
- **Couplage des interactions** : BP_Pickup et BP_Capsule référencent directement BP_FirstPersonCharacter. Une interface d’interaction permettrait d’étendre les objets sans multiplier les casts. Ce n’est pas nécessaire pour corriger immédiatement le prototype.
- **Copies identifiées** : BP_FirstPersonCharacter 2 et WBP_HUD 2 sont de vrais assets, pas simplement des noms supposés. Vérifier leurs références avant tout nettoyage. Certains petits assets dans Sci_fi_hallway peuvent être des redirecteurs : ne pas déduire une duplication de contenu de leurs seuls chemins.
- **Poids principal** : Characters ≈ 1 156 Mio ; Metahuman ≈ 450 Mio ; Materials ≈ 375 Mio ; Maps ≈ 214 Mio. Mesurer les coûts des avatars, cheveux et animations en session multijoueur avant toute optimisation ciblée.
- **Rendu à clarifier** : DX12/SM6, RayTracing=True, PathTracing=True, distance fields et Nanite activés ; DynamicGlobalIlluminationMethod=0, AllowStaticLighting=False, AntiAliasingMethod=0. Cela appelle une vérification visuelle et un profilage, pas une conclusion automatique de mauvaise performance. Les overrides de niveau et de qualité n’ont pas été évalués.
- **Configuration** : DefaultGraphicsRHI apparaît deux fois avec la même valeur ; ProjectName conserve le nom du template ; packaging en Development. Nettoyage secondaire avant une livraison publique.
- **IA** : contrôleur de perception et tâches spécialisées constituent une séparation utile. Tester la perte de cible, les joueurs à terre, la portée réelle au moment des dégâts et l’annulation de l’attaque ; l’existence de paramètres et de Delay ne permet pas de confirmer ces comportements.

## Validation recommandée, dans l’ordre

1. Reproduire/corriger OwnerPawn avec hôte et client, puis changement de carte.
2. Valider menu → lobby → partie dans un build empaqueté, avec les trois cartes incluses.
3. Vérifier un seul Pawn par joueur et la conservation du personnage sélectionné.
4. Tester deux joueurs ramassant le même objet ou insérant le dernier fusible simultanément ; vérifier les validations serveur de distance, inventaire et état de l’objectif.
5. Tester arrivée tardive, départ d’un joueur prêt, dégâts, mise à terre et réanimation.
6. Profiler une scène représentative avec plusieurs avatars et l’alien ; décider ensuite des optimisations.

Le projet possède déjà plusieurs systèmes de gameplay articulés. La priorité issue de cet audit est la fiabilité du parcours multijoueur et de l’initialisation des références, avant l’ajout de nouvelles mécaniques. Aucune faille RPC, duplication de Pawn ou régression de performance n’est démontrée par cette inspection statique seule.
