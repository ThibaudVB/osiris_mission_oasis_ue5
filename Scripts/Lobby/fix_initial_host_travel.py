"""Start a listen driver on initial hosting; preserve it for subsequent travel."""
import unreal as u,pathlib,shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir()).resolve();out=root/'Saved/NetworkDiagnosis';file=root/'Content/WBP_MultiplayerMenu.uasset';backup=out/'WBP_MultiplayerMenu.before-initial-host.uasset'
if not backup.exists():shutil.copy2(file,backup)
bp=u.load_asset('/Game/WBP_MultiplayerMenu');g=B.get_graph(bp,'EventGraph');ed=u.BlueprintGraphEditor.get_graph_editor(g);nodes={n.get_name():n for n in B.find_nodes(g)}
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT
def p(n,name,d):return next(x for x in B._list_pins(n,d) if str(x.get_pin_name())==name)
def link(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
travel=nodes['OsirisLifecycleHostTravel'];entry=p(travel,'execute',I);sources=list(entry.list_connected_pins())
for s in sources:B.break_pins(B._pin_to_id(s),B._pin_to_id(entry))
standalone=ed.add_call_function_node('/Script/Engine.KismetSystemLibrary:IsStandalone');branch=ed.add_branch_node();branch.rename('OsirisInitialHostTravel');link(p(standalone,'ReturnValue',O),p(branch,'Condition',I))
for s in sources:link(s,p(branch,'execute',I))
link(p(branch,'then',O),p(nodes['K2Node_CallFunction_0'],'execute',I));link(p(branch,'else',O),entry)
B.compile_blueprint(bp);assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('OSIRIS_INITIAL_HOST_FIXED')
