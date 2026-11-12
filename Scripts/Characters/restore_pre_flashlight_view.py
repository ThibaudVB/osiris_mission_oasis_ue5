"""Restore Thibaud's pre-flashlight camera defaults without replacing gameplay graphs."""
import json, pathlib, sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0, str(ROOT/'Scripts/Characters'))
from metahuman_playable import components, _check_compile
HUMAN = '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud'
LEGACY = '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/PreFlashlight'

def apply():
    snapshot = json.loads((ROOT/'Scripts/Characters/pre_flashlight_view.json').read_text())
    bp = unreal.load_asset(HUMAN)
    comps = components(bp)
    for name, props in snapshot['components'].items():
        obj = comps[name][1]
        for prop, value in props.items():
            if prop in ['relative_location', 'relative_scale3d']:
                value = unreal.Vector(*value)
            elif prop == 'relative_rotation':
                value = unreal.Rotator(pitch=value[0], yaw=value[1], roll=value[2])
            elif prop == 'skeletal_mesh_asset':
                value = unreal.load_asset(value)
            elif prop == 'first_person_primitive_type':
                value = getattr(unreal.FirstPersonPrimitiveType, value)
            obj.set_editor_property(prop, value)
    comps['FirstPersonMesh'][1].set_editor_property('override_materials', [])
    comps['FirstPersonMesh'][1].set_editor_property('anim_class', unreal.EditorAssetLibrary.load_blueprint_class(LEGACY+'/ABP_FP_Copy'))
    comps['CharacterMesh0'][1].set_editor_property('anim_class', unreal.EditorAssetLibrary.load_blueprint_class(LEGACY+'/ABP_Unarmed_Meta'))
    _check_compile(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return bp

if __name__ == '__main__':
    import toolset_registry
    with toolset_registry.tool_raising_exceptions(): apply()
