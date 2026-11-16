"""Use the Advanced Sessions search, including deterministic local PIE discovery."""
import unreal as u,pathlib,shutil
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(u.Paths.project_dir()).resolve();out=root/'Saved/NetworkDiagnosis';f=root/'Content/WBP_MultiplayerMenu.uasset';backup=out/'WBP_MultiplayerMenu.before-local-search.uasset'
if not backup.exists():shutil.copy2(f,backup)
bp=u.load_asset('/Game/WBP_MultiplayerMenu');g=B.get_graph(bp,'EventGraph')
old=next(n for n in B.find_nodes(g) if n.get_name()=='K2Node_AsyncAction_1')
choices=B.find_node_types(g,'FindSessionsAdvanced');assert len(choices)==1,choices
new=B.create_node(g,choices[0],u.IntPoint());new.rename('OsirisFindSessionsAdvanced')
for pin in old.list_all_pins():
 matches=[p for p in new.list_all_pins() if p.get_pin_name()==pin.get_pin_name() and p.get_pin_direction()==pin.get_pin_direction()]
 connections=list(pin.list_connected_pins())
 if not connections:continue
 assert len(matches)==1,(pin.get_pin_name(),[str(p.get_pin_name()) for p in new.list_all_pins()])
 replacement=matches[0]
 for other in connections:
  B.break_pins(B._pin_to_id(pin),B._pin_to_id(other))
  if pin.get_pin_direction()==u.EdGraphPinDirection.EGPD_OUTPUT:B.connect_pins(B._pin_to_id(replacement),B._pin_to_id(other))
  else:B.connect_pins(B._pin_to_id(other),B._pin_to_id(replacement))
for name,v in [('MaxResults','100'),('bUseLAN','true'),('ServerTypeToSearch','AllServers')]:
 pin=next(p for p in new.list_all_pins() if str(p.get_pin_name())==name);B.set_pin_value(B._pin_to_id(pin),v)
B.delete_node(old);B.compile_blueprint(bp);assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
u.log('OSIRIS_LOCAL_SEARCH_MENU_SAVED')
