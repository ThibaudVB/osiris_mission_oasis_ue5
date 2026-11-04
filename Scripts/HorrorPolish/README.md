# Finition horrifique réaliste — 3 novembre 2026

Map : /Game/FirstPerson/Lvl_FirstPerson. Modifications effectuées via le serveur MCP Unreal local et contrôlées dans la vue de l’application.

- 29 nouveaux luminaires centraux avec boîtiers et diffuseurs, répartis entre anneau et quatre branches. Températures de maintenance neutres/froides et quelques sources chaudes. 91 lumières existantes reprises : ombres, portée, intensité et couleur selon les zones.
- Exposition globale stabilisée, trois anciens volumes locaux désactivés par leur poids de mélange. Éclairage extérieur réduit. Doublages solides au-dessus du toit central et sous le plancher.
- Matériaux dédiés dans /Game/FirstPerson/HorrorPolish_20261103 : projections en coordonnées monde, échelle physique, relief et reflets atténués. 103 composants centraux et 457 composants architecturaux traités, puis grilles et caillebotis affinés. Matériaux originaux conservés.
- Copies dédiées des trois meshes de sol et de neuf grilles avec collision complexe et profil BlockAll.
- BP_FirstPersonPlayerController : commande de démarrage « viewmode unlit » remplacée par « viewmode lit ». Compilation et lancement PIE vérifiés ; journal confirmant Lit. Le personnage reste au sol au centre et dans la branche nord testée.

Validation : 29/29 emplacements centraux avec appui au sol (trois traces latérales par emplacement), 29/29 avec plafond fermé. Visite et captures des quatre quartiers, des quatre liaisons et du centre. Ce contrôle ponctuel ne constitue pas une partie complète avec l’IA ni un profilage des performances.

Les relevés avant modification, références des acteurs, captures et validations sont dans Saved/HorrorPolish. Sauvegarde initiale de la map, des acteurs externes et du contrôleur dans Saved/HorrorPolish/Backup. Ne pas restaurer globalement cette copie après de nouvelles modifications : utiliser les références pour un retour ciblé.

La sauvegarde finale a utilisé « Tout enregistrer » dans Unreal et save_assets via MCP. Le helper save_actor du MCP échoue sur certains packages d’acteurs externes ; ne pas le confondre avec l’enregistrement final par l’éditeur, qui a réussi. Les scripts d’application sont un journal d’intervention et ne doivent pas être relancés : ils créeraient des doublons.
