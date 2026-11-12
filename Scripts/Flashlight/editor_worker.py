import unreal,json,pathlib,traceback,time
from editor_toolset.toolsets.blueprint import BlueprintTools as B
import toolset_registry
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Flashlight';started=time.monotonic()
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
(OUT/'editor_ready.txt').write_text('ready')
def pump(dt):
    req=OUT/'editor_request.py'
    if req.exists():
        code=req.read_text();req.unlink()
        try:
            with toolset_registry.tool_raising_exceptions():exec(compile(code,str(req),'exec'),globals())
            (OUT/'editor_response.txt').write_text('OK')
        except:(OUT/'editor_response.txt').write_text(traceback.format_exc())
    if (OUT/'editor_stop.txt').exists() or time.monotonic()-started>900:unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(pump)
