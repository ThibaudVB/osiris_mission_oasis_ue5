import unreal, pathlib, json
out=pathlib.Path(unreal.Paths.project_saved_dir())/'SciFiDoors'
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/FirstPerson/Lvl_FirstPerson')
bp=unreal.load_asset('/Game/Materials/Sci_fi_hallway/Blueprints/BP_Door_01')
a=sub.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class('/Game/Materials/Sci_fi_hallway/Blueprints/BP_Door_01'),unreal.Vector())
rows=[]
for c in a.get_components_by_class(unreal.SceneComponent):
    rows.append(dict(name=c.get_name(),type=c.get_class().get_name(),location=list(c.relative_location.to_tuple()),rotation=list(c.relative_rotation.to_tuple()),scale=list(c.relative_scale3d.to_tuple()),mesh=c.static_mesh.get_path_name() if isinstance(c,unreal.StaticMeshComponent) and c.static_mesh else None))
(out/'asset.json').write_text(json.dumps(rows,indent=2))
unreal.log('DOOR_ASSET_DONE')
