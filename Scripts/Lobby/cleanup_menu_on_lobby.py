"""Remove menu widgets that survive seamless travel before showing the lobby."""
import unreal as u,pathlib,shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir()).resolve();out=root/'Saved/NetworkDiagnosis';f=root/'Content/Lobby/WBP_Lobby.uasset';backup=out/'WBP_Lobby.before-menu-cleanup.uasset'
if not backup.exists():shutil.copy2(f,backup)
bp=u.load_asset('/Game/Lobby/WBP_Lobby');g=B.get_graph(bp,'EventGraph');ed=u.BlueprintGraphEditor.get_graph_editor(g)
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT
def p(n,name,d):return next(x for x in B._list_pins(n,d) if str(x.get_pin_name())==name)
def link(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
entry=next(n for n in B.find_nodes(g) if isinstance(n,u.K2Node_Event) and str(n.get_node_title()).replace(' ','')=='EventConstruct')
start=p(entry,'then',O);following=list(start.list_connected_pins())
for dest in following:B.break_pins(B._pin_to_id(start),B._pin_to_id(dest))
for path in ['/Game/WBP_MenuPrincipal.WBP_MenuPrincipal_C','/Game/WBP_MultiplayerMenu.WBP_MultiplayerMenu_C']:
 find=ed.add_call_function_node('/Script/UMG.WidgetBlueprintLibrary:GetAllWidgetsOfClass');B.set_pin_value(B._pin_to_id(p(find,'WidgetClass',I)),path);B.set_pin_value(B._pin_to_id(p(find,'TopLevelOnly',I)),'false');link(start,p(find,'execute',I))
 loop=ed.add_macro_node('/Engine/EditorBlueprintResources/StandardMacros.StandardMacros:ForEachLoop');link(p(find,'then',O),p(loop,'Exec',I));link(p(find,'FoundWidgets',O),p(loop,'Array',I))
 remove=ed.add_call_function_node('/Script/UMG.Widget:RemoveFromParent');link(p(loop,'Array Element',O),p(remove,'self',I));link(p(loop,'LoopBody',O),p(remove,'execute',I));start=p(loop,'Completed',O)
for dest in following:link(start,dest)
B.compile_blueprint(bp);assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('OSIRIS_LOBBY_MENU_CLEANUP_SAVED')
