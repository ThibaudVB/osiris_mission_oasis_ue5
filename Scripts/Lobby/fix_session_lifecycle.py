"""Keep connected players on host travel, clean up sessions, log discovery inputs."""
import unreal as u,pathlib,shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir()).resolve();out=root/'Saved/NetworkDiagnosis';out.mkdir(exist_ok=True)
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT

def p(n,name,d):return next(x for x in B._list_pins(n,d) if str(x.get_pin_name())==name)
def link(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
def val(a,v):B.set_pin_value(B._pin_to_id(a),v)
def detach(a):
 for b in list(a.list_connected_pins()):B.break_pins(B._pin_to_id(a),B._pin_to_id(b))
def setup(path):
 file=root/'Content'/(path.removeprefix('/Game/')+'.uasset');backup=out/(file.stem+'.before-lifecycle.uasset')
 if not backup.exists():shutil.copy2(file,backup)
 bp=u.load_asset(path);g=B.get_graph(bp,'EventGraph');return bp,g,u.BlueprintGraphEditor.get_graph_editor(g)
def cleanup(g,ed,entry):
 targets=list(p(entry,'then',O).list_connected_pins());detach(p(entry,'then',O))
 options=B.find_node_types(g,'DestroySession');kind=next(t for t in options if t.endswith('|DestroySession'))
 destroy=B.create_node(g,kind,u.IntPoint());destroy.rename('OsirisLifecycleDestroySession')
 controller=ed.add_call_function_node('/Script/Engine.GameplayStatics:GetPlayerController')
 link(p(controller,'ReturnValue',O),p(destroy,'PlayerController',I));link(p(entry,'then',O),p(destroy,'execute',I))
 for t in targets:
  link(p(destroy,'OnSuccess',O),t);link(p(destroy,'OnFailure',O),t)
 return destroy
bp,g,ed=setup('/Game/WBP_MultiplayerMenu');nodes={n.get_name():n for n in B.find_nodes(g)}
if not any(n.get_name().startswith('OsirisLifecycle') for n in nodes.values()):
 # ServerTravel carries PIE clients through the map transition.
 old=nodes['K2Node_CallFunction_0'];incoming=list(p(old,'execute',I).list_connected_pins());detach(p(old,'execute',I))
 travel=ed.add_call_function_node('/Script/Engine.KismetSystemLibrary:ExecuteConsoleCommand');travel.rename('OsirisLifecycleHostTravel');val(p(travel,'Command',I),'ServerTravel /Game/Lobby/Lvl_Lobby?listen')
 for source in incoming:link(source,p(travel,'execute',I))
 cleanup(g,ed,nodes['K2Node_ComponentBoundEvent_0'])
 # Trace the exact requested code and each advertised code.
 def log_after(pin,value,prefix,name):
  following=list(pin.list_connected_pins());detach(pin)
  concat=ed.add_call_function_node('/Script/Engine.KismetStringLibrary:Concat_StrStr');val(p(concat,'A',I),prefix);link(value,p(concat,'B',I))
  log=ed.add_call_function_node('/Script/Engine.KismetSystemLibrary:PrintString');log.rename('OsirisLifecycle'+name);link(p(concat,'ReturnValue',O),p(log,'InString',I));val(p(log,'bPrintToScreen',I),'false');link(pin,p(log,'execute',I))
  for dest in following:link(p(log,'then',O),dest)
 code=ed.add_get_member_variable_node('RoomCodeString');log_after(p(nodes['OsirisSessionFeedbackCaptureCode'],'then',O),p(code,'RoomCodeString',O),'OSIRIS_REQUEST_CODE=','RequestLog')
 log_after(p(nodes['K2Node_CallFunction_9'],'Found',O),p(nodes['K2Node_CallFunction_9'],'SettingValue',O),'OSIRIS_FOUND_CODE=','ResultLog')
 # Log number of results to distinguish discovery failure from code mismatch.
 length=ed.add_call_function_node('/Script/Engine.KismetArrayLibrary:Array_Length');link(p(nodes['K2Node_AsyncAction_1'],'Results',O),p(length,'TargetArray',I))
 tostring=ed.add_call_function_node('/Script/Engine.KismetStringLibrary:Conv_IntToString');link(p(length,'ReturnValue',O),p(tostring,'InInt',I))
 log_after(p(nodes['K2Node_AsyncAction_1'],'OnSuccess',O),p(tostring,'ReturnValue',O),'OSIRIS_RESULT_COUNT=','CountLog')
 B.compile_blueprint(bp);assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
bp,g,ed=setup('/Game/Lobby/WBP_Lobby')
entry=next(n for n in B.find_nodes(g) if isinstance(n,u.K2Node_ComponentBoundEvent) and 'btn_exit' in str(n.get_node_title()).replace(' ','').lower())
cleanup(g,ed,entry);B.compile_blueprint(bp);assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('OSIRIS_LIFECYCLE_SAVED')
