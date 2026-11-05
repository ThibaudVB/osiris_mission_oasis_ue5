"""Fit relocated props in wall bays, using conservative obstacle AABBs."""
import json,copy,pathlib,math,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];O=ROOT/'Saved/DecorCleanup'
sys.path.insert(0,str(ROOT/'Scripts/MapPolish'));import mcp_client as m
m.SESSION=None
A=json.load(open(O/'decor_final.json'));OLD=json.load(open(ROOT/'Saved/MapPolish/actors_before.json'))
small=[a for a in A if a['label'].startswith('SF_') or '_Prop_' in a['label']]
obstacles=[]
for a in OLD:
 c,e=a['bounds'];b={'min':dict(zip('xyz',[c[i]-e[i] for i in range(3)])),'max':dict(zip('xyz',[c[i]+e[i] for i in range(3)]))}
 if '00708_Machine_Demontee' in a['label'] or not a['components'] or b['max']['z']<=61 or b['min']['z']>=600 or max(e)>2500 or min(e)<=0:continue
 obstacles.append((a['label'],b))
for a in A:
 if a not in small and not any(s in a['label'] for s in ['_Titre','_Eclairage','_Reseau_','_Branchement_']):obstacles.append((a['label'],a['bounds']))
rooms=[(-1482.68,13460,800,800),(717.32,11060,600,400),(5450,6701.68,600,800),(4250,8501.68,600,400),(-904.32,2170,800,600),(695.68,3570,600,400),(-6260,6400,600,800),(-4460,8400,400,600)]
def overlaps(b,c,margin=12):return all(b['min'][k]<c['max'][k]+margin and b['max'][k]>c['min'][k]-margin for k in 'xyz')
result=json.load(open(O/'clearance_changes.json')) if (O/'clearance_changes.json').exists() else []
# Shelves/lockers first, then other large pieces, so larger footprints get the best bays.
small.sort(key=lambda a:(a['bounds']['max']['x']-a['bounds']['min']['x'])*(a['bounds']['max']['y']-a['bounds']['min']['y']),reverse=True)
for a in small:
 b=a['bounds'];x=(b['min']['x']+b['max']['x'])/2;y=(b['min']['y']+b['max']['y'])/2
 cx,cy,rx,ry=min(rooms,key=lambda r:((x-r[0])/r[2])**2+((y-r[1])/r[3])**2)
 candidates=[(x,y)]+[(cx+dx,cy+dy) for dx in range(-int(rx)+85,int(rx)-50,40) for dy in range(-int(ry)+85,int(ry)-50,40) if abs(dx)>135 and abs(dy)>135]
 candidates.sort(key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
 found=None
 for xx,yy in candidates:
  q=copy.deepcopy(b)
  for k,d in [('x',xx-x),('y',yy-y)]:q['min'][k]+=d;q['max'][k]+=d
  if q['min']['x']<cx-rx+35 or q['max']['x']>cx+rx-35 or q['min']['y']<cy-ry+35 or q['max']['y']>cy+ry-35:continue
  if any(overlaps(q,v) for n,v in obstacles):continue
  found=(xx,yy,q);break
 if found is None:raise RuntimeError('No free bay for '+a['label'])
 xx,yy,q=found;t=copy.deepcopy(a['transform']);t['location']['x']+=xx-x;t['location']['y']+=yy-y
 if abs(xx-x)+abs(yy-y)>.1:
  ok=m.call('set_actor_transform',{'actor':a['actor'],'xform':t,'worldspace':True},'editor_toolset.toolsets.actor.ActorTools')['returnValue']
  if not ok:raise RuntimeError(a['label'])
  result.append({'label':a['label'],'actor':a['actor'],'before':a['transform'],'after':t})
 a['transform']=t;a['bounds']=q;obstacles.append((a['label'],q))
 (O/'clearance_changes.json').write_text(json.dumps(result,indent=2))
(O/'decor_final.json').write_text(json.dumps(A,indent=2))
print('Additional placements',len(result),'Props checked',len(small),flush=True)
