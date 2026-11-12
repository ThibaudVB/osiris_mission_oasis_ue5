"""Capture the unmodified first-person camera looking toward the carried left-hand case."""
import unreal,pathlib,json,time,traceback
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Medkit/OwnerView';OUT.mkdir(parents=True,exist_ok=True)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old=ObjectTools.get_properties(settings,['PlayNumberOfClients','PlayNetMode']);ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':1,'PlayNetMode':0}))
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem);actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w=unreal.EditorLoadingAndSavingUtils.new_blank_map(False);w.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase.static_class())
floor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-50));floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(unreal.Vector(100,100,1))
actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,110))
human=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud');pickup=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit')
S={'start':time.monotonic(),'shots':set()}
def spawn(w,c,pos):
 api=unreal.get_default_object(unreal.GameplayStatics.static_class());tr=unreal.Transform(location=pos)
 a=api.call_method('BeginDeferredActorSpawnFromClass',(w,c,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT));return api.call_method('FinishSpawningActor',(a,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
def finish(error=None):
 unreal.unregister_slate_post_tick_callback(handle);level.editor_request_end_play();ObjectTools.set_properties(settings,old);(OUT/'report.json').write_text(json.dumps({'passed':error is None,'error':error,'shots':list(S['shots'])},indent=2))
def tick(dt):
 try:
  assert time.monotonic()-S['start']<90
  world=editor.get_game_world()
  if not world:return
  pc=unreal.GameplayStatics.get_player_controller(world,0)
  if not pc:return
  if 'pawn' not in S:
   previous=unreal.GameplayStatics.get_player_pawn(world,0)
   p=spawn(world,human,unreal.Vector(0,0,110));pc.possess(p)
   if previous:previous.destroy_actor()
   S['pawn']=p;S['pickup']=spawn(world,pickup,unreal.Vector(30,0,0));S['time']=unreal.GameplayStatics.get_time_seconds(world)
   unreal.SystemLibrary.execute_console_command(world,'viewmode unlit',pc);return
  t=unreal.GameplayStatics.get_time_seconds(world)-S['time'];p=S['pawn'];pc.set_control_rotation(unreal.Rotator(pitch=-80,yaw=0,roll=0))
  if t>1 and 'picked' not in S:p.call_method('Server_Interact');S['picked']=True
  if t>3 and 'owner' not in S['shots']:
   assert p.get_component_by_class(unreal.OsirisMedkitCarryComponent).is_carrying()
   unreal.SystemLibrary.execute_console_command(world,'HighResShot 1280x720 filename="'+str(OUT/'owner.png')+'"',pc);S['shots'].add('owner')
  if t>5 and 'camera' not in S:
   camera=spawn(world,unreal.CameraActor,unreal.Vector(200,-230,125));camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(45);camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),p.get_actor_location()),True);pc.set_view_target_with_blend(camera,0);S['camera']=camera
  if t>6 and 'observer' not in S['shots']:
   unreal.SystemLibrary.execute_console_command(world,'HighResShot 1000x1000 filename="'+str(OUT/'observer.png')+'"',pc);S['shots'].add('observer')
  if t>8:finish()
 except Exception:finish(traceback.format_exc())
unreal.EditorPythonScripting.set_keep_python_script_alive(True);handle=unreal.register_slate_post_tick_callback(tick);level.editor_request_begin_play()
