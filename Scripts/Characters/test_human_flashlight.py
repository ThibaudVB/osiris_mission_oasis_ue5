"""PIE matrix: Thibaud idle/walk/run/crouch, equipped/empty, looking up/down.

Run from a dedicated full editor. Does not save assets or quit the editor.
"""
import json, pathlib, time, traceback, math
import unreal
from editor_toolset.toolsets.object import ObjectTools

OUT = pathlib.Path(unreal.Paths.project_saved_dir()) / 'CharacterSetup' / globals().get('OUTPUT_FOLDER', 'HumanFlashlight')
OUT.mkdir(parents=True, exist_ok=True)
cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
settings = unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.LevelEditorPlaySettings'))
old = ObjectTools.get_properties(settings, ['PlayNumberOfClients', 'RunUnderOneProcess', 'bLaunchSeparateServer'])
ObjectTools.set_properties(settings, json.dumps({'PlayNumberOfClients': 1, 'RunUnderOneProcess': True, 'bLaunchSeparateServer': False}))
world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world.get_world_settings().set_editor_property('default_game_mode', unreal.GameModeBase.static_class())
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
floor = actors.spawn_actor_from_class(unreal.StaticMeshActor.static_class(), unreal.Vector(0, 0, -50))
floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(unreal.Vector(1000, 1000, 1))
actors.spawn_actor_from_class(unreal.PlayerStart.static_class(), unreal.Vector(0, 0, 110))
actors.spawn_actor_from_class(unreal.DirectionalLight.static_class(), unreal.Vector(0, 0, 600))
actors.spawn_actor_from_class(unreal.SkyLight.static_class(), unreal.Vector(0, 0, 500))
S = {'wall': time.monotonic(), 'samples': [], 'shots': set()}
cases = globals().get('TEST_CASES', [(mode, equipped, pitch) for mode in ['idle', 'walk', 'run', 'crouch'] for equipped in [True, False] for pitch in [40, -40]])

def spawn(w, c, pos):
    tr = unreal.Transform(location=pos)
    spawner = unreal.get_default_object(unreal.GameplayStatics.static_class())
    a = spawner.call_method('BeginDeferredActorSpawnFromClass', (w, c, tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    return spawner.call_method('FinishSpawningActor', (a, tr, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))

def finish(error=None):
    (OUT / 'report.json').write_text(json.dumps({'passed': error is None, 'error': error, 'cases': cases, 'samples': S['samples']}, indent=2))
    unreal.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    ObjectTools.set_properties(settings, old)

def tick(dt):
    try:
        assert time.monotonic() - S['wall'] < 240, 'Timeout'
        w = editor.get_game_world()
        pc = unreal.GameplayStatics.get_player_controller(w, 0) if w else None
        if pc is None: return
        if 'pawn' not in S:
            old_pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
            p = spawn(w, cls, unreal.Vector(0, 0, 110)); pc.possess(p)
            if old_pawn: old_pawn.destroy_actor()
            S.update(pawn=p, start=unreal.GameplayStatics.get_time_seconds(w))
            camera = spawn(w, unreal.CameraActor.static_class(), unreal.Vector(300, 220, 150))
            camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(60)
            S['camera'] = camera
            pc.set_view_target_with_blend(p if globals().get('OWNER_VIEW', False) else camera, 0)
            unreal.SystemLibrary.execute_console_command(w, 'viewmode unlit', pc)
            return
        p = S['pawn']; t = unreal.GameplayStatics.get_time_seconds(w) - S['start']
        index = int(t / 2)
        if index >= len(cases):
            assert len(set(s['case'] for s in S['samples'])) == len(cases), 'Missing cases'
            for i, (mode, equipped, pitch) in enumerate(cases):
                samples = [s for s in S['samples'] if s['case'] == i]
                assert all(s['hidden'] != equipped for s in samples), (i, 'visibility')
                assert all(s['alpha'] < .05 for s in samples), (i, 'local hands should use locomotion')
                assert all(s['face_head_distance'] < .5 for s in samples), (i, 'face detached')
                assert all(s['crouched'] == (mode == 'crouch') for s in samples), (i, 'crouch state')
                if abs(pitch) > 10:
                    assert all(s['head_pitch'] * pitch > 500 for s in samples), (i, 'head not following', samples[-1])
                assert all(s['lamp_owner_no_see'] for s in samples), (i, 'local torch must be hidden')
                if mode != 'idle':
                    assert max(s['speed'] for s in samples) > (400 if mode == 'run' else 20), (i, 'movement')
                    assert max(max(s['foot'][a] for s in samples)-min(s['foot'][a] for s in samples) for a in range(3)) > 1, (i, 'foot animation')
            finish(); return
        mode, equipped, pitch = cases[index]
        p.character_movement.max_walk_speed = 600 if mode == 'run' else 300
        if mode == 'crouch': p.crouch()
        else: p.un_crouch()
        if mode != 'idle': p.add_movement_input(unreal.Vector(1, 0, 0), 1, True)
        pc.set_control_rotation(unreal.Rotator(pitch=pitch, yaw=0, roll=0))
        e = p.get_component_by_class(unreal.OsirisFlashlightComponent)
        if e.is_equipped() != equipped: e.toggle_equipped()
        lamp = e.get_editor_property('world_flashlight'); body = lamp.get_attach_parent()
        face = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face')
        for c in p.get_components_by_class(unreal.GroomComponent):
            if c.get_editor_property('groom_asset'): assert c.get_editor_property('binding_asset'), c.get_name()
        target = p.get_actor_location() + unreal.Vector(0, 0, -15)
        pos = target + unreal.Vector(330, 240, 10)
        S['camera'].set_actor_location(pos, False, False)
        S['camera'].set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, target), True)
        if t % 2 < .8: return
        # Socket rotation includes the reference bone orientation; use change from neutral
        # in component-space via the actual head forward axis instead.
        head = body.get_socket_transform('head', unreal.RelativeTransformSpace.RTS_WORLD)
        foot = body.get_world_transform().inverse_transform_location(body.get_socket_location('foot_l'))
        forward = lamp.get_forward_vector()
        # Bone head's local +Y is forward on the assembled MetaHuman.
        head_forward = head.rotation.rotate_vector(unreal.Vector(0, 1, 0))
        hand_view = p.get_component_by_class(unreal.CameraComponent).get_world_transform().inverse_transform_location(body.get_socket_location('hand_r'))
        S['samples'].append({'case': index, 'speed': p.get_velocity().length(), 'crouched': p.character_movement.is_crouching(),
            'hidden': lamp.get_editor_property('hidden_in_game'), 'alpha': body.get_anim_instance().get_editor_property('flashlight_grip_alpha'),
            'lamp_owner_no_see': lamp.get_editor_property('owner_no_see'),
            'face_head_distance': (face.get_socket_location('head') - body.get_socket_location('head')).length(),
            'head_pitch': math.degrees(math.asin(max(-1,min(1,head_forward.z)))),
            'lamp_pitch': math.degrees(math.asin(max(-1,min(1,forward.z)))), 'foot': [foot.x, foot.y, foot.z],
            'look': str(body.get_anim_instance().get_editor_property('look_rotation')), 'control': str(pc.get_control_rotation()),
            'hand_view': [hand_view.x, hand_view.y, hand_view.z]})
        if index not in S['shots']:
            unreal.SystemLibrary.execute_console_command(w, 'HighResShot 1000x1000 filename="' + str(OUT / ('case_%02d.png' % index)) + '"', pc)
            S['shots'].add(index)
    except Exception: finish(traceback.format_exc())

unreal.EditorPythonScripting.set_keep_python_script_alive(True)
handle = unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
