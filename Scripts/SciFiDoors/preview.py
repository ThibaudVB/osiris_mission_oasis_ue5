"""Editor startup: inspect the saved doors and frame a representative entrance."""
import unreal,pathlib
exec((pathlib.Path(unreal.Paths.project_dir())/'Scripts/SciFiDoors/validate.py').read_text())
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a=next(a for a in sub.get_all_level_actors() if a.get_actor_label()=='AUTO_RDCP_04_Logistique_P177_Sas_Entree')
t=a.get_actor_transform()
position=t.transform_location(unreal.Vector(0,-420,-5))
rotation=unreal.MathLibrary.find_look_at_rotation(position,t.transform_location(unreal.Vector(0,0,-40)))
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(position,rotation)
sub.set_selected_level_actors([])
unreal.log('DOOR_PREVIEW_READY')
elapsed=0.
def capture(delta):
    global elapsed
    elapsed+=delta
    if elapsed>15:
        unreal.unregister_slate_post_tick_callback(capture_handle)
        unreal.AutomationLibrary.take_high_res_screenshot(1280,720,str(pathlib.Path(unreal.Paths.project_saved_dir())/'SciFiDoors/door_preview.png'))
capture_handle=unreal.register_slate_post_tick_callback(capture)
