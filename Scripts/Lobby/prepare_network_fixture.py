"""Defer test RPCs to game tick, outside Python's editor execution guard."""
import unreal as u
from editor_toolset.toolsets.blueprint import BlueprintTools as B
path='/Game/Developers/OsirisLobbyTests/BP_DeferredLobbyActions'
controller=u.EditorAssetLibrary.load_blueprint_class('/Game/Lobby/BP_LobbyPlayerController')
bp=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else B.create(path.rsplit('/',1)[0],path.rsplit('/',1)[1],u.Actor.static_class())
g=B.get_graph(bp,'EventGraph');ed=u.BlueprintGraphEditor.get_graph_editor(g)
entry=next((n for n in B.find_nodes(g) if 'BeginPlay' in str(n.get_node_title())),None)
if entry is None:entry=B.create_node(g,'AddEvent|EventBeginPlay',u.IntPoint())
for n in list(B.find_nodes(g)):
    if n!=entry:B.delete_node(n)
variables=str(B.list_variables(bp))
if 'Controller' in variables:B.remove_variable(bp,'Controller')
B.add_object_variable(bp,'Controller',controller)
if 'ReadyStatus' not in variables:B.add_variable(bp,'ReadyStatus','bool')
B.set_variable_instance_editable(bp,'Controller',True);B.set_variable_instance_editable(bp,'ReadyStatus',True)
B.compile_blueprint(bp)
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT
def pin(n,name,d):return next(p for p in B._list_pins(n,d) if str(p.get_pin_name())==name)
def connect(a,namea,b,nameb):B.connect_pins(B._pin_to_id(pin(a,namea,O)),B._pin_to_id(pin(b,nameb,I)))
delay=ed.add_call_function_node('/Script/Engine.KismetSystemLibrary:Delay');B.set_pin_value(B._pin_to_id(pin(delay,'Duration',I)),'.1')
rpc=ed.add_call_function_node(controller.get_path_name()+':Server_SetReadyStatus')
owner=ed.add_get_member_variable_node('Controller');ready=ed.add_get_member_variable_node('ReadyStatus')
connect(owner,'Controller',rpc,'self');connect(ready,'ReadyStatus',rpc,'NewStatus')
end=ed.add_call_function_node('/Script/Engine.KismetSystemLibrary:Delay');B.set_pin_value(B._pin_to_id(pin(end,'Duration',I)),'1.0')
destroy=ed.add_call_function_node('/Script/Engine.Actor:K2_DestroyActor')
connect(entry,'then',delay,'execute');connect(delay,'then',rpc,'execute');connect(rpc,'then',end,'execute');connect(end,'then',destroy,'execute')
B.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
