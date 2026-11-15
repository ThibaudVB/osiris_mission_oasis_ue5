# Lobby Horror — intégration Unreal 5.8

Installé dans `osiris_mission_oasis_ue5` le 14 novembre 2026.

## Modifications réalisées

- `Content/Lobby/WBP_Lobby.uasset` : interface UMG native de 1920 × 1080. Textes, panneaux, contours, portraits et miniature séparés. Ressources de survol importées. La dernière passe utilise la police locale des menus `F_MenuRoboto` ; les sources EB Garamond initiales sont conservées. Les anciens éléments conservés sont rangés dans `LegacyLayout_Archive`.
- Sélection des personnages Thibaud/Jarvis avec les vrais noms, rôles, descriptions et portraits existants ; affichage du code réel de la salle, avec LOCAL hors session.
- Bouton Prêt relié au traitement existant, textures et coche adaptées à son état. Le bouton suit la place du joueur local. Ordre d’affichage stabilisé par PlayerId, sans modifier les données répliquées.
- Lancement réservé à l’hôte et toujours conditionné à la préparation de toute l’équipe. Les traitements et événements existants ont été conservés.
- `Content/Lobby/Lvl_Lobby.umap` : 99 éléments statiques repris de Lvl_FirstPerson, caméra rapprochée, éclairage chaud/froid, ombres et profondeur de champ. Ancien décor archivé et désactivé ; sol de collision conservé.
- `Content/Lobby/BP_LobbyGameMode.uasset` : espacement visuel des personnages ramené à 68 cm dans ArrangeLobbyCrew, adapté aux capsules de rayon 34 cm. EventGraph et UserConstructionScript inchangés.
- Ressources : `Content/Lobby/UI/Horror` et sources réimportables dans `ArtSource/HorrorLobby`, avec la licence de la police.

Caméra : position (480, -70, 160), rotation (-3,5°, 180°, 0°), champ 55°, mise au point 485 cm, ouverture 3,5.

## Vérifications effectuées

- Compilation de WBP_Lobby et BP_LobbyGameMode sans erreurs, dans la copie puis dans le projet original.
- Test local dans le projet original : Prêt/Annuler, activation du lancement et changements Thibaud → Jarvis → Thibaud réussis.
- Test à deux joueurs : listes identiques, statuts répliqués, bouton local au bon emplacement, lancement hôte uniquement, blocage après annulation d’un joueur.
- Passage vers Lvl_FirstPerson : deux mondes de jeu et deux joueurs présents de chaque côté après le changement de niveau. Test déclenché depuis une action de jeu différée, afin d’éviter la restriction des RPC exécutés depuis Python dans l’éditeur.
- Comparaison des graphes : événements préexistants du widget, sélection de personnage, condition de lancement, EventGraph et construction du GameMode préservés.
- Fichiers BP_LobbyPlayerController, BP_HorrorPlayerState, BP_HorrorGameInstance et Lvl_FirstPerson inchangés. Aucun code C++ ni configuration réseau modifié.

## Limites et différences restantes

- Le décor et les deux personnages disponibles sont ceux du jeu, pas les personnages fictifs et le manoir de la référence.
- Le chat écrit et le vocal n’avaient pas de traitement raccordé dans le lobby existant : leurs contrôles sont présents mais désactivés. Aucun système de communication réseau n’a été inventé.
- Inviter des amis utilise l’interface du module Advanced Sessions existant. Le projet utilise le fournisseur NULL ; si l’interface d’amis est indisponible, un message l’indique. Aucun envoi d’invitation réel n’a été effectué pendant les tests.
- Le code de salle est affiché. Son icône de copie reste graphique ; aucune fonction de presse-papiers n’a été ajoutée.
- Les textures, ombres et couleurs sont une approximation du rendu de la maquette.
- Le panneau Terminal de l’éditeur est désactivé uniquement pour cette ouverture, afin d’éviter son blocage observé. Le fichier .uproject n’a pas été modifié.

## Contenu du dossier

- `apercu_lobby_1920x1080.png` : capture en jeu de la version installée, prise dans la copie de validation.
- Rapports JSON : tests, comparaison des graphes et liste des fichiers installés.
- `sauvegarde_avant_integration.zip` : les trois assets d’origine remplacés. Pour revenir en arrière, fermer Unreal puis restaurer ces fichiers à leurs emplacements relatifs. Les nouvelles ressources sont isolées dans les dossiers indiqués ci-dessus.

Les tests et scripts de préparation ne sont pas nécessaires au jeu. Aucun acteur de test n’a été ajouté au niveau Lobby livré.
