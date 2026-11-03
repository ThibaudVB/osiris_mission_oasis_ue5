"""Prepare a single fitted doorway where two room labels share one physical opening."""
import pathlib,json,math
OUT=pathlib.Path(__file__).resolve().parents[2]/'Saved/MapPolish'
P=json.load(open(OUT/'plan.json'));result=json.loads(json.load(open(OUT/'apply_result.json'))['returnValue'])
a=next(r for r in P['portals'] if '_01635_' in r['label']);b=next(r for r in P['portals'] if '_01553_' in r['label'])
yaw=math.radians(a['yaw']);n=(-math.sin(yaw),math.cos(yaw));xy=[(a['location'][i]+b['location'][i])/2+n[i]*19.95258574 for i in range(2)]
moves=[];removes=[]
for row in P['spawn']:
 if a['label'] in row['label']:
  row['location'][:2]=xy
  actor=next(x['actor'] for x in result['created'] if x['label']==row['label']);moves.append({'actor':actor,'location':row['location'],'yaw':row['yaw']})
 if b['label'] in row['label']:
  actor=next(x['actor'] for x in result['created'] if x['label']==row['label']);removes.append(actor)
P['spawn']=[x for x in P['spawn'] if b['label'] not in x['label']];P['portals']=[r for r in P['portals'] if r['label']!=b['label']];a['location'][:2]=xy
json.dump(P,open(OUT/'plan_final.json','w'),indent=2)
script='''import json

def move(row):
 p=row["location"];return execute_tool("editor_toolset.toolsets.actor.ActorTools.set_actor_transform",json.dumps({"actor":row["actor"],"xform":{"location":dict(zip(["x","y","z"],p)),"rotation":{"pitch":0,"yaw":row["yaw"],"roll":0}},"worldspace":True}))["returnValue"]
def remove(actor):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.remove_from_scene",json.dumps({"actor":actor}))["returnValue"]
def run():
 return {"moved":[move(r) for r in MOVES],"removed":[remove(a) for a in REMOVES]}
'''.replace('REMOVES',repr(removes)).replace('MOVES',repr(moves))
json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/osiris_shared_entry.json','w'))
