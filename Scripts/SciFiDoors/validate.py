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
    assert a.get_editor_property('replicates')
    assert abs(a.travel_seconds - .9)<.001
    assert a.frame.get_editor_property('visible')
    assert a.frame.static_mesh.get_name()=='SM_ONeal_Bulkhead'
    assert a.frame.get_material(0).get_name()=='MI_Concrete_01'
    assert (a.frame.relative_location-a.housing.relative_location).length()<.01
    assert (a.get_actor_scale3d()-unreal.Vector(1,1,1)).length()<.001
    for component, part in [(a.housing,'Frame'), (a.left_leaf,'NegativePanel'),
                            (a.right_leaf,'PositivePanel'), (a.upper_panel,'UpperPanel')]:
        assert component.static_mesh.get_name()=='SM_ONeal_'+part
        assert component.get_material(0).get_name()=='M_ONealDoor'
        assert (component.get_world_scale()-unreal.Vector(1,1,1)).length()<.001
        assert (component.relative_location-a.housing.relative_location).length()<.01
    assert a.opening_width==190 and a.opening_height==256
    originals=[b for b in actors if b.get_name()==row['original']]
    assert all(b.get_actor_location().z < -9000 and not b.get_actor_enable_collision() for b in originals)
    rows.append(dict(label=a.get_actor_label(),audio=True,replicated=True,aligned=True))
(out/'validation.json').write_text(json.dumps(dict(count=len(rows),doors=rows),indent=2))
unreal.log('DOORS_VALIDATED 30')
