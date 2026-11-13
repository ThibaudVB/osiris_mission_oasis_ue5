"""Build a disposable standalone preview that captures the real game UI then exits."""
import unreal, pathlib, re
from editor_toolset.toolsets.blueprint import BlueprintTools as B, _BlueprintCache
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
folder='/Game/Developers/OsirisLobbyTests'
name='BP_LobbyPreviewDirector'
bp=unreal.load_asset(folder+'/'+name) if unreal.EditorAssetLibrary.does_asset_exist(folder+'/'+name) else B.create(folder,name,unreal.Actor.static_class())
g=B.get_graph(bp,'EventGraph')
code='''(event EventBeginPlay
  (Development|ExecuteConsoleCommand "DisableAllScreenMessages")
  (Development|ExecuteConsoleCommand "r.SetRes 1675x941w")
  (Development|ExecuteConsoleCommand "setname Thibaud")
  (Utilities|FlowControl|Delay 5.0)
  (Development|ExecuteConsoleCommand "Shot showui -nosuffix filename=/private/tmp/osiris-lobby-final.png")
  (Utilities|FlowControl|Delay 2.0)
  (Development|ExecuteConsoleCommand "quit"))'''.replace('{shot}',str(OUT/'lobby_final.png'))
_BlueprintCache._graph_node_types.clear()
for token in set(re.findall(r'(?<=\()\|[A-Za-z_][A-Za-z_0-9]*',code)):
    choices=[t for t in B.find_node_types(g,token[1:]) if t.endswith(token)]
    assert len(choices)==1,(token,choices)
    code=code.replace(token,choices[0])
B.write_graph_dsl(g,code);B.compile_blueprint(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)
path=folder+'/L_LobbyPreview'
if not unreal.EditorAssetLibrary.does_asset_exist(path):unreal.EditorAssetLibrary.duplicate_asset('/Game/Lobby/Lvl_Lobby',path)
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);level.load_level(path)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if not any(a.get_class()==bp.generated_class() for a in actors.get_all_level_actors()):actors.spawn_actor_from_class(bp.generated_class(),unreal.Vector(0,0,-200))
level.save_current_level()
(OUT/'preview_ready.txt').write_text(path)
