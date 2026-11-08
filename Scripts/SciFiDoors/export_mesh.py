import unreal,pathlib
out=pathlib.Path(unreal.Paths.project_saved_dir())/'SciFiDoors'
for name in ['SM_Doorway_01','SM_Door_half_01']:
    task=unreal.AssetExportTask()
    task.object=unreal.load_asset('/Game/Materials/Sci_fi_hallway/Models/'+name)
    task.filename=str(out/(name+'.obj'))
    task.automated=True;task.prompt=False
    task.exporter=unreal.StaticMeshExporterOBJ()
    assert unreal.Exporter.run_asset_export_task(task)
