"""Show the complete MetaHuman skin/head, keeping the current camera and crouch graph."""
import sys,unreal
sys.path.insert(0,unreal.Paths.project_dir()+'Scripts/Characters')
import toolset_registry
from metahuman_playable import configure_owner_visibility,_check_compile

def apply():
    with toolset_registry.tool_raising_exceptions():
        human=unreal.load_asset('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
        configure_owner_visibility(human)
        _check_compile(human)
        unreal.EditorAssetLibrary.save_loaded_asset(human)

if __name__=='__main__':apply()
