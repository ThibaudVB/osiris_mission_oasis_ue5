# Interface horrifique du lobby et des menus

## Résultat

Le lobby et les menus utilisent des widgets UMG natifs enregistrés dans les WBP. Aucun script Python n’est nécessaire en jeu pour construire cette apparence.

- Lobby : panneaux et portraits séparés, sélection de personnage avec nom et description, code de salle, invitation, chat et commande de chat vocal. Les traitements existants de préparation et de lancement restent utilisés ; le lancement est réservé à l’hôte et conditionné à la préparation des joueurs.
- Accueil, multijoueur, pause et options : fonds noirs, cadres gris usés, texte clair, marqueur rouge au survol et état appuyé distinct. Le HUD, l’inventaire et l’invite d’interaction ont également été harmonisés.
- Accueil : logo bleu d’origine, autre vue de la station, monstre animé et éclairage horrifique. Le lobby possède son propre cadrage rapproché et son éclairage.
- Son : boucle musicale de station, survol inquiétant et petit clic de sang original de 0,235 seconde. Le clic est affecté aux 30 boutons actifs ainsi qu’aux retours utilisateur des cases, sélections et curseurs. Les classes et réglages audio existants restent utilisés.
- Police : `F_MenuRoboto`, avec faces Regular et Bold intégrées et rendu bitmap, utilisée par les cinq WBP vérifiés lors de la dernière passe. L’accueil utilise un Retainer Box natif recalculé à chaque image pour stabiliser son affichage. Le réglage global de rastérisation du moteur est conservé.
- Personnage humain : la pose de prise et la lampe suivent la vraie main visible du propriétaire debout ; la lampe est masquée pour lui lorsqu’il est accroupi, comme son corps. La présentation du mannequin est conservée.

## Ressources

Les assets de menus se trouvent dans `Content/HUD/Horror`, ceux du lobby dans `Content/Lobby/UI/Horror`. Les sources graphiques et audio sont dans `ArtSource/HorrorLobby`, `ArtSource/MenuAudio`, `ArtSource/MenuRevision` et `ArtSource/WornMenu`. Les anciennes sources de police restent disponibles pour réimportation.

Le détail de l’intégration du lobby et de ses tests multijoueurs figure dans `ArtSource/HorrorLobby/LIRE_MOI.md`. La correction de lampe est documentée dans `Scripts/Characters/README.md` et `Scripts/Flashlight/README.md`.

## Vérifications de la dernière passe

- Compilation des cinq WBP modifiés sans erreur et contrôle des références sonores des 30 boutons.
- Parcours PIE : accueil, options, quatre catégories de réglages, retour, multijoueur et nouvel accueil. Continuité de la musique et présence du monstre contrôlées.
- Captures de l’état normal et de la brosse de survol, puis restauration de la brosse normale ; ce contrôle ne constitue pas un test physique de déplacement de souris.
- Son joué et mesuré dans le mix Unreal sans saturation.
- Réglages temporaires de test restaurés ; projet rouvert normalement sur l’accueil et les options. Police et faces rechargées depuis les assets sauvegardés.

Aucun build packagé n’a été produit pour cette dernière passe.
