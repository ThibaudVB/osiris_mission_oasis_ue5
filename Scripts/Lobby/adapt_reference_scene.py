"""Frame the live character against existing textured station assets."""
import unreal as u, pathlib, json
ROOT=pathlib.Path(u.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);level.load_level('/Game/Lobby/Lvl_Lobby')
ats=u.get_editor_subsystem(u.EditorActorSubsystem);actors=ats.get_all_level_actors()
camera=next(a for a in actors if a.get_actor_label()=='LobbyCamera')
camera.set_actor_location(u.Vector(700,-150,134),False,False);camera.get_component_by_class(u.CameraComponent).set_field_of_view(55)
floor=u.load_asset('/Game/Sci_fi_hallway/Materials/M_Floor_tile_01')
wall=u.load_asset('/Game/Sci_fi_hallway/Materials/M_Wall_hatch')
for a in actors:
    name=a.get_actor_label()
    if isinstance(a,u.PlayerStart):continue
    comp=a.get_component_by_class(u.StaticMeshComponent)
    if comp and name in ['Floor','LobbyUI_Deck'] and isinstance(floor,u.MaterialInterface):comp.set_material(0,floor)
    if comp and name.startswith('LobbyUI_WallInset') and isinstance(wall,u.MaterialInterface):comp.set_material(0,wall)
    if name.startswith('LobbyUI_BoardingPad'):
        i=int(name[-1]);a.set_actor_location(u.Vector(0,55-i*95,-1),False,False);a.set_actor_scale3d(u.Vector(.85,.85,.035))
    if name.startswith('LobbyUI_PadGuide'):
        i=int(name[-1]);a.set_actor_location(u.Vector(65,55-i*95,-.5),False,False)
starts=sorted([a for a in actors if isinstance(a,u.PlayerStart)],key=lambda a:a.get_name())
for i,a in enumerate(starts):a.set_actor_location(u.Vector(0,55-i*95,94),False,False)
level.save_current_level()
(OUT/'reference_scene.json').write_text(json.dumps({'camera':str(camera.get_actor_transform()),'fov':55,'materials':[floor.get_path_name(),wall.get_path_name()]},indent=2))
