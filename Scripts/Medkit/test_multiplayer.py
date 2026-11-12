"""Exercise the existing pickup RPC/inventory and replicated physical carry in two-player PIE."""
import unreal,pathlib,json,time,re,traceback,sys
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Medkit/PIE';OUT.mkdir(parents=True,exist_ok=True)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old=ObjectTools.get_properties(settings,['PlayNumberOfClients','RunUnderOneProcess','ServerPort','bLaunchSeparateServer','PlayNetMode'])
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'ServerPort':19874,'bLaunchSeparateServer':False,'PlayNetMode':1}))
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.EditorLoadingAndSavingUtils.new_blank_map(False);world.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase.static_class())
floor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-50));floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(unreal.Vector(1000,1000,1))
actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,110))
human=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud');pickup=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit')
S={'wall':time.monotonic(),'rows':[],'shots':set(),'closed':False}
snapshot=json.loads((ROOT/'Scripts/Characters/pre_flashlight_view.json').read_text());camera_props=next(v for k,v in snapshot['components'].items() if k.startswith('Camera'))
def spawn(w,c,pos):
 api=unreal.get_default_object(unreal.GameplayStatics.static_class());tr=unreal.Transform(location=pos)
 a=api.call_method('BeginDeferredActorSpawnFromClass',(w,c,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
 return api.call_method('FinishSpawningActor',(a,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
def finish(error=None):
 if S['closed']:return
 S['closed']=True;(OUT/'report.json').write_text(json.dumps({'passed':error is None,'error':error,'samples':S['rows']},indent=2));unreal.unregister_slate_post_tick_callback(handle);level.editor_request_end_play();ObjectTools.set_properties(settings,old)
def tick(dt):
 try:
  assert time.monotonic()-S['wall']<180,'PIE timeout'
  game=editor.get_game_world()
  if not game:return
  server,client=[unreal.find_object(None,re.sub(r'UEDPIE_\d+_','UEDPIE_%d_'%i,game.get_path_name())) for i in [0,1]]
  if not server or not client:return
  pcs=unreal.GameplayStatics.get_all_actors_of_class(server,unreal.PlayerController)
  if len(pcs)<2:return
  if 'spawned' not in S:
   for i,pc in enumerate(pcs):
    prev=unreal.GameplayStatics.get_player_pawn(server,i);p=spawn(server,human,unreal.Vector(-1000 if i==0 else 0,0,110));pc.possess(p)
    if prev:prev.destroy_actor()
   S['pickup']=spawn(server,pickup,unreal.Vector(30,0,0));S['camera']=spawn(server,unreal.CameraActor,unreal.Vector(300,-260,140));pcs[0].set_view_target_with_blend(S['camera'],0)
   unreal.SystemLibrary.execute_console_command(server,'viewmode unlit',pcs[0]);S['spawned']=True;return
  p=unreal.GameplayStatics.get_player_pawn(client,0);remote=unreal.GameplayStatics.get_player_pawn(server,1)
  if not p or p.get_class()!=human:return
  if 'start' not in S:S['start']=unreal.GameplayStatics.get_time_seconds(server)
  t=unreal.GameplayStatics.get_time_seconds(server)-S['start'];phase=int(t/3)
  localpc=unreal.GameplayStatics.get_player_controller(client,0);localpc.set_control_rotation(unreal.Rotator(pitch=-80,yaw=0,roll=0))
  if phase>=1 and 'picked' not in S:
   assert not remote.get_editor_property('HasMedKit')
   assert remote.get_editor_property('NearbyPickup')==S['pickup'],'Overlap did not select the medkit'
   remote.call_method('Server_Interact');S['picked']=True
  if phase==2:
   p.character_movement.max_walk_speed=600;p.add_movement_input(unreal.Vector(1,0,0),1,True)
  if phase==3:p.crouch()
  elif phase>=4:p.un_crouch()
  if phase>=5 and 'consumed' not in S:remote.call_method('Revive');S['consumed']=True
  cam=S['camera'];cam.get_component_by_class(unreal.CameraComponent).set_field_of_view(50);target=remote.get_actor_location()+unreal.Vector(0,-10,-15);pos=target+unreal.Vector(180,-180,25);cam.set_actor_location(pos,False,False);cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos,target),True)
  if t%3>1.7:
   comp=p.get_component_by_class(unreal.OsirisMedkitCarryComponent);other=remote.get_component_by_class(unreal.OsirisMedkitCarryComponent)
   case=comp.get_editor_property('carried_medkit');case2=other.get_editor_property('carried_medkit');body=next(c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body');camera=p.get_component_by_class(unreal.CameraComponent)
   centre=case.get_world_transform().transform_location(unreal.Vector(0,0,-14));v=camera.get_world_transform().inverse_transform_location(centre)
   row={'phase':phase,'inventory':comp.is_carrying(),'server_inventory':other.is_carrying(),'slot':str(p.get_editor_property('SecondSlotItem')),'hidden':case.get_editor_property('hidden_in_game'),'remote_hidden':case2.get_editor_property('hidden_in_game'),'owner_no_see':case.get_editor_property('owner_no_see'),'alpha':body.get_anim_instance().get_editor_property('medkit_carry_alpha'),'camera_parent':camera.get_attach_parent().get_name(),'camera_offset_error':(camera.relative_location-unreal.Vector(*camera_props['relative_location'])).length(),'speed':p.get_velocity().length(),'view_case':[v.x,v.y,v.z],'case_bottom':case.get_world_transform().transform_location(unreal.Vector(0,0,-30.6213)).z,'crouched':p.character_movement.is_crouching()}
   expected=1<=phase<5
   assert row['inventory']==expected and row['server_inventory']==expected,row
   assert row['hidden']==(not expected) and row['remote_hidden']==(not expected),row
   assert not row['owner_no_see'] and row['camera_parent']=='FirstPersonMesh',row
   if phase!=3:assert row['camera_offset_error']<.1,row
   if expected:
    assert row['case_bottom']>1,row
    row['case_properties']=ObjectTools.get_properties(case2,['StaticMesh','bVisible','bHiddenInGame','bOwnerNoSee','bOnlyOwnerSee','RelativeLocation','RelativeRotation','RelativeScale3D','BoundsScale'])
    assert case.get_attach_parent()==body and str(case.get_attach_socket_name())=='hand_l'
    assert row['alpha']>.98,row
   else:assert row['alpha']<.02,row
   if phase==1:
    assert not unreal.SystemLibrary.is_valid(S['pickup']),'Picked actor remained in world'
    assert row['case_bottom']>0,row
    assert v.x>0 and abs(v.y/v.x)<1 and abs(v.z/v.x)<.5625,'Case outside left/down view'
   if phase==5:assert 'NONE: 0' in row['slot'],row
   S['rows'].append(row)
   if phase not in S['shots']:
    unreal.SystemLibrary.execute_console_command(server,'HighResShot 1100x900 filename="'+str(OUT/f'remote_{phase}.png')+'"',pcs[0]);S['shots'].add(phase)
   if phase>=6:
    assert any(r['phase']==2 and r['speed']>400 for r in S['rows']),'Run did not move'
    assert any(r['phase']==3 and r['crouched'] for r in S['rows']),'Crouch not exercised'
    finish()
 except Exception:finish(traceback.format_exc())
unreal.EditorPythonScripting.set_keep_python_script_alive(True);handle=unreal.register_slate_post_tick_callback(tick);level.editor_request_begin_play()
