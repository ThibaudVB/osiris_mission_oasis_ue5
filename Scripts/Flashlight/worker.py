import unreal,json,pathlib,traceback,time
from editor_toolset.toolsets.blueprint import BlueprintTools as B
import toolset_registry
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Flashlight'
(OUT/'ready.txt').write_text('ready')
for i in range(3600):
    req=OUT/'request.py'
    if req.exists():
        code=req.read_text();req.unlink()
        try:
            with toolset_registry.tool_raising_exceptions():exec(compile(code,str(req),'exec'),globals())
            (OUT/'response.txt').write_text('OK')
        except:(OUT/'response.txt').write_text(traceback.format_exc())
    if (OUT/'stop.txt').exists():break
    time.sleep(.25)
