"""Two-player PIE: pre-flashlight local camera, remote torch and stable face/hair.

Run in a dedicated full editor. Saves reports/screenshots only, no project assets.
"""
import json, math, pathlib, re, time, traceback
import unreal
from editor_toolset.toolsets.object import ObjectTools

OUT = pathlib.Path(unreal.Paths.project_saved_dir()) / 'CharacterSetup' / globals().get('OUTPUT_FOLDER','HumanPresentation')
OUT.mkdir(parents=True, exist_ok=True)
settings = unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.LevelEditorPlaySettings'))
old = ObjectTools.get_properties(settings, ['PlayNumberOfClients', 'RunUnderOneProcess', 'ServerPort', 'bLaunchSeparateServer', 'PlayNetMode'])
ObjectTools.set_properties(settings, json.dumps({'PlayNumberOfClients': 2, 'RunUnderOneProcess': True, 'ServerPort': 19871, 'bLaunchSeparateServer': False, 'PlayNetMode': 1}))
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world.get_world_settings().set_editor_property('default_game_mode', unreal.GameModeBase.static_class())
floor = actors.spawn_actor_from_class(unreal.StaticMeshActor.static_class(), unreal.Vector(0, 0, -50))
floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(unreal.Vector(1000, 1000, 1))
actors.spawn_actor_from_class(unreal.PlayerStart.static_class(), unreal.Vector(0, 0, 110))
for pos in [unreal.Vector(150, 0, 220), unreal.Vector(70, 160, 200), unreal.Vector(70, -160, 200)]:
    light = actors.spawn_actor_from_class(unreal.PointLight.static_class(), pos)
    light.get_component_by_class(unreal.PointLightComponent).set_intensity(50)
    light.get_component_by_class(unreal.PointLightComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
cases = [(mode, equipped) for mode in ['idle', 'walk', 'run', 'crouch'] for equipped in [True, False]]
cases.append(('idle',True))  # Verify restoration after both crouched states.
angles = [-65, -30, 0, 30, 65]
S = {'wall': time.monotonic(), 'samples': [], 'shots': set(), 'closed': False}
legacy = json.loads((pathlib.Path(unreal.Paths.project_dir())/'Scripts/Characters/pre_flashlight_view.json').read_text())
camera_defaults = next(v for k,v in legacy['components'].items() if k.startswith('Camera'))

def spawn(w, c, pos):
    tr = unreal.Transform(location=pos)
    api = unreal.get_default_object(unreal.GameplayStatics.static_class())
    a = api.call_method('BeginDeferredActorSpawnFromClass', (w, c, tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    return api.call_method('FinishSpawningActor', (a, tr, unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))

def finish(error=None):
    if S['closed']: return
    S['closed'] = True
    (OUT/'report.json').write_text(json.dumps({'passed': error is None, 'error': error, 'samples': S['samples']}, indent=2))
    unreal.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    ObjectTools.set_properties(settings, old)

def tick(dt):
    try:
        assert time.monotonic()-S['wall'] < 240, 'PIE timeout'
        game = editor.get_game_world()
        if game is None: return
        server, client = [unreal.find_object(None, re.sub(r'UEDPIE_\d+_', 'UEDPIE_%d_'%i, game.get_path_name())) for i in [0, 1]]
        if not server or not client: return
        pcs = unreal.GameplayStatics.get_all_actors_of_class(server, unreal.PlayerController.static_class())
        if len(pcs) < 2: return
        if 'spawned' not in S:
            for i, pc in enumerate(pcs):
                old_pawn = unreal.GameplayStatics.get_player_pawn(server, i)
                p = spawn(server, cls, unreal.Vector(-1500 if i == 0 else 0, 0, 110))
                pc.possess(p)
                if old_pawn: old_pawn.destroy_actor()
            S['camera'] = spawn(server, unreal.CameraActor.static_class(), unreal.Vector(300, 0, 170))
            S['camera'].get_component_by_class(unreal.CameraComponent).set_field_of_view(50)
            pcs[0].set_view_target_with_blend(S['camera'], 0)
            unreal.SystemLibrary.execute_console_command(server,'r.EyeAdaptationQuality 0',pcs[0])
            unreal.SystemLibrary.execute_console_command(server,'r.BloomQuality 0',pcs[0])
            S['spawned'] = True
            return
        p = unreal.GameplayStatics.get_player_pawn(client, 0)
        if p is None or p.get_class() != cls: return
        if 'start' not in S:
            S['start'] = unreal.GameplayStatics.get_time_seconds(server)
            unreal.SystemLibrary.execute_console_command(client, 'viewmode unlit', unreal.GameplayStatics.get_player_controller(client,0))
        t = unreal.GameplayStatics.get_time_seconds(server)-S['start']
        phase = int(t/3)
        local_pc = unreal.GameplayStatics.get_player_controller(client, 0)
        local_pc.set_control_rotation(unreal.Rotator(pitch=0, yaw=0, roll=0))
        equipment = p.get_component_by_class(unreal.OsirisFlashlightComponent)
        if phase < len(cases):
            mode, equipped = cases[phase]
        else:
            mode, equipped = 'idle', True
        if equipment.is_equipped() != equipped: equipment.set_equipped(equipped)
        p.character_movement.max_walk_speed = 600 if mode == 'run' else 300
        if mode == 'crouch': p.crouch()
        else: p.un_crouch()
        if mode != 'idle': p.add_movement_input(unreal.Vector(1, 0, 0), 1, True)
        remote = unreal.GameplayStatics.get_player_pawn(server, 1)
        body = next(c for c in remote.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body')
        face = next(c for c in remote.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face')
        for light, offset in zip(unreal.GameplayStatics.get_all_actors_of_class(server, unreal.PointLight.static_class()), [unreal.Vector(150,0,50),unreal.Vector(70,160,50),unreal.Vector(70,-160,50)]):
            light.set_actor_location(face.get_socket_location('head')+offset,False,False)
        if phase < len(cases):
            target = remote.get_actor_location() + unreal.Vector(0, 0, -5)
            pos = target + unreal.Vector(320, 180, 20)
        else:
            a = angles[min(phase-len(cases), len(angles)-1)]
            target = (face.get_socket_location('FACIAL_L_Eye') + face.get_socket_location('FACIAL_R_Eye'))*.5 + unreal.Vector(0, 0, 4)
            pos = target + unreal.Vector(math.cos(math.radians(a))*90, math.sin(math.radians(a))*90, 1)
        camera = S['camera']
        camera.set_actor_location(pos, False, False)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, target), True)
        if t%3 > 1.5:
            local_body = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body')
            remote_equipment = remote.get_component_by_class(unreal.OsirisFlashlightComponent)
            lamp = equipment.get_editor_property('world_flashlight')
            fp = next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'FirstPersonMesh')
            camera_component = p.get_component_by_class(unreal.CameraComponent)
            hands = [camera_component.get_world_transform().inverse_transform_location(fp.get_socket_location(b)) for b in ['hand_l','hand_r']]
            sync = remote.get_component_by_class(unreal.LODSyncComponent)
            row = {'phase':phase,'mode':mode,'equipped':equipped,'speed':p.get_velocity().length(),
                'local_alpha':local_body.get_anim_instance().get_editor_property('flashlight_grip_alpha'),
                'remote_alpha':body.get_anim_instance().get_editor_property('flashlight_grip_alpha'),
                'remote_equipped':remote_equipment.is_equipped(), 'lamp_owner_no_see':lamp.get_editor_property('owner_no_see'),
                'forced_lod':sync.get_editor_property('forced_lod'),'lod':sync.get_lod_sync_debug_text(),
                'server_world':server.get_path_name(),'client_world':client.get_path_name(),'remote_local':remote.is_locally_controlled(),'client_local':p.is_locally_controlled(),
                'remote_name':remote.get_name(),'client_name':p.get_name(),'controllers':[(c.get_name(),c.is_local_controller()) for c in pcs]}
            half_width = math.tan(math.radians(camera_component.field_of_view*.5))
            row['hands_in_view'] = any(v.x>10 and abs(v.y)<v.x*half_width and abs(v.z)<v.x*half_width/1.7778 for v in hands)
            row['fp_visible'] = fp.is_visible() and not fp.get_editor_property('hidden_in_game')
            row['legacy_fp'] = '/PreFlashlight/' in fp.get_anim_instance().get_class().get_path_name()
            row['camera_parent'] = camera_component.get_attach_parent().get_name()
            row['camera_offset_error'] = (camera_component.relative_location-unreal.Vector(*camera_defaults['relative_location'])).length()
            row['crouched'] = p.character_movement.is_crouching()
            local_skin=[c for c in p.get_components_by_class(unreal.PrimitiveComponent) if c.get_name() in ['Body','Face','Hair','SkeletalMesh']]
            row['owner_skin_hidden']={c.get_name():c.get_editor_property('owner_no_see') for c in local_skin}
            row['remote_skin_globally_visible']=all(c.is_visible() and not c.get_editor_property('hidden_in_game') for c in remote.get_components_by_class(unreal.PrimitiveComponent) if c.get_name() in ['Body','Face','Hair','SkeletalMesh'])
            row['hand_view'] = [[v.x,v.y,v.z] for v in hands]
            row['camera_rotation'] = str(camera_component.get_world_rotation())
            row['camera_fov'] = camera_component.field_of_view
            S['samples'].append(row)
            assert abs(row['local_alpha']-int(equipped)) < .05, row
            assert row['lamp_owner_no_see'] == (mode == 'crouch'), row
            assert row['fp_visible'] == legacy['components']['FirstPersonMesh']['visible'], row
            assert row['legacy_fp'] and row['camera_parent']=='FirstPersonMesh', row
            assert row['crouched']==(mode=='crouch'), row
            assert len(row['owner_skin_hidden'])==4 and all(v==(mode=='crouch') for v in row['owner_skin_hidden'].values()), row
            assert row['remote_skin_globally_visible'], row
            if mode!='crouch': assert row['camera_offset_error']<.1, row
            assert row['remote_equipped'] == equipped, row
            assert abs(row['remote_alpha']-int(equipped)) < .05, row
            assert row['forced_lod'] == 0, row
            if phase not in S['shots']:
                unreal.SystemLibrary.execute_console_command(server,'HighResShot 1100x900 filename="'+str(OUT/('remote_%02d.png'%phase))+'"',pcs[0])
                S['shots'].add(phase)
            if phase < len(cases) and t%3 > 2.1 and ('owner',phase) not in S['shots']:
                unreal.SystemLibrary.execute_console_command(client,'HighResShot 1100x900 filename="'+str(OUT/('owner_%02d.png'%phase))+'"',local_pc)
                S['shots'].add(('owner',phase))
            if mode == 'run' and row['hands_in_view'] and ('hands',phase) not in S['shots']:
                unreal.SystemLibrary.execute_console_command(client,'HighResShot 1100x900 filename="'+str(OUT/('running_hands_%02d.png'%phase))+'"',local_pc)
                S['shots'].add(('hands',phase))
        if phase >= len(cases)+len(angles):
            assert len(S['shots']) >= len(cases)+len(angles), 'Missing views'
            for i,(mode,equipped) in enumerate(cases):
                rows=[r for r in S['samples'] if r['phase']==i]
                assert rows, (i,'missing case')
                if mode != 'idle': assert max(r['speed'] for r in rows) > (400 if mode=='run' else 20), (i,'no movement')
            finish()
    except Exception: finish(traceback.format_exc())

unreal.EditorPythonScripting.set_keep_python_script_alive(True)
handle = unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
