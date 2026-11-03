import unreal, json, os
out = os.path.join(unreal.Paths.project_saved_dir(), 'MapPolish')
os.makedirs(out, exist_ok=True)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
data=[]
for a in actors:
    comps=[]
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        mesh=c.static_mesh
        if not mesh: continue
        comps.append(dict(name=c.get_name(),mesh=mesh.get_path_name(),location=list(c.get_world_location().to_tuple()),rotation=str(c.get_world_rotation()),scale=list(c.get_world_scale().to_tuple()),materials=[m.get_path_name() if m else None for m in c.get_materials()]))
    loc,ext=a.get_actor_bounds(False)
    data.append(dict(name=a.get_name(),label=a.get_actor_label(),class_name=a.get_class().get_name(),location=list(a.get_actor_location().to_tuple()),rotation=str(a.get_actor_rotation()),scale=list(a.get_actor_scale3d().to_tuple()),bounds=[list(loc.to_tuple()),list(ext.to_tuple())],components=comps))
with open(os.path.join(out,'actors_before.json'),'w') as f: json.dump(data,f,indent=2)
unreal.log('MAP_POLISH_INSPECT_DONE '+str(len(data)))
