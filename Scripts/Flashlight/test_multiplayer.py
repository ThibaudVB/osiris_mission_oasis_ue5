"""Isolated two-player PIE test of owner RPC, replication, pose alpha and hand attachments."""
import unreal,pathlib,json,time,re,traceback
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Flashlight/Multiplayer';OUT.mkdir(exist_ok=True)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old_settings=ObjectTools.get_properties(settings,['PlayNumberOfClients','RunUnderOneProcess','ServerPort','bLaunchSeparateServer'])
# The previous isolated run terminated before restoring its temporary settings.
original=json.loads(old_settings);original.update({'PlayNumberOfClients':1,'ServerPort':17777});old_settings=json.dumps(original)
assert ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'ServerPort':19871,'bLaunchSeparateServer':False}))
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase.static_class())
floor=actors.spawn_actor_from_class(unreal.StaticMeshActor.static_class(),unreal.Vector(0,0,-50));floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(unreal.Vector(100,100,1))
actors.spawn_actor_from_class(unreal.PlayerStart.static_class(),unreal.Vector(0,0,110))
assert unreal.EditorLoadingAndSavingUtils.save_map(world,'/Game/Developers/OsirisFlashlightTests/L_FlashlightNetworkTest')
classes=[unreal.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter'),unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')]
S={'wall_start':time.monotonic(),'spawned':False,'records':[],'last_sample':-1,'off_sent':False,'on_sent':False,'closed':False,'shots':set()}

def find_worlds():
    game=editor.get_game_world()
    if game is None:return None,None
    path=game.get_path_name()
    return tuple(unreal.find_object(None,re.sub(r'UEDPIE_\d+_',f'UEDPIE_{i}_',path)) for i in [0,1])

def spawn(world,cls,loc):
    transform=unreal.Transform(location=loc)
    spawner=unreal.get_default_object(unreal.GameplayStatics.static_class())
    actor=spawner.call_method('BeginDeferredActorSpawnFromClass',(world,cls,transform,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    return spawner.call_method('FinishSpawningActor',(actor,transform,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))

def finish(error=None):
    if S['closed']:return
    S['closed']=True
    (OUT/'report.json').write_text(json.dumps({'passed':error is None,'error':error,'records':S['records']},indent=2))
    unreal.unregister_slate_post_tick_callback(test_handle)
    if error is None:
        level.editor_request_end_play();ObjectTools.set_properties(settings,old_settings)
        (ROOT/'Saved/Flashlight/network_test_done.txt').write_text('passed')

def tick(dt):
    try:
        if time.monotonic()-S['wall_start']>240:raise RuntimeError('Network PIE timed out')
        server,client=find_worlds()
        if server is None or client is None:return
        controllers=unreal.GameplayStatics.get_all_actors_of_class(server,unreal.PlayerController.static_class())
        if len(controllers)<2:return
        if not S['spawned']:
            for idx,pc in enumerate(controllers):
                old=unreal.GameplayStatics.get_player_pawn(server,idx)
                pawn=spawn(server,classes[idx],unreal.Vector(-250+idx*500,0,110));pc.possess(pawn)
                if old:old.destroy_actor()
            S['spawned']=True;return
        pawn=unreal.GameplayStatics.get_player_pawn(client,0)
        if pawn is None or pawn.get_class()!=classes[1]:return
        equipment=pawn.get_component_by_class(unreal.OsirisFlashlightComponent)
        if equipment is None:return
        if 'start' not in S:S['start']=unreal.GameplayStatics.get_time_seconds(server)
        t=unreal.GameplayStatics.get_time_seconds(server)-S['start']
        if t>4 and not S['off_sent']:equipment.set_equipped(False);S['off_sent']=True
        if t>7 and not S['on_sent']:equipment.set_equipped(True);S['on_sent']=True
        if 11<t<14:pawn.crouch();pawn.add_movement_input(unreal.Vector(1,0,0),1,True)
        client_pc=unreal.GameplayStatics.get_player_controller(client,0)
        server_pc=unreal.GameplayStatics.get_player_controller(server,0)
        if t>1.5 and 'third_person' not in S['shots']:
            server_target=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(server,unreal.Character.static_class()) if a.get_name()==pawn.get_name())
            body=next(c for c in server_target.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body')
            hand=body.get_socket_location('hand_r')
            pos=hand+unreal.Vector(85,70,30)
            camera=spawn(server,unreal.CameraActor.static_class(),pos)
            camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos,hand),True)
            camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(60)
            server_pc.set_view_target_with_blend(camera,0.0)
            unreal.SystemLibrary.execute_console_command(server,'viewmode unlit',server_pc)
            unreal.SystemLibrary.execute_console_command(server,'HighResShot 1600x900 filename="'+str(OUT/'third_person.png')+'"',server_pc)
            S['shots'].add('third_person')
        if t>2.5 and 'first_person' not in S['shots']:
            unreal.SystemLibrary.execute_console_command(client,'viewmode unlit',client_pc)
            unreal.SystemLibrary.execute_console_command(client,'HighResShot 1600x900 filename="'+str(OUT/'first_person.png')+'"',client_pc)
            S['shots'].add('first_person')
        if t-S['last_sample']>.25:
            S['last_sample']=t;frame={'time':t,'client_name':pawn.get_name(),'client_speed':pawn.get_velocity().length(),'views':[]}
            for label,w in [('server',server),('client',client)]:
                for p in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Character.static_class()):
                    e=p.get_component_by_class(unreal.OsirisFlashlightComponent)
                    if e is None:continue
                    lamp=e.get_editor_property('world_flashlight');body=lamp.get_attach_parent() if lamp else None
                    anim=body.get_anim_instance() if body else None
                    data={'world':label,'name':p.get_name(),'equipped':e.is_equipped(),'local':p.is_locally_controlled(),'body':body.get_name() if body else None,'socket':str(lamp.get_attach_socket_name()) if lamp else None,'alpha':anim.get_editor_property('flashlight_grip_alpha') if isinstance(anim,unreal.OsirisFlashlightAnimInstance) else None,'lamp_hidden':lamp.get_editor_property('hidden_in_game') if lamp else None,'distance_to_wrist':(lamp.get_world_location()-body.get_socket_location('hand_r')).length() if body else None,'spotlights':len(p.get_components_by_class(unreal.SpotLightComponent))}
                    frame['views'].append(data)
                    if t>1:
                        assert data['body'] in ['Body','CharacterMesh0'] and data['socket']=='hand_r',data
                        assert data['distance_to_wrist']<15,data
                        assert data['spotlights']==0,data
                    if (1<t<2.8) or (9<t<14):
                        assert data['equipped'] and not data['lamp_hidden'] and data['alpha']>.9,data
                    if 5.5<t<6.8 and p.get_name()==pawn.get_name():
                        assert not data['equipped'] and data['lamp_hidden'] and data['alpha']<.1,data
            S['records'].append(frame)
        if t>15:
            assert any(f['client_speed']>20 for f in S['records'] if 11<f['time']<14),'No client movement'
            assert any(len(f['views'])==4 for f in S['records']),'Both replicated characters were not visible in both worlds'
            finish()
    except Exception:finish(traceback.format_exc())

test_handle=unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
(OUT/'status.txt').write_text('two-player PIE requested')
