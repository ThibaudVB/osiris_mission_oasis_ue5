"""Make the two existing server-named lobby events reliable server RPCs."""
import unreal, pathlib, json, shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
backup=OUT/'Backup/BP_LobbyPlayerController.uasset'
if not backup.exists():shutil.copy2(ROOT/'Content/Lobby/BP_LobbyPlayerController.uasset',backup)
bp=unreal.load_asset('/Game/Lobby/BP_LobbyPlayerController');bp.modify(True)
cdo=unreal.get_default_object(bp.generated_class())
was_replicated=bool(cdo.get_editor_property('replicates'))
cdo.set_editor_property('replicates',True)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
# Engine SET edits the UPROPERTY through ImportText and PostEditChangeProperty.
# FunctionFlags is not exposed by Python's standard editor property wrapper.
flags=0x04000000|0x08000000|0x00020000|0x40|0x80|0x00200000
changed=[]
for n in B.find_nodes(B.get_graph(bp,'EventGraph')):
    if isinstance(n,unreal.K2Node_CustomEvent) and str(n.get_node_title()).split('\n')[0] in ['Server_SetReadyStatus','Server_UpdateLobbySkin']:
        n.modify(True)
        unreal.SystemLibrary.execute_console_command(world,'setnopec '+n.get_path_name()+' FunctionFlags '+str(flags))
        task=unreal.AssetExportTask();task.object=n;task.filename=str(OUT/(n.get_name()+'_rpc.t3d'));task.automated=True;task.prompt=False;task.exporter=unreal.ObjectExporterT3D()
        assert unreal.Exporter.run_asset_export_task(task)
        exported=pathlib.Path(task.filename).read_text()
        assert 'FunctionFlags='+str(flags) in exported,exported[:1500]
        changed.append(n.get_name())
assert len(changed)==2,changed
# Regenerate the skeleton signature as well as bytecode. RPC flags are part of
# that signature; a plain compile can leave callers using the previous local one.
temporary='OsirisRefreshNetworkSignatures'
if temporary not in str(B.list_variables(bp)):B.add_variable(bp,temporary,'bool')
B.remove_variable(bp,temporary)
B.compile_blueprint(bp);assert unreal.EditorAssetLibrary.save_loaded_asset(bp,False)
unreal.SystemLibrary.execute_console_command(world,'LISTFUNC BP_LobbyPlayerController_C Server_SetReadyStatus')
unreal.SystemLibrary.execute_console_command(world,'LISTFUNC SKEL_BP_LobbyPlayerController_C Server_SetReadyStatus')
# Kismet can emit optimized local calls for a previously non-networked event.
# Recompile its UI caller after changing the controller's RPC flags.
widget=unreal.load_asset('/Game/Lobby/WBP_Lobby');widget.modify(True)
B.compile_blueprint(widget);assert unreal.EditorAssetLibrary.save_loaded_asset(widget,False)
(OUT/'network_events_repaired.json').write_text(json.dumps({'events':changed,'flags':hex(flags),'controller_was_replicated':was_replicated,'controller_is_replicated':bool(unreal.get_default_object(bp.generated_class()).get_editor_property('replicates'))},indent=2))
