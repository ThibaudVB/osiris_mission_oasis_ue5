import unreal,pathlib,traceback,time,runpy
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Flashlight';started=time.monotonic()
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
env={'__name__':'__main__'}
def pump(dt):
    req=OUT/'test_request.py'
    if req.exists():
        code=req.read_text();req.unlink()
        try:exec(compile(code,str(req),'exec'),env)
        except:(OUT/'test_setup_error.txt').write_text(traceback.format_exc())
    if (OUT/'network_test_done.txt').exists() or time.monotonic()-started>600:unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(pump)
try:env.update(runpy.run_path(str(ROOT/'Scripts/Flashlight/test_multiplayer.py'),run_name='__main__'))
except:(OUT/'test_setup_error.txt').write_text(traceback.format_exc())
