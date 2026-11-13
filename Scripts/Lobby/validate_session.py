"""Isolated validation session; restore PIE settings and exit after the report."""
import unreal, pathlib, time, json, traceback
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
try:
    perf=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
    ObjectTools.set_properties(perf,json.dumps({'bThrottleCPUWhenNotForeground':False}))
except Exception as e:unreal.log_warning(str(e))
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);level.load_level('/Game/Lobby/Lvl_Lobby')
report=OUT/'multiplayer_report.json';started=time.time();ctx={'__name__':'__main__'}
exec(compile((ROOT/'Scripts/Lobby/test_multiplayer.py').read_text(),'test_multiplayer.py','exec'),ctx)
(OUT/'validation_started.txt').write_text(str(started))
state={'finished':None}
def monitor(dt):
    if report.exists() and report.stat().st_mtime>=started:
        if state['finished'] is None:state['finished']=time.monotonic()
        if time.monotonic()-state['finished']>3:
            unreal.unregister_slate_post_tick_callback(validation_monitor)
            unreal.SystemLibrary.quit_editor()
validation_monitor=unreal.register_slate_post_tick_callback(monitor)
