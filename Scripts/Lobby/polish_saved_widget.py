"""Small graph edits on the existing WBP; keep its working roster/Ready logic."""
import unreal as u, pathlib, json
from editor_toolset.toolsets.blueprint import BlueprintTools as B
bp=u.load_asset('/Game/Lobby/WBP_Lobby')
I=u.EdGraphPinDirection.EGPD_INPUT;O=u.EdGraphPinDirection.EGPD_OUTPUT
def pin(node,name,d):return next(p for p in B._list_pins(node,d) if str(p.get_pin_name())==name)
def connect(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
for n in B.find_nodes(B.get_graph(bp,'EventGraph')):
    if str(n.get_node_title()).replace(' ','').lower().startswith('openlevel'):
        B.set_pin_value(B._pin_to_id(pin(n,'LevelName',I)),'LvlMenu')
# Opening the lobby directly has no generated join code. Say LOCAL instead of
# showing an empty field; real hosted room codes keep their existing value.
event=B.get_graph(bp,'EventGraph');editor=u.BlueprintGraphEditor.get_graph_editor(event)
if not any(n.get_name()=='OsirisOfflineCode' for n in B.find_nodes(event)):
    for n in list(B.find_nodes(event)):
        if str(n.get_node_title()).replace(' ','') not in ['SetText(Text)','SetText']:continue
        target=pin(n,'self',I).list_connected_pins()
        title=str(target[0].get_owning_node().get_node_title()).replace(' ','').replace('_','').lower() if target else ''
        if title!='gettxtroomcode':continue
        getter=editor.add_call_function_node('/Script/UMG.TextBlock:GetText')
        connect(target[0],pin(getter,'self',I))
        empty=editor.add_call_function_node('/Script/Engine.KismetTextLibrary:TextIsEmpty')
        connect(pin(getter,'ReturnValue',O),pin(empty,'InText',I))
        branch=editor.add_branch_node();branch.rename('OsirisOfflineCode')
        connect(pin(empty,'ReturnValue',O),pin(branch,'Condition',I))
        local=editor.add_call_function_node('/Script/UMG.TextBlock:SetText')
        connect(target[0],pin(local,'self',I));B.set_pin_value(B._pin_to_id(pin(local,'InText',I)),'LOCAL')
        following=list(pin(n,'then',O).list_connected_pins())
        for p in following:B.break_pins(B._pin_to_id(pin(n,'then',O)),B._pin_to_id(p))
        connect(pin(n,'then',O),pin(branch,'execute',I));connect(pin(branch,'then',O),pin(local,'execute',I))
        for p in following:
            connect(pin(local,'then',O),p);connect(pin(branch,'else',O),p)
        break
g=B.get_graph(bp,'RefreshLobbyPresentation');ed=u.BlueprintGraphEditor.get_graph_editor(g)
existing={n.get_name() for n in B.find_nodes(g)}
for n in list(B.find_nodes(g)):
    if str(n.get_node_title()).replace(' ','') not in ['SetText(Text)','SetText']:continue
    try:
        target=pin(n,'self',I).list_connected_pins()
        title=str(target[0].get_owning_node().get_node_title()).replace(' ','') if target else ''
        if not title.startswith('GetTXT_CrewName'):continue
        index=int(title[-1]);is_empty='EMPLACEMENT LIBRE' in B.get_pin_value(B._pin_to_id(pin(n,'InText',I)))
        name='OsirisAvatarVisibility'+str(index)+('Empty' if is_empty else 'Occupied')
        if name in existing:continue
        setter=ed.add_call_function_node('/Script/UMG.Widget:SetVisibility');setter.rename(name);existing.add(name)
        getter=ed.add_get_member_variable_node('OsirisCrewAvatar'+str(index))
        connect(pin(getter,'OsirisCrewAvatar'+str(index),O),pin(setter,'self',I))
        B.set_pin_value(B._pin_to_id(pin(setter,'InVisibility',I)),'Hidden' if is_empty else 'HitTestInvisible')
        following=list(pin(n,'then',O).list_connected_pins())
        for p in following:B.break_pins(B._pin_to_id(pin(n,'then',O)),B._pin_to_id(p))
        connect(pin(n,'then',O),pin(setter,'execute',I))
        for p in following:connect(pin(setter,'then',O),p)
    except StopIteration:
        raise RuntimeError('Unexpected roster node: '+n.get_name())
B.compile_blueprint(bp)
errors=[n.get_name() for gr in B.list_graphs(bp) for n in u.BlueprintGraphEditor.get_graph_editor(gr).list_nodes_with_errors()]
assert not errors,errors
assert u.EditorAssetLibrary.save_loaded_asset(bp)
(pathlib.Path(u.Paths.project_dir())/'Saved/LobbyUI/widget_polish.json').write_text(json.dumps({'compile_errors':errors},indent=2))
