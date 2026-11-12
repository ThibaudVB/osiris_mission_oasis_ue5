"""Install flashlight assets, right-arm animation layers and inherited replicated equipment."""
import unreal,pathlib,shutil,json,uuid,sys
from editor_toolset.toolsets.blueprint import BlueprintTools as B
from editor_toolset.toolsets.static_mesh import StaticMeshTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Flashlight'
FOLDER='/Game/Characters/Player/Equipment/Flashlight'
sys.path.insert(0,str(ROOT/'Scripts/Flashlight'))
PLAYER='/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter'
MANNY='/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed'
META='/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/ABP_Unarmed_Meta'
SOURCE_POSE='/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS'
SOURCE_MESH='/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'
TARGET_MESH='/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Body/SKM_Thibaud_BodyMesh'
I=unreal.EdGraphPinDirection.EGPD_INPUT;O=unreal.EdGraphPinDirection.EGPD_OUTPUT

def backup(path):
    src=ROOT/'Content'/(path.removeprefix('/Game/')+'.uasset')
    dst=OUT/'BackupBeforeFlashlight'/src.relative_to(ROOT)
    if src.exists() and not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)

def pin(node,name,d):
    pins=B._list_pins(node,d)
    found=next((p for p in pins if str(p.get_pin_name()).replace(' ','').lower()==name.replace(' ','').lower()),None)
    if found is None:raise RuntimeError(f'{node.get_node_title()}: missing {name}; available {[str(p.get_pin_name()) for p in pins]}')
    return found

def connect(a,an,b,bn):B.connect_pins(B._pin_to_id(pin(a,an,O)),B._pin_to_id(pin(b,bn,I)))
def check(bp):
    B.compile_blueprint(bp)
    errors=[str(n.get_node_title()) for g in B.list_graphs(bp) for n in unreal.BlueprintGraphEditor.get_graph_editor(g).list_nodes_with_errors()]
    if errors:raise RuntimeError(str(errors))

def material(name,color,metallic,roughness,emission=0):
    path=FOLDER+'/M_Flashlight_'+name
    if unreal.EditorAssetLibrary.does_asset_exist(path):return unreal.load_asset(path)
    m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(path.rsplit('/',1)[1],FOLDER,unreal.Material,unreal.MaterialFactoryNew())
    lib=unreal.MaterialEditingLibrary
    c=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-400,0);c.set_editor_property('constant',unreal.LinearColor(*color,1))
    lib.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
    for value,prop,y in [(metallic,unreal.MaterialProperty.MP_METALLIC,120),(roughness,unreal.MaterialProperty.MP_ROUGHNESS,220)]:
        e=lib.create_material_expression(m,unreal.MaterialExpressionConstant,-400,y);e.set_editor_property('r',value);lib.connect_material_property(e,'',prop)
    if emission:
        e=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-400,320);e.set_editor_property('constant',unreal.LinearColor(*(v*emission for v in color),1));lib.connect_material_property(e,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m);return m

def create_mesh():
    if (ROOT/'SourceAssets/Flashlight/Supplied/SM_HorrorFlashlight.obj').exists():
        from supplied_model_unreal import import_mesh
        return import_mesh()
    path=FOLDER+'/SM_OsirisFlashlight'
    if unreal.EditorAssetLibrary.does_asset_exist(path):mesh=unreal.load_asset(path)
    else:mesh=StaticMeshTools.import_file(FOLDER,'SM_OsirisFlashlight',str(ROOT/'SourceAssets/Flashlight/SM_OsirisFlashlight.obj'))[0]
    if len(mesh.get_editor_property('static_materials'))<5:
        task=unreal.AssetImportTask();task.set_editor_properties({'filename':str(ROOT/'SourceAssets/Flashlight/SM_OsirisFlashlight.obj'),'destination_path':FOLDER,'destination_name':'SM_OsirisFlashlight','automated':True,'replace_existing':True,'replace_existing_settings':True,'save':True})
        options=unreal.FbxImportUI();options.set_editor_properties({'automated_import_should_detect_type':False,'import_mesh':True,'import_as_skeletal':False,'mesh_type_to_import':unreal.FBXImportType.FBXIT_STATIC_MESH,'import_materials':False,'import_textures':False,'import_animations':False})
        options.static_mesh_import_data.combine_meshes=True;task.options=options;task.factory=unreal.FbxFactory()
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);mesh=unreal.load_asset(path)
    mats={'Body':material('Body',(.045,.065,.07),.75,.32),'Grip':material('Grip',(.012,.016,.018),.05,.8),'Trim':material('Trim',(.4,.45,.48),.9,.22),'Lens':material('Lens',(.6,.85,1),.1,.1,.7),'Button':material('Button',(.12,.3,.5),.3,.35)}
    slots=[]
    for i,slot in enumerate(mesh.get_editor_property('static_materials')):
        name=str(slot.material_slot_name);slots.append(name)
        mesh.set_material(i,mats.get(name,mats['Body']))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    (OUT/'mesh.json').write_text(json.dumps({'path':path,'materials':slots,'bounds':str(mesh.get_bounds())},indent=2));return mesh

def retarget_pose():
    path=FOLDER+'/Animations/MH_MF_Pistol_Idle_ADS'
    if unreal.EditorAssetLibrary.does_asset_exist(path):return unreal.load_asset(path)
    tools=unreal.AssetToolsHelpers.get_asset_tools();rigs=[]
    for name,meshpath in [('IK_Flashlight_Manny',SOURCE_MESH),('IK_Flashlight_MetaHuman',TARGET_MESH)]:
        p=FOLDER+'/'+name
        rig=unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else tools.create_asset(name,FOLDER,unreal.IKRigDefinition,unreal.IKRigDefinitionFactory())
        c=unreal.IKRigController.get_controller(rig);assert c.set_skeletal_mesh(unreal.load_asset(meshpath))
        assert c.apply_auto_generated_retarget_definition(),name
        c.apply_auto_fbik();unreal.EditorAssetLibrary.save_loaded_asset(rig);rigs.append(rig)
    p=FOLDER+'/RTG_Flashlight_Manny_MetaHuman'
    rtg=unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else tools.create_asset('RTG_Flashlight_Manny_MetaHuman',FOLDER,unreal.IKRetargeter,unreal.IKRetargetFactory())
    c=unreal.IKRetargeterController.get_controller(rtg)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE,rigs[0]);c.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET,rigs[1])
    c.add_default_ops();c.auto_map_chains(unreal.AutoMapChainType.EXACT,True);c.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
    unreal.EditorAssetLibrary.save_loaded_asset(rtg)
    inputs=unreal.IKRetargetBatchOperationInputs()
    inputs.set_editor_properties({'assets_to_retarget':[unreal.EditorAssetLibrary.find_asset_data(SOURCE_POSE)],'source_mesh':unreal.load_asset(SOURCE_MESH),'target_mesh':unreal.load_asset(TARGET_MESH),'ik_retarget_asset':rtg,'target_path':FOLDER+'/Animations','prefix':'MH_','include_referenced_assets':False})
    results=unreal.IKRetargetBatchOperation.run_batch_retarget(inputs)
    assert results,'Retarget produced no pose'
    pose=unreal.load_asset(path);assert pose,path
    unreal.EditorAssetLibrary.save_loaded_asset(pose);return pose

def arm_layer(path,pose,prefix='OsirisFlashlight',alpha_name='FlashlightGripAlpha',branch_bones=None,mesh_space=True):
    backup(path);bp=unreal.load_asset(path)
    if B.get_parent(bp)!=unreal.OsirisFlashlightAnimInstance.static_class():B.set_parent(bp,unreal.OsirisFlashlightAnimInstance.static_class())
    g=B.get_graph(bp,'AnimGraph');ed=unreal.BlueprintGraphEditor.get_graph_editor(g)
    existing=[n for n in ed.list_all_nodes() if n.get_name()==prefix+'Grip' and pin(n,'Pose',O).list_connected_pins()]
    if existing:
        player=next(n for n in ed.list_all_nodes() if n.get_name()==prefix+'Pose')
        config=player.get_editor_property('node');config.set_editor_property('sequence',pose);player.set_editor_property('node',config)
        check(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp);return
    obsolete=[n for n in ed.list_all_nodes() if (isinstance(n,unreal.AnimGraphNode_LayeredBoneBlend) and not pin(n,'Pose',O).list_connected_pins()) or n.get_name() in [prefix+'Pose',prefix+'Alpha']]
    for n in obsolete:n.rename('DiscardedFlashlight_'+uuid.uuid4().hex)
    ed.remove_nodes(obsolete)
    root=next(n for n in ed.list_all_nodes() if isinstance(n,unreal.AnimGraphNode_Root))
    result=pin(root,'Result',I);previous=list(result.list_connected_pins());assert len(previous)==1
    blend=B.create_node(g,'Animation|Blends|Layeredblendperbone',unreal.IntPoint(1600,0))
    blend.rename(prefix+'Grip')
    config=blend.get_editor_property('node')
    branches=[]
    for bone in branch_bones or ['clavicle_r']:
        branch=unreal.BranchFilter();branch.set_editor_properties({'bone_name':bone,'blend_depth':1});branches.append(branch)
    layer=unreal.InputBlendPose();layer.set_editor_property('branch_filters',branches)
    config.set_editor_property('layer_setup',[layer])
    config.set_editor_property('mesh_space_rotation_blend',mesh_space);blend.set_editor_property('node',config)
    player=B.create_node(g,'Animation|Sequences|SequencePlayer',unreal.IntPoint(1200,300))
    player.rename(prefix+'Pose')
    p=player.get_editor_property('node');p.set_editor_property('sequence',pose);p.set_editor_property('loop_animation',True);player.set_editor_property('node',p)
    alpha=ed.add_get_member_variable_node(alpha_name,'/Script/osiris_mission_oasis.OsirisFlashlightAnimInstance');alpha.rename(prefix+'Alpha');alpha.set_node_pos(unreal.IntPoint(1200,500))
    B.break_pins(B._pin_to_id(previous[0]),B._pin_to_id(result))
    B.connect_pins(B._pin_to_id(previous[0]),B._pin_to_id(pin(blend,'BasePose',I)))
    connect(player,'Pose',blend,'BlendPoses_0');connect(alpha,alpha_name,blend,'BlendWeights_0');connect(blend,'Pose',root,'Result')
    root.set_node_pos(unreal.IntPoint(2000,0));check(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)

def install_component(mesh):
    backup(PLAYER);bp=unreal.load_asset(PLAYER);ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles=ss.k2_gather_subobject_data_for_blueprint(bp);obj=None
    for h in handles:
        data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
        candidate=unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data,bp)
        if isinstance(candidate,unreal.OsirisFlashlightComponent):obj=candidate;break
    if obj is None:
        params=unreal.AddNewSubobjectParams(parent_handle=handles[0],new_class=unreal.OsirisFlashlightComponent.static_class(),blueprint_context=bp)
        handle,reason=ss.add_new_subobject(params);assert not str(reason),str(reason)
        ss.rename_subobject(handle,'FlashlightEquipment')
        data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
        obj=unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data,bp)
    obj.set_editor_property('flashlight_mesh',mesh);obj.set_editor_property('start_equipped',True)
    check(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)
    for path in ['/Game/Characters/Player/Playable/BP_OsirisMetaHumanBase','/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud']:
        backup(path);child=unreal.load_asset(path);check(child);unreal.EditorAssetLibrary.save_loaded_asset(child)

def install():
    mesh=create_mesh();pose=retarget_pose()
    from grip_pose import create_pose, create_owner_pose
    manny_grip=create_pose(unreal.load_asset(SOURCE_POSE),'A_FlashlightGrip_Manny')
    meta_grip=create_pose(pose,'A_FlashlightGrip_MetaHuman')
    arm_layer(MANNY,manny_grip);arm_layer(META,meta_grip)
    arm_layer(MANNY,create_owner_pose(manny_grip,'A_FlashlightGrip_Manny_Owner'),'OsirisFlashlightOwner','FlashlightOwnerGripAlpha')
    arm_layer(META,create_owner_pose(meta_grip,'A_FlashlightGrip_MetaHuman_Owner'),'OsirisFlashlightOwner','FlashlightOwnerGripAlpha')
    from owner_view import install_view_offset
    install_view_offset(MANNY);install_view_offset(META)
    arm_layer('/Game/FirstPerson/Anims/ABP_FP_Copy',manny_grip,'OsirisFlashlightFingers','FlashlightGripAlpha',[f+'_01_r' for f in ['index','middle','ring','pinky','thumb']],False)
    install_view_offset('/Game/FirstPerson/Anims/ABP_FP_Copy',(8,30,-5))
    install_component(mesh)
    (OUT/'installed.txt').write_text('Flashlight grip installed')

if __name__=='__main__':
    import toolset_registry
    with toolset_registry.tool_raising_exceptions():install()
