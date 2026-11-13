"""Install look tracking on Thibaud only; keep locomotion below the arm layer."""
import pathlib
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0, str(ROOT / 'Scripts/Flashlight'))
from install import pin, connect, check, META, backup

def human_options():
    options = unreal.AnimPoseEvaluationOptions()
    options.set_editor_property('should_retarget', False)
    options.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Body/SKM_Thibaud_BodyMesh'))
    return options

def restore_grip_lengths():
    e = unreal.AnimPoseExtensions
    for suffix in ['', '_Owner']:
        path = '/Game/Characters/Player/Equipment/Flashlight/Animations/A_FlashlightGrip_MetaHuman' + suffix
        backup(path)
        asset = unreal.load_asset(path)
        pose = e.get_anim_pose_at_time(asset, 0, human_options())
        controller = asset.get_editor_property('controller')
        for bone in e.get_bone_names(pose):
            tr = e.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.LOCAL)
            ref = e.get_ref_bone_pose(pose, bone, unreal.AnimPoseSpaces.LOCAL)
            assert controller.set_bone_track_keys(bone, [ref.translation], [tr.rotation], [ref.scale3d], False), bone
        unreal.EditorAssetLibrary.save_loaded_asset(asset)

def owner_pose():
    # Bring the hand into the camera frustum by bending the shoulder and elbow,
    # preserving every bone translation and length.
    from grip_pose import between, mul
    path = '/Game/Characters/Player/Equipment/Flashlight/Animations/A_FlashlightGrip_MetaHuman_Owner'
    backup(path)
    asset = unreal.load_asset(path)
    source = unreal.load_asset(path.removesuffix('_Owner'))
    e = unreal.AnimPoseExtensions
    pose = e.get_anim_pose_at_time(source, 0, human_options())
    for bone, child, direction in [
        ('upperarm_r', 'lowerarm_r', unreal.Vector(-.25, .90, -.36)),
        ('lowerarm_r', 'hand_r', unreal.Vector(0, .90, .44)),
    ]:
        tr = e.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.WORLD)
        end = e.get_bone_pose(pose, child, unreal.AnimPoseSpaces.WORLD).translation
        tr.rotation = mul(between(end-tr.translation, direction), tr.rotation)
        pose = e.set_bone_pose(pose, tr, bone, unreal.AnimPoseSpaces.WORLD)
    controller = asset.get_editor_property('controller')
    for bone in e.get_bone_names(pose):
        tr = e.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.LOCAL)
        assert controller.set_bone_track_keys(bone, [tr.translation], [tr.rotation], [tr.scale3d], False), bone
    unreal.EditorAssetLibrary.save_loaded_asset(asset)


def relaxed_world_pose():
    """Raise the hand about 5 cm and open the elbow, using rotations only."""
    from grip_pose import between, mul
    asset = unreal.load_asset('/Game/Characters/Player/Equipment/Flashlight/Animations/A_FlashlightGrip_MetaHuman')
    e = unreal.AnimPoseExtensions
    pose = e.get_anim_pose_at_time(asset, 0, human_options())
    for bone, child, direction in [
        ('upperarm_r', 'lowerarm_r', unreal.Vector(-.10, .78, -.62)),
        ('lowerarm_r', 'hand_r', unreal.Vector(.02, .58, .82)),
    ]:
        tr = e.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.WORLD)
        end = e.get_bone_pose(pose, child, unreal.AnimPoseSpaces.WORLD).translation
        tr.rotation = mul(between(end-tr.translation, direction), tr.rotation)
        pose = e.set_bone_pose(pose, tr, bone, unreal.AnimPoseSpaces.WORLD)
    controller = asset.get_editor_property('controller')
    for bone in e.get_bone_names(pose):
        tr = e.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.LOCAL)
        assert controller.set_bone_track_keys(bone, [tr.translation], [tr.rotation], [tr.scale3d], False), bone
    unreal.EditorAssetLibrary.save_loaded_asset(asset)


def owner_ik(bp):
    graph = B.get_graph(bp, 'AnimGraph')
    ed = unreal.BlueprintGraphEditor.get_graph_editor(graph)
    if any(n.get_name() == 'OsirisHumanOwnerIK' for n in ed.list_all_nodes()): return
    arm = next(n for n in ed.list_all_nodes() if n.get_name() == 'OsirisHumanLookArm')
    back = next(p.get_owning_node() for p in pin(arm, 'Pose', unreal.EdGraphPinDirection.EGPD_OUTPUT).list_connected_pins())
    types = list(B.find_node_types(graph, ''))
    typeid = next(t for t in types if t.startswith('Animation|SkeletalControls|') and ('TwoBone' in t or 'deuxos' in t.lower()))
    ik = B.create_node(graph, typeid, unreal.IntPoint(4300, 0)); ik.rename('OsirisHumanOwnerIK')
    config = ik.get_editor_property('node')
    ref = unreal.BoneReference(); ref.set_editor_property('bone_name','hand_r')
    config.set_editor_property('ik_bone',ref)
    config.set_editor_property('effector_location_space',unreal.BoneControlSpace.BCS_COMPONENT_SPACE)
    config.set_editor_property('joint_target_location_space',unreal.BoneControlSpace.BCS_COMPONENT_SPACE)
    config.set_editor_property('allow_stretching',False)
    config.set_editor_property('maintain_effector_rel_rot',False)
    ik.set_editor_property('node',config)
    for variable, input_pin in [('OwnerHandTarget','EffectorLocation'),('OwnerElbowTarget','JointTargetLocation'),('FlashlightOwnerGripAlpha','Alpha')]:
        getter = ed.add_get_member_variable_node(variable,'/Script/osiris_mission_oasis.OsirisFlashlightAnimInstance')
        connect(getter,variable,ik,input_pin)
    B.break_pins(B._pin_to_id(pin(arm,'Pose',unreal.EdGraphPinDirection.EGPD_OUTPUT)),B._pin_to_id(pin(back,'ComponentPose',unreal.EdGraphPinDirection.EGPD_INPUT)))
    connect(arm,'Pose',ik,'ComponentPose');connect(ik,'Pose',back,'ComponentPose')

def node(graph, english, french, pos):
    available = list(B.find_node_types(graph, english.rsplit('|', 1)[-1]))
    return B.create_node(graph, english if english in available else french, unreal.IntPoint(*pos))


def repair_face():
    sys.path.insert(0, str(ROOT / 'Scripts/Characters'))
    from metahuman_playable import components
    path = '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud'
    backup(path)
    human = unreal.load_asset(path)
    comps = components(human)
    face = comps['Face'][1]
    # Keep facial geometry and strand grooms on the same detailed LOD. The
    # automatic switch to sparse cards was changing the silhouette with the view.
    comps['LODSync'][1].set_editor_property('forced_lod', 0)
    face.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    folder = '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation'
    animpath = folder + '/ABP_ThibaudFaceFollow'
    if unreal.EditorAssetLibrary.does_asset_exist(animpath):
        anim = unreal.load_asset(animpath)
    else:
        factory = unreal.AnimBlueprintFactory()
        factory.set_editor_property('target_skeleton', face.get_editor_property('skeletal_mesh_asset').get_editor_property('skeleton'))
        factory.set_editor_property('parent_class', unreal.AnimInstance.static_class())
        anim = unreal.AssetToolsHelpers.get_asset_tools().create_asset('ABP_ThibaudFaceFollow', folder, unreal.AnimBlueprint, factory)
        graph = B.get_graph(anim, 'AnimGraph')
        ed = unreal.BlueprintGraphEditor.get_graph_editor(graph)
        root = next(n for n in ed.list_all_nodes() if isinstance(n, unreal.AnimGraphNode_Root))
        types = list(B.find_node_types(graph, 'Copy')) + list(B.find_node_types(graph, 'Copier'))
        typeid = next(t for t in types if t.startswith('Animation|') and ('CopyPoseFromMesh' in t or ('Copier' in t and 'pose' in t.lower())))
        copy = B.create_node(graph, typeid, unreal.IntPoint(0, 0))
        config = copy.get_editor_property('node')
        config.set_editor_property('use_attached_parent', True)
        copy.set_editor_property('node', config)
        connect(copy, 'Pose', root, 'Result')
        check(anim)
        unreal.EditorAssetLibrary.save_loaded_asset(anim)
    face.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_BLUEPRINT)
    face.set_editor_property('anim_class', anim.generated_class())
    from restore_pre_flashlight_view import apply as restore_view
    restore_view()
    for name in ['Hair', 'Eyebrows', 'Eyelashes', 'Beard']:
        groom = comps[name][1]
        asset = groom.get_editor_property('groom_asset')
        if asset:
            binding = unreal.load_asset(asset.get_path_name().split('.')[0] + '_Binding')
            assert binding is not None, name
            groom.set_editor_property('binding_asset', binding)
            groom.set_editor_property('use_attach_parent_bound', False)
            groom.set_editor_property('bounds_scale', 1.25)
    check(human)
    unreal.EditorAssetLibrary.save_loaded_asset(human)


def apply():
    repair_face()
    from fix_hair_coverage import apply as improve_hair_coverage
    improve_hair_coverage()
    restore_grip_lengths()
    relaxed_world_pose()
    owner_pose()
    from close_human_grip import apply as close_flashlight_grip
    close_flashlight_grip()
    backup(META)
    bp = unreal.load_asset(META)
    graph = B.get_graph(bp, 'AnimGraph')
    ed = unreal.BlueprintGraphEditor.get_graph_editor(graph)
    nodes = list(ed.list_all_nodes())
    # The 50 cm owner-only shoulder translation stretches the visible human body.
    offset = next((n for n in nodes if n.get_name() == 'OsirisFlashlightViewOffset'), None)
    if offset:
        B.set_pin_value(B._pin_to_id(pin(offset, 'Translation', unreal.EdGraphPinDirection.EGPD_INPUT)), '(X=0,Y=0,Z=0)')
    if any(n.get_name() == 'OsirisHumanLookHead' for n in nodes):
        arm = next(n for n in nodes if n.get_name() == 'OsirisHumanLookArm')
        back = next(p.get_owning_node() for p in pin(arm, 'Pose', unreal.EdGraphPinDirection.EGPD_OUTPUT).list_connected_pins())
        root = next(n for n in nodes if isinstance(n, unreal.AnimGraphNode_Root))
        if back.get_name() != 'OsirisHumanOwnerIK': connect(back, 'Pose', root, 'Result')
        owner_ik(bp)
        check(bp)
        unreal.EditorAssetLibrary.save_loaded_asset(bp)
        return
    root = next(n for n in nodes if isinstance(n, unreal.AnimGraphNode_Root))
    result = pin(root, 'Result', unreal.EdGraphPinDirection.EGPD_INPUT)
    previous = list(result.list_connected_pins())[0]
    local = node(graph, 'Animation|ConvertSpaces|LocalToComponent', 'Animation|Convertirlesespaces|LocalversComposant', (3300, 0))
    local.rename('OsirisHumanLookComponent')
    B.break_pins(B._pin_to_id(previous), B._pin_to_id(result))
    B.connect_pins(B._pin_to_id(previous), B._pin_to_id(pin(local, 'LocalPose', unreal.EdGraphPinDirection.EGPD_INPUT)))
    last = local
    for i, (label, bone) in enumerate([('Head', 'head'), ('Arm', 'upperarm_r')]):
        modify = node(graph, 'Animation|SkeletalControls|Transform(Modify)Bone', 'Animation|SkeletalControls|Transformer(Modifier)os', (3600 + i * 400, 0))
        modify.rename('OsirisHumanLook' + label)
        config = modify.get_editor_property('node')
        ref = unreal.BoneReference()
        ref.set_editor_property('bone_name', bone)
        config.set_editor_property('bone_to_modify', ref)
        config.set_editor_property('rotation_mode', unreal.BoneModificationMode.BMM_ADDITIVE)
        config.set_editor_property('rotation_space', unreal.BoneControlSpace.BCS_COMPONENT_SPACE)
        modify.set_editor_property('node', config)
        rotation = ed.add_get_member_variable_node('LookRotation', '/Script/osiris_mission_oasis.OsirisFlashlightAnimInstance')
        connect(rotation, 'LookRotation', modify, 'Rotation')
        if label == 'Arm':
            alpha = ed.add_get_member_variable_node('FlashlightGripAlpha', '/Script/osiris_mission_oasis.OsirisFlashlightAnimInstance')
            connect(alpha, 'FlashlightGripAlpha', modify, 'Alpha')
        connect(last, 'ComponentPose' if last == local else 'Pose', modify, 'ComponentPose')
        last = modify
    back = node(graph, 'Animation|ConvertSpaces|ComponentToLocal', 'Animation|Convertirlesespaces|ComposantversLocal', (4500, 0))
    connect(last, 'Pose', back, 'ComponentPose')
    connect(back, 'Pose', root, 'Result')
    owner_ik(bp)
    check(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)


if __name__ == '__main__':
    import toolset_registry
    with toolset_registry.tool_raising_exceptions():
        apply()
