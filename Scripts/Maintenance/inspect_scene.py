import unreal as u, pathlib, json
root=pathlib.Path(u.Paths.project_dir())
out=root/'Saved/Maintenance'; out.mkdir(exist_ok=True)
ats=u.get_editor_subsystem(u.EditorActorSubsystem)
def vec(v):return [round(v.x,2),round(v.y,2),round(v.z,2)]
rows=[]
for a in ats.get_all_level_actors():
    o,e=a.get_actor_bounds(False)
    c=a.get_component_by_class(u.StaticMeshComponent)
    rows.append(dict(label=a.get_actor_label(),path=a.get_path_name(),pos=vec(a.get_actor_location()),origin=vec(o),extent=vec(e),mesh=c.static_mesh.get_path_name() if c and c.static_mesh else None,folder=str(a.get_folder_path())))
(out/'scene.json').write_text(json.dumps(rows,indent=2))
assets=u.AssetRegistryHelpers.get_asset_registry().get_assets_by_class(u.TopLevelAssetPath('/Script/Engine','StaticMesh'),True)
(out/'mesh_library.json').write_text(json.dumps([str(a.package_name) for a in assets],indent=2))
u.log('MAINTENANCE INSPECT DONE: '+str(len(rows)))
