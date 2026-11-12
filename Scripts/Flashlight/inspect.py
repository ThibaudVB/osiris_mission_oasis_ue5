import unreal,json,pathlib
from editor_toolset.toolsets.blueprint import BlueprintTools as B
out=pathlib.Path(unreal.Paths.project_saved_dir())/'Flashlight'
rows={}
paths=['/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter','/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController','/Game/BP_Pickup','/Game/HUD/WBP_HUD','/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed','/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/ABP_Unarmed_Meta']
for path in paths:
    bp=unreal.load_asset(path)
    r={'parent':str(B.get_parent(bp)),'variables':str(B.list_variables(bp)),'graphs':{g.get_name():B.read_graph_dsl(g) for g in B.list_graphs(bp)}}
    if isinstance(bp,unreal.AnimBlueprint):
        g=B.get_graph(bp,'AnimGraph');r['node_types']={q:list(B.find_node_types(g,q)) for q in ['Layered','SequencePlayer','PosebyName']}
        r['nodes']=[{'name':n.get_name(),'title':str(n.get_node_title()),'class':n.get_class().get_name(),'pins':[{'name':str(p.get_pin_name()),'links':[c.get_owning_node().get_name() for c in p.list_connected_pins()]} for d in [unreal.EdGraphPinDirection.EGPD_INPUT,unreal.EdGraphPinDirection.EGPD_OUTPUT] for p in B._list_pins(n,d)]} for n in B.find_nodes(g)]
    rows[path]=r
api={}
for cls,names in [(unreal.IKRigController,['get_controller','set_skeletal_mesh','apply_auto_generated_retarget_definition']),(unreal.IKRetargeterController,['get_controller','set_ik_rig','add_default_ops','auto_align_all_bones','auto_map_chains']),(unreal.IKRetargetBatchOperation,['run_batch_retarget']),(unreal.SubobjectDataSubsystem,['add_new_subobject'])]:
    api[cls.__name__]={name:str(getattr(cls,name).__doc__) for name in names if hasattr(cls,name)}
api['layer_struct']=str(unreal.AnimNode_LayeredBoneBlend.__doc__)
api['branch_filter']=str(unreal.BranchFilter.__doc__)
api['layer_setup']=str(unreal.InputBlendPose.__doc__)
rows['api']=api
(out/'inspection.json').write_text(json.dumps(rows,indent=2))
