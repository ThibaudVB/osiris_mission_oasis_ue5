"""Apply the suitcase grip and G drop presets after rebuilding the native module."""
import pathlib
import shutil
import sys
import unreal

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
OUT = ROOT / 'Saved/InventoryDrop'
sys.path[:0] = [str(ROOT / 'Scripts/Medkit'), str(ROOT / 'Scripts/Characters')]
from medkit_setup import carry_pose
from metahuman_playable import components
from editor_toolset.toolsets.blueprint import BlueprintTools as B


def apply():
    paths = [
        '/Game/Items/Medkit/A_MedkitCarry_Thibaud',
        '/Game/Items/Medkit/A_MedkitCarry_Thibaud_Crouch',
        '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/ABP_Unarmed_Meta',
        '/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter',
    ]
    for path in paths:
        source = ROOT / 'Content' / (path.removeprefix('/Game/') + '.uasset')
        target = OUT / 'BackupBeforeGripAndDrop' / source.relative_to(ROOT)
        if source.exists() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    carry_pose()
    bp = unreal.load_asset(paths[-1])
    comp = components(bp)['MedkitEquipment'][1]
    comp.set_is_replicated(True)
    comp.set_editor_property('medkit_pickup_class', unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit'))
    comp.set_editor_property('fuse_pickup_class', unreal.EditorAssetLibrary.load_blueprint_class('/Game/BP_Pickup'))
    B.compile_blueprint(bp)
    errors = [str(n.get_node_title()) for g in B.list_graphs(bp) for n in unreal.BlueprintGraphEditor.get_graph_editor(g).list_nodes_with_errors()]
    assert not errors, errors
    assert unreal.EditorAssetLibrary.save_loaded_asset(bp)
    (OUT / 'installed.txt').write_text('Closed grip, neutral wrist, handle alignment, and replicated G drop installed.')


if __name__ == '__main__':
    apply()
