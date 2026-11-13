"""Match pawn positions to the roster instead of choosing a random PlayerStart."""
import unreal, pathlib, re
from editor_toolset.toolsets.blueprint import BlueprintTools as B
bp=unreal.load_asset('/Game/Lobby/BP_LobbyGameMode')
name='ArrangeLobbyCrew'
if not any(g.get_name()==name for g in B.list_graphs(bp)):B.add_function_graph(bp,name)
g=B.get_graph(bp,name)
code='''(fn ArrangeLobbyCrew ()
  (bind players (Class|GameStateBase|GetPlayerArray (Game|GetGameState)))
  (for i (range (Utilities|Array|Length players))
    (bind pawn (PlayerState|GetPawn (Utilities|Array|Get(acopy) players i)))
    (Utilities|IsValid pawn
      (:"Is Valid"
        (Transformation|SetActorLocation :self pawn
          :NewLocation (Math|Vector|MakeVector :X 0 :Y (- 55 (* i 95)) :Z 94)
          :bSweep false :bTeleport true)
        (for widget (Actor|GetComponentsByClass :self pawn :ComponentClass "/Script/UMG.WidgetComponent")
          (bind plate (Utilities|Casting|CastToWidgetComponent widget))
          (Rendering|SetVisibility :self plate :bNewVisibility false :bPropagateToChildren true))))))'''
# Resolve categories against this installed engine rather than relying on display labels.
for short in ['SetActorLocation','GetComponentsByClass','SetVisibility']:
    candidates=[t for t in B.find_node_types(g,short) if t.endswith('|'+short)]
    (pathlib.Path(unreal.Paths.project_dir())/'Saved/LobbyUI'/('crew_nodes_'+short+'.txt')).write_text('\n'.join(candidates))
B.write_graph_dsl(g,code)
B.compile_blueprint(bp)
# Insert after RestartPlayer in the original server-side OnPostLogin chain.
event=B.get_graph(bp,'EventGraph');ed=unreal.BlueprintGraphEditor.get_graph_editor(event)
if not any(n.get_name()=='OsirisArrangeCrew' for n in B.find_nodes(event)):
    restart=next(n for n in B.find_nodes(event) if str(n.get_node_title())=='RestartPlayer' and any(str(p.get_pin_name())=='execute' and p.list_connected_pins() for p in B._list_pins(n,unreal.EdGraphPinDirection.EGPD_INPUT)))
    node=B.create_node(event,'CallFunction|ArrangeLobbyCrew',unreal.IntPoint(900,200));node.rename('OsirisArrangeCrew')
    def pin(n,name,d):return next(p for p in B._list_pins(n,d) if str(p.get_pin_name())==name)
    O=unreal.EdGraphPinDirection.EGPD_OUTPUT;I=unreal.EdGraphPinDirection.EGPD_INPUT
    out=pin(restart,'then',O);following=list(out.list_connected_pins())
    for p in following:B.break_pins(B._pin_to_id(out),B._pin_to_id(p))
    B.connect_pins(B._pin_to_id(out),B._pin_to_id(pin(node,'execute',I)))
    for p in following:B.connect_pins(B._pin_to_id(pin(node,'then',O)),B._pin_to_id(p))
B.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
