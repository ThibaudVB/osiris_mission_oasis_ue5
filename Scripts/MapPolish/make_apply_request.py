import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2];OUT=ROOT/'Saved/MapPolish'
P=json.load(open(OUT/'plan.json'));C=json.loads(json.load(open(OUT/'components_before.json'))['returnValue']);prefix='/Game/FirstPerson/Lvl_FirstPerson.Lvl_FirstPerson:PersistentLevel.'
script='''import json

def set_props(obj,values):
 result=execute_tool("editor_toolset.toolsets.object.ObjectTools.set_properties",json.dumps({"instance":obj,"values":json.dumps(values)}))["returnValue"]
 if not result: raise RuntimeError("Property change failed: "+str(obj))
 return result
def move(actor,xform):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.set_actor_transform",json.dumps({"actor":actor,"xform":xform,"worldspace":True}))["returnValue"]
def spawn(asset,name,xform):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset",json.dumps({"asset_path":asset,"name":name,"xform":xform,"parent":{"refPath":""},"snap_to_ground":False}))["returnValue"]
def folder(actor,path):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.set_actor_folder",json.dumps({"actor":actor,"folder_path":path}))
def tag(actor):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.add_tag",json.dumps({"actor":actor,"tag":"MapPolish_20261103"}))
def xform(p,yaw):
 return {"location":dict(zip(["x","y","z"],p)),"rotation":{"pitch":0,"yaw":yaw,"roll":0},"scale":{"x":1,"y":1,"z":1}}
def run():
 changed=[];created=[];moved=[]
 for row in PLAN["material_actors"]:
  for c in COMPONENTS[row["name"]]:
   set_props(c["component"],{"OverrideMaterials":[{"refPath":PLAN["material"]} for i in range(row["slots"])]})
   changed.append(c["component"])
 for row in PLAN["move"]:
  actor={"refPath":PREFIX+row["name"]}
  if not move(actor,xform(row["location"],row["yaw"])):raise RuntimeError("Move failed")
  moved.append(actor)
 for row in PLAN["spawn"]:
  actor=spawn(row["asset"],row["label"],xform(row["location"],row["yaw"]))
  if not actor:raise RuntimeError("Spawn failed: "+row["label"])
  folder(actor,row["folder"]);tag(actor);created.append({"actor":actor,"label":row["label"]})
 return {"created":created,"changed":changed,"moved":moved}
'''.replace('PLAN',repr(P)).replace('COMPONENTS',repr(C)).replace('PREFIX',repr(prefix))
json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/osiris_apply.json','w'))
