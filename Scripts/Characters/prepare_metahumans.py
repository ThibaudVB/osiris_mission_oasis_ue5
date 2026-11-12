"""Install the shared playable MetaHuman base and migrate Thibaud to it."""
import sys,unreal
sys.path.insert(0,unreal.Paths.project_dir()+'Scripts/Characters')
import toolset_registry
from metahuman_playable import ensure_base,_check_compile
from editor_toolset.toolsets.blueprint import BlueprintTools as B
with toolset_registry.tool_raising_exceptions():
    base=ensure_base()
    thibaud=unreal.load_asset('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
    if B.get_parent(thibaud)!=base.generated_class():B.set_parent(thibaud,base.generated_class())
    _check_compile(thibaud)
    unreal.EditorAssetLibrary.save_loaded_asset(thibaud)
