"""Two-player PIE and close-ups of the real right-hand flashlight attachment."""
import unreal, pathlib, json, time, re, traceback
from editor_toolset.toolsets.object import ObjectTools

ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'Saved/FlashlightGrip/PIE';OUT.mkdir(parents=True,exist_ok=True)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old_settings=ObjectTools.get_properties(settings,['PlayNumberOfClients','RunUnderOneProcess','ServerPort','bLaunchSeparateServer','PlayNetMode'])
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'ServerPort':19876,'bLaunchSeparateServer':False,'PlayNetMode':1}))
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase.static_class())
floor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-50));floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(unreal.Vector(100,100,1))
actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,110))
classes=[unreal.EditorAssetLibrary.load_blueprint_class(p) for p in ['/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter','/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud']]
medkit_class=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit')
T={'wall':time.monotonic(),'rows':[],'shots':set(),'actions':set(),'done':False}


def spawn(w,c,pos):
    assert c is not None, 'Missing spawn class'
    api=unreal.get_default_object(unreal.GameplayStatics.static_class());tr=unreal.Transform(location=pos)
    a=api.call_method('BeginDeferredActorSpawnFromClass',(w,c,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    assert a is not None, str(c)
    return api.call_method('FinishSpawningActor',(a,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))


def finish(error=None):
    if T['done']:return
    T['done']=True
    (OUT/'report.json').write_text(json.dumps({'passed':error is None,'error':error,'samples':T['rows'],'captures':sorted(T['shots'])},indent=2))
    unreal.unregister_slate_post_tick_callback(closed_grip_handle)
    level.editor_request_end_play();ObjectTools.set_properties(settings,old_settings)


def tick(dt):
    try:
        assert time.monotonic()-T['wall']<240,'PIE timeout'
        game=editor.get_game_world()
        if not game:return
        server,client=[unreal.find_object(None,re.sub(r'UEDPIE_\d+_','UEDPIE_%d_'%i,game.get_path_name())) for i in [0,1]]
        if not server or not client:return
        pcs=unreal.GameplayStatics.get_all_actors_of_class(server,unreal.PlayerController)
        if len(pcs)<2:return
        if 'spawned' not in T:
            for i,pc in enumerate(pcs):
                old=unreal.GameplayStatics.get_player_pawn(server,i);p=spawn(server,classes[i],unreal.Vector(-500 if i==0 else 0,0,110));pc.possess(p)
                if old:old.destroy_actor()
            T['camera']=spawn(server,unreal.CameraActor,unreal.Vector(80,60,160));pcs[0].set_view_target_with_blend(T['camera'],0)
            for w in [server,client]:unreal.SystemLibrary.execute_console_command(w,'viewmode unlit',unreal.GameplayStatics.get_player_controller(w,0))
            T['spawned']=True;return
        p=unreal.GameplayStatics.get_player_pawn(client,0)
        remote=unreal.GameplayStatics.get_player_pawn(server,1)
        if not p or p.get_class()!=classes[1]:return
        equipment=p.get_component_by_class(unreal.OsirisFlashlightComponent)
        other=remote.get_component_by_class(unreal.OsirisFlashlightComponent)
        if 'start' not in T:T['start']=unreal.GameplayStatics.get_time_seconds(server)
        t=unreal.GameplayStatics.get_time_seconds(server)-T['start'];phase=int(t/4);elapsed=t%4
        pc=unreal.GameplayStatics.get_player_controller(client,0)
        pc.set_control_rotation(unreal.Rotator(pitch=35 if phase==2 else -35 if phase==3 else 0,yaw=0,roll=0))
        if phase not in T['actions'] and elapsed>.5:
            if phase==3:p.crouch()
            elif phase==4:equipment.set_equipped(False)
            elif phase==5:p.un_crouch();equipment.set_equipped(True)
            elif phase==6:
                T['medkit']=spawn(server,medkit_class,remote.get_actor_location()+unreal.Vector(30,0,-90))
                assert remote.get_editor_property('NearbyPickup')==T['medkit']
                remote.call_method('Server_Interact')
            elif phase==7:p.get_component_by_class(unreal.OsirisMedkitCarryComponent).drop_inventory_item()
            elif phase>=8:
                assert any(r['phase']==2 and r['speed']>20 for r in T['rows']),'Walking not exercised'
                assert any(r['phase']==3 and r['crouched'] for r in T['rows']),'Crouch not exercised'
                finish();return
            T['actions'].add(phase)
        if phase in [2,3]:p.add_movement_input(unreal.Vector(1,0,0),1,True)
        lamp=other.get_editor_property('world_flashlight');body=lamp.get_attach_parent()
        hand=body.get_socket_location('hand_r');cam=T['camera']
        target=lamp.get_world_location()
        offset=unreal.Vector(45,65,18) if phase!=1 else unreal.Vector(-30,65,20)
        if phase==6:target=remote.get_actor_location()+unreal.Vector(0,0,-5);offset=unreal.Vector(250,250,15)
        pos=target+offset;cam.set_actor_location(pos,False,False);cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos,target),True)
        camera=cam.get_component_by_class(unreal.CameraComponent);camera.set_field_of_view(35 if phase!=6 else 45);camera.set_aspect_ratio(1.1)
        if elapsed<2:return
        expected=phase!=4
        assert equipment.is_equipped()==expected and other.is_equipped()==expected,(phase,expected)
        anim=body.get_anim_instance();alpha=anim.get_editor_property('flashlight_grip_alpha')
        assert alpha>.98 if expected else alpha<.02,(phase,alpha)
        assert lamp.get_editor_property('hidden_in_game')==(not expected)
        assert body.get_name()=='Body' and str(lamp.get_attach_socket_name())=='hand_r'
        assert (lamp.get_world_location()-hand).length()<15
        medkit=p.get_component_by_class(unreal.OsirisMedkitCarryComponent)
        if phase==6:assert medkit.is_carrying()
        if phase==7:assert not medkit.is_carrying()
        fingers={}
        for f in ['index','middle','ring','pinky','thumb']:
            fingers[f]=[]
            for j in [1,2,3]:
                v=lamp.get_world_transform().inverse_transform_location(body.get_socket_location(f'{f}_{j:02d}_r'))
                fingers[f].append([v.x,v.y,v.z])
        T['rows'].append({'phase':phase,'time':t,'equipped':equipment.is_equipped(),'alpha':alpha,'crouched':p.character_movement.is_crouching(),'speed':p.get_velocity().length(),'fingers_in_lamp':fingers})
        if phase in [0,1,2,3,6] and phase not in T['shots']:
            unreal.SystemLibrary.execute_console_command(server,'HighResShot 1100x1000 filename="'+str(OUT/f'phase_{phase}.png')+'"',pcs[0]);T['shots'].add(phase)
    except Exception:finish(traceback.format_exc())


unreal.EditorPythonScripting.set_keep_python_script_alive(True)
closed_grip_handle=unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
