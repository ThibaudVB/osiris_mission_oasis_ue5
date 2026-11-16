"""Replace four alternating circular wall sections, leaving the other four intact."""
import pathlib,json,sys
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/CircularWindows';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
A=json.load(open(O/'actors_before.json'));meshes=json.load(open(O/'imported_meshes.json'));frame=meshes['frame']['mesh'];glass=meshes['glass']['mesh'];MAT='/Game/Fab/Megascans/Surfaces/Dirty_Metal_rmmodbdp/Medium/rmmodbdp_tier_2/Materials/MI_rmmodbdp.MI_rmmodbdp';GLASS='/Game/Materials/AdvancedRealisticGlass/Materials/MI_GlassClean_01.MI_GlassClean_01';placements=[]
def props(ref,values):assert m.call('set_properties',{'instance':ref,'values':json.dumps(values)},'editor_toolset.toolsets.object.ObjectTools')['returnValue']
def xform(yaw):return {'location':{'x':-390,'y':7400,'z':50.127718925476074},'rotation':{'pitch':0,'yaw':yaw,'roll':0},'scale':{'x':1,'y':1,'z':1}}
for suffix,yaw in [('DA_A',0),('BD_D',-90),('CB_B',-180),('AC_C',-270)]:
 a=next(a for a in A if a['label']=='MurExtCirculaire_'+suffix);props(a['mesh_components'][0]['component'],{'StaticMesh':frame,'OverrideMaterials':[{'refPath':MAT}]});assert m.call('set_actor_transform',{'actor':a['actor'],'xform':xform(yaw),'worldspace':True},'editor_toolset.toolsets.actor.ActorTools')['returnValue']
 name='VitreExtCirculaire_'+suffix;existing=m.call('find_actors',{'name':name,'tag':'','collision_channels':[]},'editor_toolset.toolsets.scene.SceneTools')['returnValue']
 if existing:
  assert len(existing)==1;ga=existing[0];assert m.call('set_actor_transform',{'actor':ga,'xform':xform(yaw),'worldspace':True},'editor_toolset.toolsets.actor.ActorTools')['returnValue']
 else:ga=m.call('add_to_scene_from_asset',{'asset_path':glass['refPath'],'name':name,'xform':xform(yaw),'parent':{'refPath':''},'snap_to_ground':False},'editor_toolset.toolsets.scene.SceneTools')['returnValue']
 comps=m.call('get_components',{'actor':ga,'component_type':{'refPath':'/Script/Engine.StaticMeshComponent'}},'editor_toolset.toolsets.actor.ActorTools')['returnValue'];assert len(comps)==1;props(comps[0],{'StaticMesh':glass,'OverrideMaterials':[{'refPath':GLASS}]})
 for actor in [a['actor'],ga]:

  if not m.call('has_tag',{'actor':actor,'tag':'CircularWindow_20261104'},'editor_toolset.toolsets.actor.ActorTools')['returnValue']:m.call('add_tag',{'actor':actor,'tag':'CircularWindow_20261104'},'editor_toolset.toolsets.actor.ActorTools')
  m.call('set_actor_folder',{'actor':actor,'folder_path':'RDC/CircularWindows_20261104/'+suffix},'editor_toolset.toolsets.scene.SceneTools')
 placements.append({'section':suffix,'yaw':yaw,'frame':a['actor'],'glass':ga});(O/'placements.json').write_text(json.dumps(placements,indent=2));print('Window',suffix,flush=True)
