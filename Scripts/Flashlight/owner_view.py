"""Move the locally rendered arm past the existing camera near plane after retargeting."""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B

def install_view_offset(path,translation=(5,50,-10)):
 value='(X=%g,Y=%g,Z=%g)'%tuple(translation)
 bp=unreal.load_asset(path);g=B.get_graph(bp,'AnimGraph');ed=unreal.BlueprintGraphEditor.get_graph_editor(g)
 I=unreal.EdGraphPinDirection.EGPD_INPUT;O=unreal.EdGraphPinDirection.EGPD_OUTPUT
 def pose(n,d):return next(p for p in B._list_pins(n,d) if 'pose' in str(p.get_pin_name()).lower() or str(p.get_pin_name())=='Result')
 def link(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
 nodes=ed.list_all_nodes();existing=next((n for n in nodes if n.get_name()=='OsirisFlashlightViewOffset'),None)
 if existing and pose(existing,O).list_connected_pins():
  translation_pin=next(p for p in B._list_pins(existing,I) if str(p.get_pin_name())=='Translation')
  B.set_pin_value(B._pin_to_id(translation_pin),value)
  B.compile_blueprint(bp);unreal.EditorAssetLibrary.save_loaded_asset(bp);return
 root=next(n for n in nodes if isinstance(n,unreal.AnimGraphNode_Root));result=pose(root,I);previous=list(result.list_connected_pins());assert len(previous)==1
 local=B.create_node(g,'Animation|ConvertSpaces|LocalToComponent',unreal.IntPoint(2400,0));local.rename('OsirisFlashlightViewToComponent')
 modify=existing or B.create_node(g,'Animation|SkeletalControls|Transform(Modify)Bone',unreal.IntPoint(2700,0));modify.rename('OsirisFlashlightViewOffset')
 config=modify.get_editor_property('node');bone=unreal.BoneReference();bone.set_editor_property('bone_name','upperarm_r')
 config.set_editor_property('bone_to_modify',bone)
 config.set_editor_property('translation_mode',unreal.BoneModificationMode.BMM_ADDITIVE)
 config.set_editor_property('translation_space',unreal.BoneControlSpace.BCS_COMPONENT_SPACE)
 config.set_editor_property('translation',unreal.Vector(*translation));modify.set_editor_property('node',config)
 translation_pin=next(p for p in B._list_pins(modify,I) if str(p.get_pin_name())=='Translation')
 B.set_pin_value(B._pin_to_id(translation_pin),value)
 back=B.create_node(g,'Animation|ConvertSpaces|ComponentToLocal',unreal.IntPoint(3000,0));back.rename('OsirisFlashlightViewToLocal')
 alpha=ed.add_get_member_variable_node('FlashlightOwnerGripAlpha','/Script/osiris_mission_oasis.OsirisFlashlightAnimInstance');alpha.rename('OsirisFlashlightViewAlpha')
 ap=next(p for p in B._list_pins(modify,I) if str(p.get_pin_name())=='Alpha');link(B._list_pins(alpha,O)[0],ap)
 B.break_pins(B._pin_to_id(previous[0]),B._pin_to_id(result))
 link(previous[0],pose(local,I));link(pose(local,O),pose(modify,I));link(pose(modify,O),pose(back,I));link(pose(back,O),result)
 B.compile_blueprint(bp)
 errors=[str(n.get_node_title()) for n in ed.list_nodes_with_errors()];assert not errors,errors
 unreal.EditorAssetLibrary.save_loaded_asset(bp)
