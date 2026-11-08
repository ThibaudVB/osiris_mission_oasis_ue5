import unreal,json,pathlib
out=pathlib.Path(unreal.Paths.project_saved_dir())/'SciFiDoors'
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/FirstPerson/Lvl_FirstPerson')
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors=sub.get_all_level_actors()
names={r['original'] for r in json.loads((out/'installation.json').read_text())}
for a in actors:
    if a.get_name() in names:
        p=a.get_actor_location()
        if p.z>-9000: a.set_actor_location(unreal.Vector(p.x,p.y,p.z-20000),False,False)
        a.set_actor_hidden_in_game(True)
        a.set_actor_enable_collision(False)
        a.set_folder_path('RDC/Portes_Automatiques/Archives_Cadres_Origine')
        a.set_editor_property('tags',['ArchivedDoorFrame_20261105'])
assert unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
unreal.log('DOOR_ORIGINALS_ARCHIVED')
