"""Increase strand coverage on the existing pixie groom; never replace or reshape it."""
import sys, unreal
sys.path.insert(0, unreal.Paths.project_dir()+'Scripts/Characters')
from metahuman_playable import components, _check_compile

def apply():
    bp=unreal.load_asset('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
    hair=components(bp)['Hair'][1]
    groom=hair.get_editor_property('groom_asset')
    assert groom.get_name()=='Hair_S_Pixie', 'Keep the original hairstyle'
    groups=list(hair.get_editor_property('groom_groups_desc'))
    rendering=list(groom.get_editor_property('hair_groups_rendering'))
    for i, group in enumerate(groups):
        geometry=rendering[i].get_editor_property('geometry_settings')
        group.set_editor_property('hair_width', geometry.get_editor_property('hair_width')*1.5)
        group.set_editor_property('hair_width_override', True)
        group.set_editor_property('hair_root_scale', geometry.get_editor_property('hair_root_scale')*1.3)
        group.set_editor_property('hair_root_scale_override', True)
        group.set_editor_property('use_stable_rasterization', True)
        group.set_editor_property('use_stable_rasterization_override', True)
        # Keep curve count, curve positions, length, tip taper, groom and binding.
    hair.set_editor_property('groom_groups_desc', groups)
    _check_compile(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)

if __name__=='__main__': apply()
