from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'Saved/Corridors';P=json.load(open(OUT/'plan.json'));ARCH=json.loads(json.load(open(OUT/'archive_before.json'))['returnValue'])
PREFIX='/Game/FirstPerson/Lvl_FirstPerson.Lvl_FirstPerson:PersistentLevel.'
COMMON='''import json

def spawn(asset,label,p,yaw=0,scale=None):
 x={"location":dict(zip(["x","y","z"],p)),"rotation":{"pitch":0,"yaw":yaw,"roll":0},"scale":dict(zip(["x","y","z"],scale or [1,1,1]))}
 a=execute_tool("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset",json.dumps({"asset_path":asset,"name":label,"xform":x,"parent":{"refPath":""},"snap_to_ground":False}))["returnValue"]
 if not a:raise RuntimeError("Spawn failed: "+label)
 return a

def spawn_class(cls,label,p,scale=None):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_class",json.dumps({"actor_type":{"refPath":cls},"name":label,"xform":{"location":dict(zip(["x","y","z"],p)),"scale":dict(zip(["x","y","z"],scale or [1,1,1]))},"parent":{"refPath":""},"snap_to_ground":False}))["returnValue"]
def folder(actor,path):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.set_actor_folder",json.dumps({"actor":actor,"folder_path":path}))
def root(actor):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.get_root_component",json.dumps({"actor":actor}))["returnValue"]
def set_props(obj,values):
 ok=execute_tool("editor_toolset.toolsets.object.ObjectTools.set_properties",json.dumps({"instance":obj,"values":json.dumps(values)}))["returnValue"]
 if not ok:raise RuntimeError("Properties failed: "+str(obj))
 return ok
def move(actor,p):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.set_actor_transform",json.dumps({"actor":actor,"xform":{"location":dict(zip(["x","y","z"],p))},"worldspace":True}))["returnValue"]
def add_component(owner,cls,name):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.add_component",json.dumps({"owner":owner,"component_type":{"refPath":cls},"name":name}))["returnValue"]
'''
def request(name,script):
 json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':COMMON+script}},open('/tmp/corridors_'+name+'.json','w'))
# Keep each mutation batch bounded, with an actor manifest written immediately on completion.
request('core','''
def run():
 created=[];archived=[];moved=[]
 for row in ASSETS:
  actor=spawn(row["asset"],row["asset"].split("/")[-1],row["location"]);folder(actor,row["folder"]);created.append({"actor":actor,"label":row["asset"].split("/")[-1]})
 for row in ARCHIVE:
  actor={"refPath":PREFIX+row["name"]}
  for c in ARCHIVE_COMPONENTS[row["name"]]:set_props(c["component"],{"BodyInstance":{"CollisionEnabled":"NoCollision"},"bHiddenInGame":True,"bVisible":False})
  p=row["location"][:];p[2]-=6000
  if not move(actor,p):raise RuntimeError("Archive move failed")
  folder(actor,"RDC/Quatre_Liaisons/Archives_Murs_Origine");archived.append(actor)
 for row in RELOCATE:
  actor={"refPath":PREFIX+row["name"]}
  if not move(actor,row["location"]):raise RuntimeError("Equipment move failed")
  moved.append(actor)
 for row in GATE_ACTORS:
  a=spawn(row["asset"],row["label"],row["location"],row["yaw"],row["scale"]);folder(a,row["folder"]);created.append({"actor":a,"label":row["label"]})
 return {"created":created,"archived":archived,"relocated":moved}
'''.replace('ASSETS',repr(P['assets'])).replace('ARCHIVE_COMPONENTS',repr(ARCH)).replace('ARCHIVE',repr(P['archive'])).replace('RELOCATE',repr(P['relocate'])).replace('PREFIX',repr(PREFIX)).replace('GATE_ACTORS',repr([r for r in P['native']if'/Portes'in r['folder']])))
# Native source modules, organized by route. Emissive variants affect only the new instances.
for rid in ['NE','NW','SW','SE']:
 rows=[r for r in P['native']if r['folder'].split('/')[2]==rid and'/Portes'not in r['folder']]
 request('native_'+rid,'''
def run():
 created=[]
 for row in ROWS:
  a=spawn(row["asset"],row["label"],row["location"],row["yaw"],row["scale"]);folder(a,row["folder"])
  values={}
  if not row.get("collision",True):values["BodyInstance"]={"CollisionEnabled":"NoCollision"}
  if row.get("variant") and row.get("materials"):
   mats=[]
   for material in row["materials"]:
    if "/MI_Emissive_"in material:material=VARIANT+".MI_"+RID+"_Veilleuse"
    mats.append({"refPath":material}if material else{"refPath":""})
   values["OverrideMaterials"]=mats
  if values:set_props(root(a),values)
  created.append({"actor":a,"label":row["label"]})
 return {"created":created}
'''.replace('ROWS',repr(rows)).replace('VARIANT',repr('/Game/FirstPerson/Corridors_20261103/MI_'+rid+'_Veilleuse')).replace('RID',repr(rid)))
# Lighting and localized atmosphere.
request('lighting','''
def run():
 created=[]
 for row in LIGHTS:
  a=spawn_class("/Script/Engine.PointLight",row["label"],row["location"]);folder(a,row["folder"])
  color=dict(zip(["r","g","b","a"],list(row["color"])+[1]))
  set_props(root(a),{"Intensity":row["intensity"],"IntensityUnits":"Candelas","LightColor":color,"AttenuationRadius":row["radius"],"CastShadows":row["shadow"],"SourceRadius":6,"SoftSourceRadius":16,"IndirectLightingIntensity":.65,"VolumetricScatteringIntensity":.35})
  created.append({"actor":a,"label":row["label"]})
 return {"created":created}
'''.replace('LIGHTS',repr(P['lights'])))
request('atmosphere','''
def run():
 created=[]
 for row in VOLUMES:
  a=spawn_class("/Script/Engine.Actor","C4_PP_"+row["id"],row["location"])
  box=add_component(a,"/Script/Engine.BoxComponent","Bounds")
  set_props(box,{"BoxExtent":dict(zip(["x","y","z"],row["extent"])),"BodyInstance":{"CollisionEnabled":"NoCollision"},"bGenerateOverlapEvents":False,"bHiddenInGame":True})
  move(a,row["location"])
  pp=add_component(box,"/Script/Engine.PostProcessComponent","Ambiance")
  settings={"bOverride_AutoExposureMethod":True,"AutoExposureMethod":"AEM_Histogram","bOverride_AutoExposureMinBrightness":True,"AutoExposureMinBrightness":.30,"bOverride_AutoExposureMaxBrightness":True,"AutoExposureMaxBrightness":1.6,"bOverride_AutoExposureBias":True,"AutoExposureBias":-.55,"bOverride_AutoExposureSpeedUp":True,"AutoExposureSpeedUp":2,"bOverride_AutoExposureSpeedDown":True,"AutoExposureSpeedDown":1,"bOverride_ColorSaturation":True,"ColorSaturation":{"x":.88,"y":.88,"z":.88,"w":1},"bOverride_ColorContrast":True,"ColorContrast":{"x":1.04,"y":1.04,"z":1.04,"w":1},"bOverride_VignetteIntensity":True,"VignetteIntensity":.22,"bOverride_BloomIntensity":True,"BloomIntensity":.12,"bOverride_LensFlareIntensity":True,"LensFlareIntensity":0,"bOverride_SceneFringeIntensity":True,"SceneFringeIntensity":.1,"bOverride_WhiteTemp":True,"WhiteTemp":6000 if row["id"].startswith("NE")else 4700 if row["id"].startswith("NW")else 5700}
  set_props(pp,{"bUnbound":False,"Priority":row["priority"],"BlendRadius":160,"BlendWeight":1,"Settings":settings})
  folder(a,"RDC/Quatre_Liaisons/"+row["id"].split("_")[0]+"/Ambiance");created.append({"actor":a,"label":"C4_PP_"+row["id"]})
 a=spawn_class("/Script/Engine.PostProcessVolume","C4_GlobalVolume",[0,0,-500]);folder(a,"RDC/Quatre_Liaisons/Ambiance_Globale")
 set_props(a,{"bUnbound":True,"Priority":-10,"BlendWeight":1,"Settings":{"bOverride_VignetteIntensity":True,"VignetteIntensity":.14,"bOverride_ColorSaturation":True,"ColorSaturation":{"x":.96,"y":.96,"z":.96,"w":1},"bOverride_LensFlareIntensity":True,"LensFlareIntensity":0}})
 created.append({"actor":a,"label":"C4_GlobalVolume"})
 for row in FOG:
  a=spawn_class("/Script/Engine.LocalFogVolume","C4_Brume_"+row["id"],[row["corner"][0],row["corner"][1],230],[1,1,1]);folder(a,"RDC/Quatre_Liaisons/"+row["id"]+"/Ambiance")
  set_props(root(a),{"RadialFogExtinction":.055,"HeightFogExtinction":0,"FogAlbedo":{"r":.48,"g":.56,"b":.60,"a":1},"FogPhaseG":.2})
  created.append({"actor":a,"label":"C4_Brume_"+row["id"]})
 return {"created":created}
'''.replace('VOLUMES',repr(P['volumes'])).replace('FOG',repr([r for r in P['routes']if r['id']in ['NE','SW']])))
