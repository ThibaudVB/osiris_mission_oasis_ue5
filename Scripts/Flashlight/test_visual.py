"""Single-player visual check, using an isolated map and the actual pawn camera."""
import unreal,pathlib,time,traceback,json
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/('Saved/Flashlight/'+globals().get('VISUAL_FOLDER','Visual'));OUT.mkdir(exist_ok=True)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':1,'RunUnderOneProcess':True,'ServerPort':17777,'bLaunchSeparateServer':False}))
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Developers/OsirisFlashlightTests/L_FlashlightNetworkTest')
cls=unreal.EditorAssetLibrary.load_blueprint_class(globals().get('PAWN_PATH','/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud'))
V={'start':None,'shots':set()}
def spawn(w,c,pos):
 tr=unreal.Transform(location=pos);s=unreal.get_default_object(unreal.GameplayStatics.static_class())
 a=s.call_method('BeginDeferredActorSpawnFromClass',(w,c,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
 return s.call_method('FinishSpawningActor',(a,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
def tick(dt):
 try:
  w=editor.get_game_world()
  if w is None:return
  pc=unreal.GameplayStatics.get_player_controller(w,0)
  if pc is None:return
  if V['start'] is None:
   old=unreal.GameplayStatics.get_player_pawn(w,0);p=spawn(w,cls,unreal.Vector(0,0,110));pc.possess(p)
   if old:old.destroy_actor()
   V.update(start=time.monotonic(),pawn=p)
   unreal.SystemLibrary.execute_console_command(w,'viewmode unlit',pc)
   return
  t=time.monotonic()-V['start'];p=V['pawn']
  if t>3 and 'first_person' not in V['shots']:
   unreal.SystemLibrary.execute_console_command(w,'HighResShot 1600x900 filename="'+str(OUT/'first_person.png')+'"',pc);V['shots'].add('first_person')
   cm=unreal.GameplayStatics.get_player_camera_manager(w,0);equipment=p.get_component_by_class(unreal.OsirisFlashlightComponent);lamp=equipment.get_editor_property('world_flashlight')
   (OUT/'positions.json').write_text(json.dumps({'camera':str(cm.get_camera_location()),'rotation':str(cm.get_camera_rotation()),'lamp':str(lamp.get_world_transform()),'meshes':[{ 'name':c.get_name(),'animation_class':str(c.get_editor_property('anim_class')),'transform':str(c.get_world_transform()),'hand':str(c.get_socket_location('hand_r')),'head':str(c.get_socket_location('head'))} for c in p.get_components_by_class(unreal.SkeletalMeshComponent)]},indent=2))
  if t>5 and 'released' not in V['shots']:
   pc.un_possess();V['shots'].add('released')
  if t>6 and 'third_person' not in V['shots']:
   body=p.get_component_by_class(unreal.OsirisFlashlightComponent).get_editor_property('world_flashlight').get_attach_parent();hand=body.get_socket_location('hand_r');pos=hand+unreal.Vector(65,65,25)
   cam=spawn(w,unreal.CameraActor.static_class(),pos);cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos,hand),True);pc.set_view_target_with_blend(cam,0)
   V['shots'].add('third_person')
  if t>7 and 'third_shot' not in V['shots']:
   unreal.SystemLibrary.execute_console_command(w,'HighResShot 1600x900 filename="'+str(OUT/'third_person.png')+'"',pc);V['shots'].add('third_shot')
  if t>9:
   unreal.unregister_slate_post_tick_callback(vh);level.editor_request_end_play();(OUT/'done.txt').write_text('OK')
 except:
  (OUT/'error.txt').write_text(traceback.format_exc());unreal.unregister_slate_post_tick_callback(vh)
vh=unreal.register_slate_post_tick_callback(tick);level.editor_request_begin_play()
