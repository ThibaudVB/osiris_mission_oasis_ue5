import unreal, json, pathlib
out = pathlib.Path(unreal.Paths.project_saved_dir()) / 'SciFiDoors'
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/FirstPerson/Lvl_FirstPerson')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
rows=[]
for a in actors:
    comps=[]
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh
        if m:
            b=m.get_bounding_box()
            comps.append(dict(name=c.get_name(),mesh=m.get_path_name(),location=list(c.get_world_location().to_tuple()),rotation=list(c.get_world_rotation().to_tuple()),scale=list(c.get_world_scale().to_tuple()),min=list(b.min.to_tuple()),max=list(b.max.to_tuple())))
    rows.append(dict(name=a.get_name(),label=a.get_actor_label(),class_name=a.get_class().get_path_name(),location=list(a.get_actor_location().to_tuple()),rotation=list(a.get_actor_rotation().to_tuple()),scale=list(a.get_actor_scale3d().to_tuple()),components=comps))
(out/'inventory.json').write_text(json.dumps(rows,indent=2))
for path in ['/Game/Materials/Sci_fi_hallway/Models/SM_Door_half_01','/Game/Materials/Sci_fi_hallway/Models/SM_Doorway_01']:
    m=unreal.load_asset(path)
    unreal.log('DOOR_MESH '+path+' '+str(m.get_bounding_box()))
unreal.log('DOOR_INSPECT_DONE '+str(len(rows)))
