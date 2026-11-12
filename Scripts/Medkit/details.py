import unreal, pathlib, json, sys
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=pathlib.Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0,str(root/'Scripts/Characters'))
from metahuman_playable import components
unreal.InternationalizationLibrary.set_current_language('en')
r={}
for path in ['/Game/BP_Pickup','/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter','/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController']:
 bp=unreal.load_asset(path);cdo=unreal.get_default_object(bp.generated_class())
 data={'components':{},'nodes':{},'replication':{},'replicates':str(cdo.get_editor_property('replicates'))}
 for name,(h,o) in components(bp).items():
  vals={'class':o.get_class().get_name()}
  for prop in ['static_mesh','relative_location','relative_rotation','relative_scale3d','sphere_radius','box_extent']:
   try:vals[prop]=str(o.get_editor_property(prop))
   except:pass
  data['components'][name]=vals
 for v in ['ItemType','HasMedKit','SecondSlotItem','bPickedUp']:
  try:data['replication'][v]=str(B.get_variable_replication(bp,v))
  except:pass
 for g in B.list_graphs(bp):
  for n in unreal.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes():
   title=str(n.get_node_title())
   if any(k in title for k in [' E','Escape','Interact','Set with Notify Second','Destroy','Med','InputKey']) or title in ['E','Échap']:
    data['nodes'][g.get_name()+'/'+n.get_name()]={'title':title,'pins':[{'name':str(p.get_pin_name()),'links':[str(q.get_owning_node().get_node_title())+':'+str(q.get_pin_name()) for q in p.list_connected_pins()]} for d in [unreal.EdGraphPinDirection.EGPD_INPUT,unreal.EdGraphPinDirection.EGPD_OUTPUT] for p in B._list_pins(n,d)]}
 r[path]=data
(root/'Saved/Medkit/details.json').write_text(json.dumps(r,indent=2),encoding='utf8')
