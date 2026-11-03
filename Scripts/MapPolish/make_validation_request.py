import json,pathlib
OUT=pathlib.Path(__file__).resolve().parents[2]/'Saved/MapPolish';P=json.load(open(OUT/'plan.json'))
script='''import json,math

def trace(start,end):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.trace_world",json.dumps({"start":start,"end":end}))["returnValue"]
def point(row,u,v,z):
 yaw=math.radians(row["yaw"]);c=math.cos(yaw);s=math.sin(yaw);p=row["location"]
 return {"x":p[0]+c*u-s*v,"y":p[1]+s*u+c*v,"z":60+z}
def run():
 rows=[]
 for row in PORTALS:
  checks=[]
  for u in [-42,0,42]:
   for z in [96,170]:
    value=trace(point(row,u,-105,z),point(row,u,45,z));checks.append({"kind":"passage","u":u,"z":z,"hit":value})
  for u,z in [(-220,120),(220,120),(0,360)]:
   value=trace(point(row,u,-110,z),point(row,u,45,z));checks.append({"kind":"fermeture","u":u,"z":z,"hit":value})
  for v in [-85,0,35]:
   value=trace(point(row,0,v,12),point(row,0,v,-15));checks.append({"kind":"sol","v":v,"hit":value})
  rows.append({"label":row["label"],"checks":checks})
 return {"portals":rows}
'''.replace('PORTALS',repr(P['portals']))
json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/osiris_validate.json','w'))
