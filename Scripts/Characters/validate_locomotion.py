"""Run in a fresh full editor with -ExecutePythonScript; no project assets are saved.

Exercises both playable characters in PIE and writes Saved/CharacterSetup/locomotion.json.
The editor exits after the test. Use an isolated editor, not an existing editing session.
"""
import json
import pathlib
import time
import traceback
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B
from editor_toolset.toolsets.object import ObjectTools

OUT = pathlib.Path(unreal.Paths.project_saved_dir()) / 'CharacterSetup/locomotion.json'
OUT.parent.mkdir(parents=True, exist_ok=True)
PATHS = [
    '/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter',
    '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud',
]
ANIMS = [
    '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed',
    '/Game/FirstPerson/Anims/ABP_FP_Copy',
    '/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/ABP_Unarmed_Meta',
]
S = {'wall_start': time.monotonic(), 'rows': [], 'index': 0, 'done': False}
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
settings = unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.LevelEditorPlaySettings'))
SETTING_NAMES = ['PlayNumberOfClients', 'RunUnderOneProcess', 'bLaunchSeparateServer']
old_settings = ObjectTools.get_properties(settings, SETTING_NAMES)


def finish(error=None):
    if S['done']:
        return
    S['done'] = True
    OUT.write_text(json.dumps({'passed': error is None, 'error': error, 'characters': S['rows']}, indent=2))
    if 'handle' in S:
        unreal.unregister_slate_post_tick_callback(S['handle'])
    level.editor_request_end_play()
    ObjectTools.set_properties(settings, old_settings)
    unreal.SystemLibrary.quit_editor()


def spawn(world, cls):
    tr = unreal.Transform(location=unreal.Vector(0, 0, 110))
    spawner = unreal.get_default_object(unreal.GameplayStatics.static_class())
    actor = spawner.call_method('BeginDeferredActorSpawnFromClass', (world, cls, tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    return spawner.call_method('FinishSpawningActor', (actor, tr, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))


def tick(dt):
    try:
        assert time.monotonic() - S['wall_start'] < 240, 'PIE timeout'
        world = editor.get_game_world()
        pc = unreal.GameplayStatics.get_player_controller(world, 0) if world else None
        if pc is None:
            return
        if 'pawn' not in S:
            old = unreal.GameplayStatics.get_player_pawn(world, 0)
            pawn = spawn(world, S['classes'][S['index']])
            assert pawn is not None, 'Could not spawn playable character'
            pc.possess(pawn)
            if old:
                old.destroy_actor()
            S.update(pawn=pawn, start=unreal.GameplayStatics.get_time_seconds(world), samples=[])
            return
        pawn = S['pawn']
        t = unreal.GameplayStatics.get_time_seconds(world) - S['start']
        equipment = pawn.get_component_by_class(unreal.OsirisFlashlightComponent)
        assert equipment is not None, 'Missing native flashlight component'
        if 2 < t < 6:
            pawn.add_movement_input(unreal.Vector(1, 0, 0), 1, True)
        if 4 < t < 6:
            pawn.crouch()
        if t >= 6:
            pawn.un_crouch()
        equipment.set_equipped(not (7 < t < 8.5))
        if t < 1.5:
            return
        lamp = equipment.get_editor_property('world_flashlight')
        body = lamp.get_attach_parent() if lamp else None
        assert body is not None and str(lamp.get_attach_socket_name()) == 'hand_r', 'Lamp not attached to hand'
        anim = body.get_anim_instance()
        assert isinstance(anim, unreal.OsirisFlashlightAnimInstance), 'Locomotion AnimInstance failed to load'
        fp = next(c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'FirstPersonMesh')
        assert fp.get_anim_instance() is not None, 'First-person animation failed to load'
        foot = body.get_world_transform().inverse_transform_location(body.get_socket_location('foot_l'))
        S['samples'].append({
            'time': t, 'speed': pawn.get_velocity().length(),
            'crouched': pawn.character_movement.is_crouching(),
            'capsule': pawn.capsule_component.get_unscaled_capsule_half_height(),
            'foot': [foot.x, foot.y, foot.z],
            'alpha': anim.get_editor_property('flashlight_grip_alpha'),
            'hidden': lamp.get_editor_property('hidden_in_game'),
        })
        if t < 10:
            return
        samples = S['samples']
        walk = [s for s in samples if 2.5 < s['time'] < 3.8]
        crouch = [s for s in samples if 4.5 < s['time'] < 5.8]
        standing = [s for s in samples if s['time'] > 9]
        assert walk and crouch and standing, 'Insufficient sampled frames'
        assert max(s['speed'] for s in walk) > 20, 'No walking movement'
        assert all(s['crouched'] for s in crouch), 'Crouch did not engage'
        assert max(s['speed'] for s in crouch) > 20, 'No crouched movement'
        assert all(not s['crouched'] for s in standing), 'Crouch did not release'
        assert min(s['capsule'] for s in crouch) < min(s['capsule'] for s in standing), 'Capsule did not crouch'
        for phase in [walk, crouch]:
            assert max(max(s['foot'][i] for s in phase) - min(s['foot'][i] for s in phase) for i in range(3)) > 1, 'Feet do not animate during movement'
        assert any(s['hidden'] and s['alpha'] < .1 for s in samples if 7.5 < s['time'] < 8.5), 'Flashlight did not unequip'
        expected_alpha = 0 if body.get_name() == 'Body' and pawn.is_locally_controlled() else 1
        assert all(not s['hidden'] and abs(s['alpha']-expected_alpha)<.1 for s in standing), 'Flashlight did not re-equip'
        S['rows'].append({'path': PATHS[S['index']], 'passed': True, 'animation': anim.get_class().get_path_name(), 'samples': samples})
        S['index'] += 1
        if S['index'] == len(PATHS):
            finish()
        else:
            del S['pawn']
    except Exception:
        finish(traceback.format_exc())


try:
    assert hasattr(unreal, 'OsirisFlashlightAnimInstance'), 'Rebuild the editor module before opening Unreal'
    for path in ANIMS + PATHS:
        bp = unreal.load_asset(path)
        assert bp is not None, path
        B.compile_blueprint(bp)
        errors = [str(n.get_node_title()) for g in B.list_graphs(bp) for n in unreal.BlueprintGraphEditor.get_graph_editor(g).list_nodes_with_errors()]
        assert not errors, (path, errors)
        assert bp.generated_class() is not None, path
    S['classes'] = [unreal.EditorAssetLibrary.load_blueprint_class(path) for path in PATHS]
    assert all(S['classes']), 'Playable classes failed to load'
    ObjectTools.set_properties(settings, json.dumps({'PlayNumberOfClients': 1, 'RunUnderOneProcess': True, 'bLaunchSeparateServer': False}))
    world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    world.get_world_settings().set_editor_property('default_game_mode', unreal.GameModeBase.static_class())
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    floor = actors.spawn_actor_from_class(unreal.StaticMeshActor.static_class(), unreal.Vector(0, 0, -50))
    floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
    floor.set_actor_scale3d(unreal.Vector(100, 100, 1))
    actors.spawn_actor_from_class(unreal.PlayerStart.static_class(), unreal.Vector(0, 0, 110))
    unreal.EditorPythonScripting.set_keep_python_script_alive(True)
    S['handle'] = unreal.register_slate_post_tick_callback(tick)
    level.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
