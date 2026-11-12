"""Unreal: select an assembled MetaHuman BP, then Tools > Execute Python Script."""
import sys,unreal
sys.path.insert(0,unreal.Paths.project_dir()+'Scripts/Characters')
from metahuman_playable import add_metahuman
selected=[a for a in unreal.EditorUtilityLibrary.get_selected_assets() if isinstance(a,unreal.Blueprint)]
if len(selected)!=1:raise RuntimeError('Sélectionner un seul Blueprint MetaHuman assemblé dans le navigateur de contenu.')
source=selected[0]
add_metahuman(source.get_path_name(),source.get_name().removeprefix('BP_'))
