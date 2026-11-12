"""Verify the Git camera snapshot and crouch return without saving any gameplay assets."""
import hashlib, json, pathlib, sys
import unreal
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0,str(ROOT/'Scripts/Characters'))
from metahuman_playable import components, _check_compile
snapshot=json.loads((ROOT/'Scripts/Characters/pre_flashlight_view.json').read_text())
bp=unreal.load_asset('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
_check_compile(bp)
for name,props in snapshot['components'].items():
    obj=components(bp)[name][1]
    for prop,value in props.items():
        actual=obj.get_editor_property(prop)
        if prop in ['relative_location','relative_scale3d']:
            assert (actual-unreal.Vector(*value)).length()<.0001,(name,prop)
        elif prop=='relative_rotation':
            assert max(abs(actual.pitch-value[0]),abs(actual.yaw-value[1]),abs(actual.roll-value[2]))<.0001,(name,prop)
        elif prop=='skeletal_mesh_asset':
            assert actual.get_path_name()==value,(name,prop)
        elif isinstance(value,float):
            assert abs(actual-value)<.0001,(name,prop)
        else:
            assert actual==value,(name,prop)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a=actors.spawn_actor_from_class(bp.generated_class(),unreal.Vector(0,0,110))
try:
    cam=a.get_component_by_class(unreal.CameraComponent)
    assert cam.get_attach_parent().get_name()=='FirstPersonMesh'
    assert str(cam.get_attach_socket_name())=='head'
    fp=next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='FirstPersonMesh')
    assert '/PreFlashlight/' in fp.get_editor_property('anim_class').get_path_name()
    a.call_method('CacheStandingCameraTransform')
    initial=cam.relative_location.copy()
    for cycle in range(10):
        for offset in [0,5,15,30,15,5,0]:
            a.call_method('UpdateCrouchCamera',(float(offset),))
        assert (cam.relative_location-initial).length()<.001,'Crouch camera drift'
    hair=next(c for c in a.get_components_by_class(unreal.GroomComponent) if c.get_name()=='Hair')
    assert hair.get_editor_property('groom_asset').get_name()=='Hair_S_Pixie'
    groups=hair.get_editor_property('groom_groups_desc')
    assert all(g.hair_width_override and g.hair_root_scale_override and not g.hair_length_scale_override for g in groups)
    samples=unreal.SystemLibrary.get_console_variable_int_value('r.HairStrands.Visibility.MSAA.SamplePerPixel')
    assert samples==4,('Hair coverage samples',samples)
    report={'passed':True,'source_commit':snapshot['source_commit'],'camera_parent':cam.get_attach_parent().get_name(),
        'camera_socket':str(cam.get_attach_socket_name()),'crouch_cycles_without_drift':10,
        'first_person_animation':fp.get_editor_property('anim_class').get_path_name(),
        'groom':hair.get_editor_property('groom_asset').get_path_name(),'hair_samples':samples,
        'hair_widths':[g.hair_width for g in groups],
        'gameplay_blueprint_sha256':hashlib.sha256((ROOT/'Content/FirstPerson/Blueprints/BP_FirstPersonCharacter.uasset').read_bytes()).hexdigest(),
        'groom_sha256':hashlib.sha256((ROOT/'Content/Characters/Player/MetaHumans_Thibaud/Thibaud/Grooms/Hair_S_Pixie.uasset').read_bytes()).hexdigest()}
    (ROOT/'Saved/CharacterSetup/pre_flashlight_restore_validation.json').write_text(json.dumps(report,indent=2))
finally:
    actors.destroy_actor(a)
