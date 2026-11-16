"""Repair the existing circular window first, preserving its actor identity."""
import pathlib,json,sys,shutil,copy
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/CircularWindows';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
A=json.load(open(O/'actors_before.json'));meshes=json.load(open(O/'imported_meshes.json'));MAT='/Game/Fab/Megascans/Surfaces/Dirty_Metal_rmmodbdp/Medium/rmmodbdp_tier_2/Materials/MI_rmmodbdp.MI_rmmodbdp';GLASS='/Game/Materials/AdvancedRealisticGlass/Materials/MI_GlassClean_01.MI_GlassClean_01'
for name in ['Content/FirstPerson/Lvl_FirstPerson.umap','Content/__ExternalActors__/FirstPerson/Lvl_FirstPerson','Content/__ExternalObjects__/FirstPerson/Lvl_FirstPerson']:
 src=R/name;dst=O/'Backup'/name
 if src.exists() and not dst.exists():
  dst.parent.mkdir(parents=True,exist_ok=True)
  if src.is_dir():shutil.copytree(src,dst)
  else:shutil.copy2(src,dst)
def props(ref,values):
 assert m.call('set_properties',{'instance':ref,'values':json.dumps(values)},'editor_toolset.toolsets.object.ObjectTools')['returnValue']
for kind,material in [('frame',MAT),('glass',GLASS)]:
 row=meshes[kind];m.call('remove_collisions',{'mesh':row['mesh']},'editor_toolset.toolsets.static_mesh.StaticMeshTools');props(row['body_setup'],{'CollisionTraceFlag':'CTF_UseComplexAsSimple'})
 for slot in row['slots']:m.call('set_material',{'mesh':row['mesh'],'slot_name':slot,'material':{'refPath':material}},'editor_toolset.toolsets.static_mesh.StaticMeshTools')
 m.call('set_nanite_enabled',{'mesh':row['mesh'],'enabled':False},'editor_toolset.toolsets.static_mesh.StaticMeshTools')
 name='MurExtCirculaire_DA_A' if kind=='frame' else 'VitreExtCirculaire_DA_A';a=next(a for a in A if a['label']==name);component=a['mesh_components'][0]['component'];props(component,{'StaticMesh':row['mesh'],'OverrideMaterials':[{'refPath':material}]})
 transform={'location':{'x':-390,'y':7400,'z':50.127718925476074},'rotation':{'pitch':0,'yaw':0,'roll':0},'scale':{'x':1,'y':1,'z':1}}
 assert m.call('set_actor_transform',{'actor':a['actor'],'xform':transform,'worldspace':True},'editor_toolset.toolsets.actor.ActorTools')['returnValue']
 m.call('add_tag',{'actor':a['actor'],'tag':'CircularWindow_20261104'},'editor_toolset.toolsets.actor.ActorTools')
# Save only the two newly authored assets here; the map save is separate.
assert m.call('save_assets',{'asset_paths':[r['mesh']['refPath'] for r in meshes.values()]},'editor_toolset.toolsets.asset.AssetTools')['returnValue']
print('Existing circular window repaired',flush=True)
