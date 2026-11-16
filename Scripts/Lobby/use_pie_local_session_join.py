"""Use the actual local listen endpoint when joining another PIE world."""
import unreal as u,pathlib,shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir()).resolve();out=root/'Saved/NetworkDiagnosis';f=root/'Content/WBP_MultiplayerMenu.uasset';backup=out/'WBP_MultiplayerMenu.before-local-join.uasset'
if not backup.exists():shutil.copy2(f,backup)
bp=u.load_asset('/Game/WBP_MultiplayerMenu');g=B.get_graph(bp,'EventGraph');ed=u.BlueprintGraphEditor.get_graph_editor(g);nodes={n.get_name():n for n in B.find_nodes(g)}
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT
def p(n,name,d):return next(x for x in B._list_pins(n,d) if str(x.get_pin_name())==name)
def link(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
join=nodes['K2Node_AsyncAction_2'];local=ed.add_call_function_node('/Script/AdvancedSessions.AdvancedSessionsLibrary:TryJoinLocalPIESession');local.rename('OsirisJoinLocalPIESession')
for old,new in [('PlayerController','PlayerController'),('SearchResult','SessionResult')]:
 for source in p(join,old,I).list_connected_pins():link(source,p(local,new,I))
entry=p(join,'execute',I)
for source in list(entry.list_connected_pins()):B.break_pins(B._pin_to_id(source),B._pin_to_id(entry));link(source,p(local,'execute',I))
branch=ed.add_branch_node();link(p(local,'ReturnValue',O),p(branch,'Condition',I));link(p(local,'then',O),p(branch,'execute',I));link(p(branch,'else',O),entry)
for target in p(join,'OnSuccess',O).list_connected_pins():link(p(branch,'then',O),target)
B.compile_blueprint(bp);assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('OSIRIS_LOCAL_JOIN_MENU_SAVED')
