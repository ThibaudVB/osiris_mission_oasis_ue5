"""Read-only validation of wall placements, stack supports and doorway rays."""
import pathlib,json,sys,math,itertools
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/WallAlignment';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
A=json.load(open(O/'packed_after.json'));known={a['actor']['refPath'] for a in A};issues=[]
for a in A:a['bounds']=m.call('get_actor_bounds',{'actor':a['actor']},'editor_toolset.toolsets.actor.ActorTools')['returnValue']
movable=[a for a in A if a['label'].startswith('SF_') or any(s in a['label'] for s in ['_Prop_','_Conteneur','Caisse_Empilee','Charge_Abandonnee'])]
def box(a):return [a['bounds']['min'][k] for k in 'xyz']+[a['bounds']['max'][k] for k in 'xyz']
def overlaps(b,c):return all(b[i]<c[i+3]-.5 and b[i+3]>c[i]+.5 for i in range(3))
obs=[]
for a in json.load(open(R/'Saved/MapPolish/actors_before.json')):
 ref='/Game/FirstPerson/Lvl_FirstPerson.Lvl_FirstPerson:PersistentLevel.'+a['name'];c,e=a['bounds']
 if ref in known or not a['components'] or max(e)>2500 or min(e)<=0 or c[2]+e[2]<=61 or c[2]-e[2]>=600:continue
 obs.append((a['label'],[c[i]-e[i] for i in range(3)]+[c[i]+e[i] for i in range(3)]))
for a in A:
 if a not in movable and not any(s in a['label'] for s in ['_Titre','Eclairage']):obs.append((a['label'],box(a)))
for a in movable:
 b=box(a)
 for n,c in obs:
  if overlaps(b,c):issues.append({'actor':a['label'],'overlap':n})
 if b[2]>60.1:
  supports=[s['label'] for s in movable if s!=a and abs(box(s)[5]+1-b[2])<.15 and box(s)[0]<=b[0]+.1 and box(s)[3]>=b[3]-.1 and box(s)[1]<=b[1]+.1 and box(s)[4]>=b[4]-.1]
  if not supports:issues.append({'actor':a['label'],'unsupported_bottom':b[2]})
 elif abs(b[2]-60)>.1:issues.append({'actor':a['label'],'floor':b[2]})
for a,b in itertools.combinations(movable,2):
 if overlaps(box(a),box(b)):issues.append({'actor':a['label'],'overlap':b['label']})
for check in json.load(open(O/'wall_checks.json')):
 if check['wall_gap']>3.1:issues.append({'actor':check['label'],'wall_gap':check['wall_gap']})
portals=json.load(open(R/'Saved/MapPolish/plan_final.json'))['portals'];rays=[]
for row in portals:
 angle=math.radians(row['yaw']);co=math.cos(angle);si=math.sin(angle);p=row['location']
 def point(u,v,z):return {'x':p[0]+co*u-si*v,'y':p[1]+si*u+co*v,'z':60+z}
 for u in [-42,0,42]:
  for z in [96,170]:
   result=m.call('trace_world',{'start':point(u,-105,z),'end':point(u,45,z)},'editor_toolset.toolsets.scene.SceneTools');hit=result.get('returnValue');rays.append({'portal':row['label'],'u':u,'height':z,'hit':hit})
report={'actors_inspected':len(A),'storage_and_props_checked':len(movable),'wall_bays_checked':len(json.load(open(O/'wall_checks.json'))),'issues':issues,'doorway_rays':rays,'blocked_doorway_rays':[r for r in rays if r['hit'] is not None],'saved':False}
(O/'verified_scene.json').write_text(json.dumps(A,indent=2));(O/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps({'object_issues':issues,'blocked_doorway_rays':report['blocked_doorway_rays'],'ray_count':len(rays)}),flush=True)
