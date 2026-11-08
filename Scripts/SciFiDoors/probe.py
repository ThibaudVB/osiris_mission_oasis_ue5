import unreal,json,pathlib
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/FirstPerson/Lvl_FirstPerson')
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
a=next(a for a in sub.get_all_level_actors() if a.get_actor_label().startswith('POLISH_') and a.get_actor_label().endswith('_Cadre'))
t=a.get_actor_transform()
rows=[]
for z in [-160,-140,-100,0,60,100,120,140,160]:
    hits=[]
    for x in range(0,171,5):
        hit=unreal.SystemLibrary.line_trace_single(world,t.transform_location(unreal.Vector(x,-100,z)),t.transform_location(unreal.Vector(x,100,z)),unreal.TraceTypeQuery.ECC_VISIBILITY,True,[],unreal.DrawDebugTrace.NONE,True)
        if hit: hits.append(x)
    rows.append(dict(z=z,blocked_x=hits))
(pathlib.Path(unreal.Paths.project_saved_dir())/'SciFiDoors/probe.json').write_text(json.dumps(rows,indent=2))
