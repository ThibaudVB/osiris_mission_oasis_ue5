from pathlib import Path
import json, math
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'Saved/Corridors';P=json.load(open(OUT/'plan.json'))
def wp(p,d,u,v,z):
 t=(-d[1],d[0]);return {'x':p[0]+d[0]*v+t[0]*u,'y':p[1]+d[1]*v+t[1]*u,'z':z}
for r in P['routes']:
 tests=[];rid=r['id']
 for i,(a,b)in enumerate([(r['start'],r['corner']),(r['corner'],r['end'])]):
  length=math.dist(a,b);d=((b[0]-a[0])/length,(b[1]-a[1])/length)
  for u in [-42,0,42]:
   for z in [156,230,255]:tests.append({'kind':'passage_leg','leg':i,'u':u,'z':z,'start':wp(a,d,u,110,z),'end':wp(a,d,u,length-110,z),'expect':'clear'})
  for v in [110,length*.5,length-110]:
   tests.append({'kind':'floor','leg':i,'start':wp(a,d,0,v,74),'end':wp(a,d,0,v,20),'expect':'hit'})
   tests.append({'kind':'roof','leg':i,'start':wp(a,d,0,v,300),'end':wp(a,d,0,v,60+r['room_height']+60),'expect':'hit'})
 for g in [g for g in P['gates']if g['route']==rid]:
  for u in [-42,0,42]:
   for z in [156,230]:tests.append({'kind':'door','label':g['kind'],'u':u,'z':z,'start':wp(g['point'],g['direction'],u,-130,z),'end':wp(g['point'],g['direction'],u,130,z),'expect':'clear'})
 script='''import json

def trace(a,b):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.trace_world",json.dumps({"start":a,"end":b}))["returnValue"]
def run():
 checks=[]
 for row in TESTS:
  hit=trace(row["start"],row["end"]);failed=(hit is not None) if row["expect"]=="clear"else(hit is None)
  checks.append({"test":row,"hit":hit,"failed":failed})
 return {"route":RID,"checks":checks,"failures":[c for c in checks if c["failed"]]}
'''.replace('TESTS',repr(tests)).replace('RID',repr(rid))
 json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/corridors_validate_'+rid+'.json','w'))
 print(rid,len(tests))
