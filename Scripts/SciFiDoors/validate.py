"""Read back the saved installation; no modifications."""
import unreal, pathlib, json
root=pathlib.Path(unreal.Paths.project_dir());out=root/'Saved/SciFiDoors'
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/FirstPerson/Lvl_FirstPerson')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
doors=[a for a in actors if isinstance(a,unreal.OsirisAutomaticDoor)]
expected=json.loads((out/'installation.json').read_text())
rows=[]
assert len(doors)==len(expected)==30
for row in expected:
    a=next(a for a in doors if a.get_actor_label()=='AUTO_'+row['label'])
    assert (a.get_actor_location()-unreal.Vector(*row['location'])).length()<.01
    assert a.open_sound and a.close_sound
    assert a.frame.static_mesh and a.left_leaf.static_mesh and a.right_leaf.static_mesh
    assert a.get_editor_property('replicates')
    assert abs(a.left_leaf.relative_location.x + a.opening_width/4)<.01
    assert abs(a.right_leaf.relative_location.x - a.opening_width/4)<.01
    assert a.opening_width==142 and a.opening_height==222
    originals=[b for b in actors if b.get_name()==row['original']]
    assert all(b.get_actor_location().z < -9000 and not b.get_actor_enable_collision() for b in originals)
    rows.append(dict(label=a.get_actor_label(),audio=True,replicated=True,aligned=True))
(out/'validation.json').write_text(json.dumps(dict(count=len(rows),doors=rows),indent=2))
unreal.log('DOORS_VALIDATED 30')
