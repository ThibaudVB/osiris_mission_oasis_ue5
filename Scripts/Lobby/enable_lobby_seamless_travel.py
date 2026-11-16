"""Preserve network connections through menu/lobby server travel."""
import unreal as u,pathlib,shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir()).resolve();out=root/'Saved/NetworkDiagnosis'
for path in ['/Game/BP_MenuGameMode','/Game/Lobby/BP_LobbyGameMode']:
 bp=u.load_asset(path);f=root/'Content'/(path.removeprefix('/Game/')+'.uasset');backup=out/(f.stem+'.before-seamless.uasset')
 if not backup.exists():shutil.copy2(f,backup)
 cdo=u.get_default_object(bp.generated_class());cdo.set_editor_property('use_seamless_travel',True)
 B.compile_blueprint(bp);assert u.get_default_object(bp.generated_class()).get_editor_property('use_seamless_travel')
 assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('OSIRIS_SEAMLESS_TRAVEL_SAVED')
