"""Build fitted doorway sleeves and a cylindrical wall material. Never saves the source level."""
import unreal, json, math, os, re
ROOT=unreal.Paths.project_dir(); OUT=os.path.join(unreal.Paths.project_saved_dir(),'MapPolish');ASSET='/Game/FirstPerson/MapPolish_20261103'
A=json.load(open(os.path.join(OUT,'actors_before.json')))
unreal.EditorAssetLibrary.make_directory(ASSET)
E=unreal.MaterialEditingLibrary
src='/Game/FirstPerson/RDC_Materials/M_Centre_Pierre_Humide'
mat=unreal.EditorAssetLibrary.duplicate_asset(src,ASSET+'/M_Mur_Circulaire_Polish')
assert mat
node=lambda name:unreal.find_object(None,mat.get_path_name()+':'+name)
# Map by physical circumference, independent of the UV islands created by mesh booleans.
pos=E.create_material_expression(mat,unreal.MaterialExpressionWorldPosition,-1000,-100)
uv=E.create_material_expression(mat,unreal.MaterialExpressionCustom,-800,-100)
uv.set_editor_property('code','float2 d = WorldPos.xy - float2(-390.0,7400.0); return float2(atan2(d.y,d.x)* (96.0 / 6.28318530718), WorldPos.z/200.0);')
uv.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT2)
custom_input=unreal.CustomInput();custom_input.set_editor_property('input_name','WorldPos');uv.set_editor_property('inputs',[custom_input])
assert E.connect_material_expressions(pos,'',uv,'WorldPos')
for i in range(2):
 sample=node('MaterialExpressionTextureSample_'+str(i));pins=E.get_material_expression_input_names(sample);unreal.log(str(pins));assert E.connect_material_expressions(uv,'',sample,str(pins[0]))
normal=E.get_material_property_input_node(mat,unreal.MaterialProperty.MP_NORMAL)
atten=E.create_material_expression(mat,unreal.MaterialExpressionMultiply,-350,180)
strength=E.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector,-600,350)
strength.set_editor_property('constant',unreal.LinearColor(.28,.28,1,1))
normalize=E.create_material_expression(mat,unreal.MaterialExpressionNormalize,-120,180)
assert E.connect_material_expressions(normal,'RGB',atten,'A')
assert E.connect_material_expressions(strength,'',atten,'B')
assert E.connect_material_expressions(atten,'',normalize,str(E.get_material_expression_input_names(normalize)[0]))
assert E.connect_material_property(normalize,'',unreal.MaterialProperty.MP_NORMAL)
rough=E.get_material_property_input_node(mat,unreal.MaterialProperty.MP_ROUGHNESS);rough.set_editor_property('r',.66)
spec=E.get_material_property_input_node(mat,unreal.MaterialProperty.MP_SPECULAR);spec.set_editor_property('r',.18)
E.layout_material_expressions(mat);E.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat)

# Meshes use independent face vertices so normals stay crisp and texel size is in centimetres.
def mesh_boxes(name, boxes, material):
 verts=[];tris=[];uvs=[]
 for lo,hi in boxes:
  x0,y0,z0=lo;x1,y1,z1=hi
  corners=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
  for face,axes in [((0,3,2,1),(0,1)),((4,5,6,7),(0,1)),((0,1,5,4),(0,2)),((1,2,6,5),(1,2)),((2,3,7,6),(0,2)),((3,0,4,7),(1,2))]:
   off=len(verts)
   for i in face:
    v=corners[i];verts.append(unreal.Vector(*v));uvs.append(unreal.Vector2D(v[axes[0]]/200,v[axes[1]]/200))
   tris.extend([unreal.IntVector(off,off+1,off+2),unreal.IntVector(off,off+2,off+3)])
 b=unreal.GeometryScriptSimpleMeshBuffers();b.vertices=verts;b.triangles=tris;b.uv0=uvs
 dm=unreal.DynamicMesh();unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,b)
 opts=unreal.GeometryScriptCreateNewStaticMeshAssetOptions();opts.enable_recompute_normals=True;opts.enable_recompute_tangents=True;opts.enable_collision=True;opts.collision_mode=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
 ret=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,ASSET+'/'+name,opts);sm=ret[0] if isinstance(ret,tuple) else ret
 assert sm,name
 sm.set_material(0,unreal.load_asset(material));unreal.EditorAssetLibrary.save_loaded_asset(sm)
 return sm.get_path_name()
concrete='/Game/SciFi_Space_Station/Materials/MI_Concrete_01'
metal='/Game/SciFi_Space_Station/Materials/MI_Metal_Trim'
floor='/Game/SciFi_Space_Station/Materials/MI_Metal_Tile_03'
B=lambda x0,y0,z0,x1,y1,z1:((x0,y0,z0),(x1,y1,z1))
# Closed, deep backing around the native frame. The 226 x 290 clear return remains wider/taller than its opening.
main_shell=mesh_boxes('SM_Sas_Liaison_Enveloppe',[
 B(-320,-100,0,-168,40,332.3),B(168,-100,0,320,40,332.3),
 B(-320,-100,332.3,320,40,450),
 B(-168,-100,0,-113,-62,332.3),B(113,-100,0,168,-62,332.3),
 B(-113,-100,290,113,-62,332.3)],concrete)
main_trim=mesh_boxes('SM_Sas_Liaison_Joints',[
 B(-175,40,0,-168,43,332.3),B(168,40,0,175,43,332.3),B(-175,40,332.3,175,43,339.3),
 B(-320,40,443,320,43,450)],metal)
threshold=mesh_boxes('SM_Seuil_Continu', [B(-113,-102,-8,113,45,0)],floor)
room_shell=mesh_boxes('SM_Porte_Salle_Joues',[
 B(-250,-68,0,-168,28,332.3),B(168,-68,0,250,28,332.3),
 B(-168,-68,0,-113,-62,300),B(113,-68,0,168,-62,300)],concrete)
room_trim=mesh_boxes('SM_Porte_Salle_Joints',[
 B(-175,28,0,-168,31,332.3),B(168,28,0,175,31,332.3),B(-175,28,332.3,175,31,339.3)],metal)
plan={'material':mat.get_path_name(),'spawn':[],'move':[],'material_actors':[],'portals':[]}
def spawn(label,asset,p,yaw,folder):
 plan['spawn'].append({'label':label,'asset':asset,'location':p,'yaw':yaw,'folder':folder})
for a in A:
 if a['label'].startswith('MurExtCirculaire_'):
  plan['material_actors'].append({'name':a['name'],'slots':len(a['components'][0]['materials'])})
 if 'Sas_Entree' in a['label']:
  p=a['location'][:];yaw=float(re.search(r'yaw: ([-\d.]+)',a['rotation']).group(1))
  if '04_Logistique' in a['label']:
   p[0]=-390;plan['move'].append({'name':a['name'],'location':p,'yaw':yaw})
  tag=a['label'].split('_P')[0];base=[p[0],p[1],60]
  folder='RDC/Polish_Entrees_20261103/'+tag
  for suffix,asset in [('Enveloppe',main_shell),('Joints',main_trim),('Seuil',threshold)]:spawn('POLISH_'+tag+'_'+suffix,asset,base,yaw,folder)
  plan['portals'].append({'label':tag,'location':p,'yaw':yaw,'kind':'liaison'})
 if a['label'].startswith('RDCP') and a['label'].endswith('_Imposte'):
  yaw=float(re.search(r'yaw: ([-\d.]+)',a['rotation']).group(1))+90
  rad=math.radians(yaw);n=(-math.sin(rad),math.cos(rad));o=a['bounds'][0]
  p=[o[0]+n[0]*19.95258574,o[1]+n[1]*19.95258574,226.10885620117188]
  tag=a['label'].replace('_Imposte','');folder='RDC/Polish_Entrees_20261103/Salles'
  spawn('POLISH_'+tag+'_Cadre','/Game/Materials/Sci_fi_hallway/Models/SM_Doorway_01',p,yaw,folder)
  for suffix,asset in [('Joues',room_shell),('Joints',room_trim),('Seuil',threshold)]:spawn('POLISH_'+tag+'_'+suffix,asset,[p[0],p[1],60],yaw,folder)
  plan['portals'].append({'label':tag,'location':p,'yaw':yaw,'kind':'salle'})
# The service stair and reception labels describe opposite sides of one opening.
# Keep one fitted assembly on its centre plane, avoiding overlapping thresholds/frames.
shared=[r for r in plan['portals'] if '_01635_' in r['label'] or '_01553_' in r['label']]
if len(shared)==2:
 a=next(r for r in shared if '_01635_' in r['label']);b=next(r for r in shared if '_01553_' in r['label'])
 angle=math.radians(a['yaw']);n=(-math.sin(angle),math.cos(angle))
 xy=[(a['location'][i]+b['location'][i])/2+n[i]*19.95258574 for i in range(2)]
 for row in plan['spawn']:
  if a['label'] in row['label']:row['location'][:2]=xy
 a['location'][:2]=xy
 plan['spawn']=[r for r in plan['spawn'] if b['label'] not in r['label']]
 plan['portals']=[r for r in plan['portals'] if r['label']!=b['label']]
json.dump(plan,open(os.path.join(OUT,'plan.json'),'w'),indent=2)
unreal.log('MAP_POLISH_ASSETS_DONE '+str(len(plan['spawn'])))
