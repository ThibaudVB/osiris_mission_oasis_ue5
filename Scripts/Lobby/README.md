# Lobby Osiris

L’interface livrée est le Widget Blueprint `/Game/Lobby/WBP_Lobby`. Sa hiérarchie,
ses textes et ses styles de boutons sont enregistrés dans le Designer UMG.
Le jeu utilise cet asset directement. Les scripts Python de ce dossier servent
uniquement à l’édition et aux contrôles ; aucun ne construit l’interface en jeu.

Les huit PNG fournis sont conservés sans modification dans `ArtSource/LobbyUI`.
Le manifeste associe leurs noms d’origine aux textures importées et contient leurs
empreintes SHA-256. Les ressources Unreal sont dans `/Game/Lobby/UI/Artwork`.
Les instances de matériau UI recadrent les marges transparentes sans modifier les
images originales. Le panneau utilise une composition de référence de 1675 × 941
dans une ScaleBox.

| Ressource | Emplacement |
| --- | --- |
| HeaderPlate | Bandeau logo et code du salon |
| RightPanel | Cadre principal à droite |
| SquareButton | Flèches, cadre du portrait et plaque d’avertissement |
| SelectorField | Destination, difficulté et retour au menu |
| ReadyButton | Confirmation de préparation |
| LaunchWaiting | Départ bloqué, style désactivé |
| LaunchActive | Départ disponible, style normal et survol |
| CrewCard | Quatre emplacements de joueurs |

Les cinq libellés retirés de la maquette sont des widgets `Collapsed`. L’en-tête
est `/// Lobby` et l’unique destination disponible est `STATION SPACIALE`.
Le code affiche `LOCAL` lors d’une ouverture directe sans création de salon.

`author_artwork_pass.py` applique les ressources dans l’éditeur et compile les
Blueprints concernés. Il utilise le plugin d’édition UMGToolSet. Ce plugin n’est
pas une dépendance de l’interface en jeu.

La prévisualisation autonome est créée par `prepare_preview.py` dans le dossier
Developers/OsirisLobbyTests. Elle prend une capture puis ferme sa propre session.
`prepare_network_fixture.py` prépare l’acteur de test utilisé par
`test_multiplayer.py`. Les RPC de test sont différés au tick du jeu : les appels
Python directs forcent le routage local dans `AActor::GetFunctionCallspace`.
Les résultats et captures sont dans `Saved/LobbyUI`.
