"""Refresh existing medkit pickups, or add one beside the first player spawn."""
import unreal,pathlib,json
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Medkit'
world=unreal.EditorLoadingAndSavingUtils.load_map('/Game/FirstPerson/Lvl_FirstPerson')
assert world
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
pickups=[];starts=[]
for a in actors.get_all_level_actors():
 if isinstance(a,unreal.PlayerStart):starts.append(a)
 try:
  if unreal.MathLibrary.class_is_child_of(a.get_class(),unreal.EditorAssetLibrary.load_blueprint_class('/Game/BP_Pickup')) and 'MEDKIT' in str(a.get_editor_property('ItemType')).upper().replace('_',''):pickups.append(a)
 except Exception:pass
rows=[]
for a in pickups:
 a.modify()
 a.call_method('UserConstructionScript')
 rows.append({'name':a.get_actor_label(),'position':str(a.get_actor_location()),'existing':True})
if not pickups:
 assert starts,'No player spawn found; do not invent a placement'
 start=sorted(starts,key=lambda a:a.get_name())[0];pos=start.get_actor_location()+start.get_actor_forward_vector()*130+start.get_actor_right_vector()*-80
 # Find the walkable floor rather than placing the handle pivot at eye height.
 hit=unreal.SystemLibrary.line_trace_single(world,pos+unreal.Vector(0,0,50),pos-unreal.Vector(0,0,400),unreal.TraceTypeQuery.ECC_VISIBILITY,False,[],unreal.DrawDebugTrace.NONE,True)
 info=unreal.get_default_object(unreal.GameplayStatics.static_class()).call_method('BreakHitResult',(hit,))
 assert info[0], 'No floor below the proposed medkit placement'
 pos=info[5]+unreal.Vector(0,0,1)
 cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit')
 a=actors.spawn_actor_from_class(cls,pos);a.set_actor_label('Medkit_LeftHand_Pickup');a.set_folder_path('Gameplay/Pickups')
 unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,False)
 rows.append({'name':a.get_actor_label(),'position':str(a.get_actor_location()),'existing':False})
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,False)
(OUT/'map_placement.json').write_text(json.dumps(rows,indent=2))
