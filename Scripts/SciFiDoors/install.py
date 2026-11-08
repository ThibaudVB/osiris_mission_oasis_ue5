"""Replace the 30 fitted RDC frames with automatic sci-fi assemblies; safe to rerun."""
import unreal, pathlib, json, shutil
root=pathlib.Path(unreal.Paths.project_dir())
out=root/'Saved/SciFiDoors'; out.mkdir(parents=True,exist_ok=True)
asset_dir='/Game/FirstPerson/SciFiDoors'
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert level.load_level('/Game/FirstPerson/Lvl_FirstPerson')
actors=sub.get_all_level_actors()
sources=[a for a in actors if isinstance(a,unreal.StaticMeshActor)
    and a.static_mesh_component.static_mesh
    and a.static_mesh_component.static_mesh.get_name()=='SM_Doorway_01'
    and a.get_actor_location().z > -9000
    and a.get_actor_label().startswith(('POLISH_','RDCP_','C4_'))]
existing=[a for a in actors if isinstance(a,unreal.OsirisAutomaticDoor)]
if existing:
    assert len(existing)==30 and not sources, 'Partial installation: inspect before proceeding'
    unreal.log('DOORS_ALREADY_INSTALLED 30')
else:
    assert len(sources)==30, f'Unexpected frame count {len(sources)}'
    backup=out/'BackupBeforeInstallation'
    if not backup.exists():
        for relative in ['Content/FirstPerson/Lvl_FirstPerson.umap','Content/__ExternalActors__/FirstPerson/Lvl_FirstPerson','Content/__ExternalObjects__/FirstPerson/Lvl_FirstPerson']:
            src=root/relative; dst=backup/relative
            if src.is_dir(): shutil.copytree(src,dst)
            elif src.exists(): dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    unreal.EditorAssetLibrary.make_directory(asset_dir)
    tasks=[]
    for name in ['Door_Open','Door_Close']:
        task=unreal.AssetImportTask(); task.filename=str(root/'SourceAssets/SciFiDoors'/(name+'.wav'))
        task.destination_path=asset_dir; task.destination_name=name
        task.automated=True; task.save=True; task.replace_existing=True
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    sounds=[unreal.load_asset(asset_dir+'/'+name) for name in ['Door_Open','Door_Close']]
    assert all(sounds)
    factory=unreal.BlueprintFactory();factory.set_editor_property('parent_class',unreal.OsirisAutomaticDoor)
    bp=unreal.load_asset(asset_dir+'/BP_OsirisAutomaticDoor')
    if not bp: bp=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_OsirisAutomaticDoor',asset_dir,unreal.Blueprint,factory)
    cls=unreal.EditorAssetLibrary.load_blueprint_class(asset_dir+'/BP_OsirisAutomaticDoor')
    cdo=unreal.get_default_object(cls)
    cdo.set_editor_property('open_sound',sounds[0]);cdo.set_editor_property('close_sound',sounds[1])
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    report=[]
    for source in sources:
        label=source.get_actor_label()
        door=sub.spawn_actor_from_class(cls,source.get_actor_location(),source.get_actor_rotation())
        assert door
        door.set_actor_scale3d(source.get_actor_scale3d())
        door.set_actor_label('AUTO_'+label)
        door.set_folder_path('RDC/Portes_Automatiques')
        door.set_editor_property('tags',['OsirisAutomaticDoor_20261105',source.get_name()])
        door.set_editor_property('open_sound',sounds[0]);door.set_editor_property('close_sound',sounds[1])
        # Preserve any per-instance material overrides on the original fitted frame.
        for i,material in enumerate(source.static_mesh_component.get_materials()):
            if material: door.frame.set_material(i,material)
        report.append(dict(original=source.get_name(),label=label,new=door.get_path_name(),location=list(door.get_actor_location().to_tuple()),rotation=list(door.get_actor_rotation().to_tuple())))
    # Keep reversible originals out of the playable map, without collision.
    for source in sources:
        p=source.get_actor_location()
        source.set_actor_location(unreal.Vector(p.x,p.y,p.z-20000),False,False)
        source.set_actor_hidden_in_game(True)
        source.set_actor_enable_collision(False)
        source.set_folder_path('RDC/Portes_Automatiques/Archives_Cadres_Origine')
        source.set_editor_property('tags',['ArchivedDoorFrame_20261105'])
    assert unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    (out/'installation.json').write_text(json.dumps(report,indent=2))
    unreal.log('DOORS_INSTALLED '+str(len(report)))
