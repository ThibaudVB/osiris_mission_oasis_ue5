from pathlib import Path
import json, copy
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'Saved/Corridors';P=json.load(open(OUT/'plan.json'))
def request(name,script):
 json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/corridors_'+name+'.json','w'))
script='''import json,copy

def duplicate(path,new_path):
 return execute_tool("editor_toolset.toolsets.asset.AssetTools.duplicate",json.dumps({"path":path,"new_path":new_path}))["returnValue"]
def props(obj,names):
 if "." not in obj["refPath"]:obj={"refPath":obj["refPath"]+"."+obj["refPath"].split("/")[-1]}
 return json.loads(execute_tool("editor_toolset.toolsets.object.ObjectTools.get_properties",json.dumps({"instance":obj,"properties":names}))["returnValue"])
def set_props(obj,values):
 if "." not in obj["refPath"]:obj={"refPath":obj["refPath"]+"."+obj["refPath"].split("/")[-1]}
 result=execute_tool("editor_toolset.toolsets.object.ObjectTools.set_properties",json.dumps({"instance":obj,"values":json.dumps(values)}))["returnValue"]
 if not result:raise RuntimeError("Properties failed: "+str(obj))
 return result
def import_mesh(row):
 return execute_tool("editor_toolset.toolsets.static_mesh.StaticMeshTools.import_file",json.dumps({"folder_path":FOLDER,"asset_name":row["asset"].split("/")[-1],"source_file":row["file"],"import_materials":False,"import_textures":False,"combine_meshes":True}))["returnValue"]
def set_material(mesh,slot,material):
 return execute_tool("editor_toolset.toolsets.static_mesh.StaticMeshTools.set_material",json.dumps({"mesh":mesh,"slot_name":slot,"material":{"refPath":material+"."+material.split("/")[-1]}}))["returnValue"]
def slots(mesh):
 return execute_tool("editor_toolset.toolsets.static_mesh.StaticMeshTools.get_material_slots",json.dumps({"mesh":mesh}))["returnValue"]
def bounds(mesh):
 return execute_tool("editor_toolset.toolsets.static_mesh.StaticMeshTools.get_bounds",json.dumps({"mesh":mesh}))["returnValue"]
def run():
 result={"variants":[],"meshes":[]}
 source="/Game/SciFi_Space_Station/Materials/MI_Emissive_01"
 original=props({"refPath":source},["ScalarParameterValues","VectorParameterValues"])
 for row in VARIANTS:
  path=FOLDER+"/MI_"+row["id"]+"_Veilleuse"
  if not duplicate(source,path):raise RuntimeError("Duplicate failed")
  values=copy.deepcopy(original)
  for entry in values["ScalarParameterValues"]:
   if entry["parameterInfo"]["name"]=="Strength":entry["parameterValue"]=2.0
  for entry in values["VectorParameterValues"]:
   if entry["parameterInfo"]["name"]=="Emissive_Color":entry["parameterValue"]=dict(zip(["r","g","b","a"],row["color"]+[1]))
  set_props({"refPath":path},values);result["variants"].append(path)
 for row in ASSETS:
  meshes=import_mesh(row)
  if not meshes:raise RuntimeError("Import failed: "+row["asset"])
  mesh=meshes[0];bb=bounds(mesh)
  for side,key in [(0,"min"),(1,"max")]:
   for axis,k in enumerate(["x","y","z"]):
    if abs(bb[key][k]-row["bounds"][side][axis])>1:raise RuntimeError("Import bounds mismatch: "+row["asset"]+str(bb))
  for slot in slots(mesh):
   if not set_material(mesh,slot,row["material"]):raise RuntimeError("Material failed")
  body=props(mesh,["BodySetup"])["BodySetup"]
  set_props(body,{"CollisionTraceFlag":"CTF_UseComplexAsSimple"})
  result["meshes"].append({"asset":mesh,"bounds":bb})
 return result
'''.replace('VARIANTS',repr(P['material_variants'])).replace('ASSETS',repr(P['assets'])).replace('FOLDER',repr('/Game/FirstPerson/Corridors_20261103'))
request('assets',script)
