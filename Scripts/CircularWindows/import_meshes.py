"""Import clean window meshes and use per-triangle collision for the curved frame."""
import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/CircularWindows';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
folder='/Game/FirstPerson/CircularWindows_20261104';results={}
for kind,name in [('frame','SM_CircularWindow_Frame'),('glass','SM_CircularWindow_Glass')]:
 r=m.call('import_file',{'folder_path':folder,'asset_name':name,'source_file':str(R/'SourceAssets/CircularWindows'/(name+'.obj')),'import_materials':False,'import_textures':False,'combine_meshes':True},'editor_toolset.toolsets.static_mesh.StaticMeshTools')['returnValue'];mesh=r[0]
 bounds=m.call('get_bounds',{'mesh':mesh},'editor_toolset.toolsets.static_mesh.StaticMeshTools')['returnValue'];slots=m.call('get_material_slots',{'mesh':mesh},'editor_toolset.toolsets.static_mesh.StaticMeshTools')['returnValue']
 props=m.call('get_properties',{'instance':mesh,'properties':['BodySetup']},'editor_toolset.toolsets.object.ObjectTools')['returnValue'];results[kind]={'mesh':mesh,'bounds':bounds,'slots':slots,'body_setup':json.loads(props)['BodySetup']}
 print(kind,json.dumps(results[kind]),flush=True)
(O/'imported_meshes.json').write_text(json.dumps(results,indent=2))
