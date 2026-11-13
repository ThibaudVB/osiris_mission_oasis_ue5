"""Import the supplied case and connect it to the existing Medkit inventory."""
import unreal, pathlib, sys, json, shutil, math
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/Medkit'
sys.path.insert(0,str(ROOT/'Scripts/Flashlight'));sys.path.insert(0,str(ROOT/'Scripts/Characters'))
from install import pin,connect,check,arm_layer
from metahuman_playable import components
from fix_human_flashlight import human_options
from grip_pose import between,mul
from editor_toolset.toolsets.blueprint import BlueprintTools as B
from editor_toolset.toolsets.static_mesh import StaticMeshTools
from editor_toolset.toolsets.object import ObjectTools
FOLDER='/Game/Items/Medkit';SOURCE=ROOT/'SourceAssets/Medkit'
I=unreal.EdGraphPinDirection.EGPD_INPUT;O=unreal.EdGraphPinDirection.EGPD_OUTPUT
def backup(path):
 src=ROOT/'Content'/(path.removeprefix('/Game/')+'.uasset');dst=OUT/'Backup'/src.relative_to(ROOT)
 if src.exists() and not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def value(n,p,v):B.set_pin_value(B._pin_to_id(pin(n,p,I)),str(v))
def call(g,name):return unreal.BlueprintGraphEditor.get_graph_editor(g).add_call_function_node(name)
def import_model():
 textures=[]
 for name in ['BaseColor','SpecularGlossiness']:
  path=FOLDER+'/T_Medkit_'+name
  if not unreal.EditorAssetLibrary.does_asset_exist(path):
   t=unreal.AssetImportTask();t.set_editor_properties({'filename':str(SOURCE/f'T_Medkit_{name}.png'),'destination_path':FOLDER,'destination_name':'T_Medkit_'+name,'automated':True,'save':True})
   unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
  textures.append(unreal.load_asset(path))
 path=FOLDER+'/M_Medkit'
 if unreal.EditorAssetLibrary.does_asset_exist(path):m=unreal.load_asset(path)
 else:
  m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Medkit',FOLDER,unreal.Material,unreal.MaterialFactoryNew());lib=unreal.MaterialEditingLibrary
  nodes=[]
  for i,tex in enumerate(textures):
   n=lib.create_material_expression(m,unreal.MaterialExpressionTextureSample,-600,i*250);n.texture=tex;nodes.append(n)
  lib.connect_material_property(nodes[0],'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
  inv=lib.create_material_expression(m,unreal.MaterialExpressionOneMinus,-250,250)
  assert lib.connect_material_expressions(nodes[1],'A',inv,'')
  assert lib.connect_material_property(inv,'',unreal.MaterialProperty.MP_ROUGHNESS)
  spec=lib.create_material_expression(m,unreal.MaterialExpressionConstant,-250,400);spec.r=.12332176
  lib.connect_material_property(spec,'',unreal.MaterialProperty.MP_SPECULAR)
  lib.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m)
 path=FOLDER+'/SM_Medkit'
 mesh=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else StaticMeshTools.import_file(FOLDER,'SM_Medkit',str(SOURCE/'SM_Medkit.obj'))[0]
 mesh.set_material(0,m);unreal.EditorAssetLibrary.save_loaded_asset(mesh)
 (OUT/'mesh.json').write_text(json.dumps({'bounds':str(mesh.get_bounds()),'mesh':mesh.get_path_name()},indent=2))
 return mesh
def carry_pose(update_graphs=True):
 e=unreal.AnimPoseExtensions;w=unreal.AnimPoseSpaces.WORLD;l=unreal.AnimPoseSpaces.LOCAL
 source=unreal.load_asset('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/MM_Idle')
 path=FOLDER+'/A_MedkitCarry_Thibaud'
 asset=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else unreal.EditorAssetLibrary.duplicate_asset(source.get_path_name(),path)
 pose=e.get_anim_pose_at_time(source,0,human_options())
 for bone,child,direction in [('upperarm_l','lowerarm_l',unreal.Vector(.35,0,-.94)),('lowerarm_l','hand_l',unreal.Vector(.05,.18,-.98))]:
  tr=e.get_bone_pose(pose,bone,w);end=e.get_bone_pose(pose,child,w).translation
  tr.rotation=mul(between(end-tr.translation,direction),tr.rotation);pose=e.set_bone_pose(pose,tr,bone,w)
 # Keep the wrist neutral, then roll the whole forearm so the palm faces inward
 # and the knuckle row runs along the suitcase handle, thumb toward the front.
 hand=e.get_bone_pose(pose,'hand_l',l);hand.rotation=e.get_ref_bone_pose(pose,'hand_l',l).rotation
 pose=e.set_bone_pose(pose,hand,'hand_l',l)
 forearm=e.get_bone_pose(pose,'lowerarm_l',w);hand=e.get_bone_pose(pose,'hand_l',w)
 axis=(hand.translation-forearm.translation).normal()
 across=e.get_bone_pose(pose,'index_01_l',w).translation-e.get_bone_pose(pose,'pinky_01_l',w).translation
 current=(across-axis*across.dot(axis)).normal();forward=unreal.Vector(0,1,0);target=(forward-axis*forward.dot(axis)).normal()
 angle=math.atan2(axis.dot(current.cross(target)),current.dot(target));s=math.sin(angle*.5)
 forearm.rotation=mul(unreal.Quat(axis.x*s,axis.y*s,axis.z*s,math.cos(angle*.5)),forearm.rotation)
 pose=e.set_bone_pose(pose,forearm,'lowerarm_l',w)
 for f in ['index','middle','ring','pinky']:
  for j,angle in [(1,-65),(2,-80),(3,-45)]:
   bone=f'{f}_{j:02d}_l';tr=e.get_bone_pose(pose,bone,l);r=tr.rotation.rotator();r.yaw=angle;tr.rotation=r.quaternion();pose=e.set_bone_pose(pose,tr,bone,l)
 # Oppose the thumb over the index finger instead of leaving the idle thumb raised.
 thumb=e.get_bone_pose(pose,'thumb_01_l',w);child=e.get_bone_pose(pose,'thumb_02_l',w).translation
 target=(e.get_bone_pose(pose,'index_01_l',w).translation+e.get_bone_pose(pose,'index_02_l',w).translation)*.5
 thumb.rotation=mul(between(child-thumb.translation,target-thumb.translation),thumb.rotation)
 pose=e.set_bone_pose(pose,thumb,'thumb_01_l',w)
 for j,angle in [(2,-35),(3,-20)]:
  bone=f'thumb_{j:02d}_l';tr=e.get_bone_pose(pose,bone,l);r=tr.rotation.rotator();r.yaw=angle;tr.rotation=r.quaternion();pose=e.set_bone_pose(pose,tr,bone,l)
 c=asset.get_editor_property('controller')
 for bone in e.get_bone_names(pose):
  tr=e.get_bone_pose(pose,bone,l);ref=e.get_ref_bone_pose(pose,bone,l)
  if not c.set_bone_track_keys(bone,[ref.translation],[tr.rotation],[ref.scale3d],False):
   c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[ref.translation],[tr.rotation],[ref.scale3d],False)
 unreal.EditorAssetLibrary.save_loaded_asset(asset)
 meta='/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/ABP_Unarmed_Meta';backup(meta)
 if update_graphs:arm_layer(meta,asset,'OsirisMedkit','MedkitCarryAlpha',['clavicle_l'],True)
 path=FOLDER+'/A_MedkitCarry_Thibaud_Crouch'
 crouch=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else unreal.EditorAssetLibrary.duplicate_asset(asset.get_path_name(),path)
 hand_rotation=e.get_bone_pose(pose,'hand_l',w).rotation
 tr=e.get_bone_pose(pose,'lowerarm_l',w);end=e.get_bone_pose(pose,'hand_l',w).translation
 tr.rotation=mul(between(end-tr.translation,unreal.Vector(.05,.75,-.66)),tr.rotation)
 pose=e.set_bone_pose(pose,tr,'lowerarm_l',w)
 tr=e.get_bone_pose(pose,'hand_l',w);tr.rotation=hand_rotation;pose=e.set_bone_pose(pose,tr,'hand_l',w)
 c=crouch.get_editor_property('controller')
 for bone in e.get_bone_names(pose):
  tr=e.get_bone_pose(pose,bone,l);ref=e.get_ref_bone_pose(pose,bone,l)
  assert c.set_bone_track_keys(bone,[ref.translation],[tr.rotation],[ref.scale3d],False),bone
 unreal.EditorAssetLibrary.save_loaded_asset(crouch)
 if update_graphs:arm_layer(meta,crouch,'OsirisMedkitCrouch','MedkitCrouchAlpha',['clavicle_l'],True)
def equipment(mesh):
 path='/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter';backup(path);bp=unreal.load_asset(path)
 ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);allc=components(bp)
 comp=next((o for h,o in allc.values() if isinstance(o,unreal.OsirisMedkitCarryComponent)),None)
 if comp is None:
  h,reason=ss.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=ss.k2_gather_subobject_data_for_blueprint(bp)[0],new_class=unreal.OsirisMedkitCarryComponent.static_class(),blueprint_context=bp));assert not str(reason),str(reason)
  ss.rename_subobject(h,'MedkitEquipment');comp=unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h),bp)
 comp.set_editor_property('medkit_mesh',mesh)
 comp.set_is_replicated(True)
 comp.set_editor_property('medkit_pickup_class',unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit'))
 comp.set_editor_property('fuse_pickup_class',unreal.EditorAssetLibrary.load_blueprint_class('/Game/BP_Pickup'))
 unreal.get_default_object(bp.generated_class()).set_editor_property('HasMedKit',False)
 # Consuming the medkit already clears HasMedKit. Also free its inventory slot.
 g=B.get_graph(bp,'Revive');ed=unreal.BlueprintGraphEditor.get_graph_editor(g)
 if not any(n.get_name()=='MedkitConsumedSlot' for n in ed.list_all_nodes()):
  consumed=next(n for n in ed.list_all_nodes() if n.get_node_title()=='Set HasMedKit')
  node=ed.add_set_member_variable_node('SecondSlotItem');node.rename('MedkitConsumedSlot');value(node,'SecondSlotItem','NewEnumerator0');connect(consumed,'then',node,'execute')
 check(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)
 for path in ['/Game/Characters/Player/Playable/BP_OsirisMetaHumanBase','/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud']:
  backup(path);bp=unreal.load_asset(path);unreal.get_default_object(bp.generated_class()).set_editor_property('HasMedKit',False);check(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)
def pickup(mesh):
 path='/Game/BP_Pickup';backup(path);bp=unreal.load_asset(path);g=B.get_graph(bp,'UserConstructionScript');ed=unreal.BlueprintGraphEditor.get_graph_editor(g)
 if not any(n.get_name()=='MedkitVisualSwitch' for n in ed.list_all_nodes()):
  entry=next(n for n in ed.list_all_nodes() if isinstance(n,unreal.K2Node_FunctionEntry))
  assert not pin(entry,'then',O).list_connected_pins(),'Existing construction logic requires review'
  switch=B.create_node(g,'Utilities|FlowControl|Switch|SwitchonE_ItemType',unreal.IntPoint(300,0));switch.rename('MedkitVisualSwitch')
  item=ed.add_get_member_variable_node('ItemType');connect(entry,'then',switch,'execute');connect(item,'ItemType',switch,'Selection')
  target=ed.add_get_member_variable_node('StaticMesh')
  setmesh=call(g,'/Script/Engine.StaticMeshComponent:SetStaticMesh');connect(switch,'NewEnumerator3',setmesh,'execute');connect(target,'StaticMesh',setmesh,'self');value(setmesh,'NewMesh',mesh.get_path_name())
  scale=call(g,'/Script/Engine.SceneComponent:SetRelativeScale3D');connect(setmesh,'then',scale,'execute');connect(target,'StaticMesh',scale,'self');value(scale,'NewScale3D','(X=1,Y=1,Z=1)')
  location=call(g,'/Script/Engine.SceneComponent:K2_SetRelativeLocation');connect(scale,'then',location,'execute');connect(target,'StaticMesh',location,'self');value(location,'NewLocation','(X=0,Y=0,Z=30.621306)')
 # A case is easier to reach than the old small prototype cube.
 components(bp)['Sphere'][1].set_editor_property('sphere_radius',32)
 check(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp)
 # Dedicated placeable preset retains the original pickup variables/interaction.
 path=FOLDER+'/BP_Medkit'
 child=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else B.create(FOLDER,'BP_Medkit',bp.generated_class())
 ObjectTools.set_properties(unreal.get_default_object(child.generated_class()),json.dumps({'ItemType':'NewEnumerator3'}))
 components(child)['Sphere'][1].set_editor_property('sphere_radius',100)
 check(child);unreal.EditorAssetLibrary.save_loaded_asset(child)
def install_all():
 unreal.InternationalizationLibrary.set_current_language('en')
 mesh=import_model();carry_pose();equipment(mesh);pickup(mesh)
 (OUT/'installed.txt').write_text('Model, left-hand carry and existing inventory installed.')
