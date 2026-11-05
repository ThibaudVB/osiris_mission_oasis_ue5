"""Pack storage containers and accessories in wall bays; retain door keep-outs."""
import json,copy,pathlib,sys,math
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/WallAlignment';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
A=json.load(open(O/'equipment_after.json'));initial=copy.deepcopy(A);changes=[]
rooms=[('reacteur',-1482.68,13460,800,800),('injection',717.32,11060,600,400),('oxygene',5450,6701.68,600,800),('air',4250,8501.68,600,400),('eau',-904.32,2170,800,600),('distribution',695.68,3570,600,400),('atelier',-6260,6400,600,800),('batteries',-4460,8400,400,600)]
def call(n,args):return m.call(n,args,'editor_toolset.toolsets.actor.ActorTools')['returnValue']
def apply(a,t):
 assert call('set_actor_transform',{'actor':a['actor'],'xform':t,'worldspace':True})
 changes.append({'label':a['label'],'actor':a['actor'],'before':a['transform'],'after':copy.deepcopy(t)});a['transform']=t
 (O/'storage_changes.json').write_text(json.dumps(changes,indent=2))
def center(a):return [(a['bounds']['min'][k]+a['bounds']['max'][k])/2 for k in 'xyz']
def room(a):
 x,y,z=center(a);return min(rooms,key=lambda r:((x-r[1])/r[3])**2+((y-r[2])/r[4])**2)
def size(a):return [a['bounds']['max'][k]-a['bounds']['min'][k] for k in 'xyz']
base=[a for a in A if '_Conteneur' in a['label'] or 'Charge_Abandonnee' in a['label']];stacks=[a for a in A if '_Caisse_Empilee' in a['label']];small=[a for a in A if a['label'].startswith('SF_') or '_Prop_' in a['label']]
stack_ids={'01496':'01495','01564':'01563','00773':'00772','01568':'01567','01492':'01491','00777':'00776'}
parents={}
for st in stacks:
 key=next((k for k in stack_ids if '_'+k+'_' in st['label']),None)
 parent=next((a for a in base if key and '_'+stack_ids[key]+'_' in a['label']),None)
 if parent is None:parent=min(base,key=lambda a:sum((center(st)[i]-center(a)[i])**2 for i in [0,1]))
 parents[st['label']]=parent['label']

# Orthogonal crate orientation produces straight storage rows.
for a in base+stacks:
 t=copy.deepcopy(a['transform']);t['rotation']={'pitch':0,'yaw':0,'roll':0};apply(a,t);a['bounds']=call('get_actor_bounds',{'actor':a['actor']})
# The existing dismantled machine also sits flush with the east wall of its alcove.
for a in A:
 if 'Machine_Demontee' in a['label']:
  t=copy.deepcopy(a['transform']);t['location']['x']+=-5663-a['bounds']['max']['x'];apply(a,t);a['bounds']=call('get_actor_bounds',{'actor':a['actor']})
movable={a['actor']['refPath'] for a in base+stacks+small};known={a['actor']['refPath'] for a in A};obs=[]
for a in json.load(open(R/'Saved/MapPolish/actors_before.json')):
 ref='/Game/FirstPerson/Lvl_FirstPerson.Lvl_FirstPerson:PersistentLevel.'+a['name'];c,e=a['bounds']
 if ref in known or not a['components'] or max(e)>2500 or min(e)<=0 or c[2]+e[2]<=61 or c[2]-e[2]>=600:continue
 b=[c[i]-e[i] for i in range(3)]+[c[i]+e[i] for i in range(3)]
 structural=any(w in a['label'].lower() for w in ['paroi','montant','imposte','mur','seuil'])
 obs.append((a['label'],b,0 if structural else 8))
for a in A:
 if a['actor']['refPath'] in movable or any(s in a['label'] for s in ['_Titre','Eclairage']):continue
 b=a['bounds'];obs.append((a['label'],[b['min'][k] for k in 'xyz']+[b['max'][k] for k in 'xyz'],8))
def keep(name,x1,y1,x2,y2):obs.append(('PASSAGE_'+name,[x1,y1,60,x2,y2,350],8))
keep('atelier',-5910,6380,-5600,6820)
for x in [-1704.32,-104.32]:keep('eau_cote',x-110,1950,x+260,2390) if x<-1000 else keep('eau_cote',x-260,1950,x+110,2390)
keep('eau_nord',-1329.32,2500,-879.32,2820)
for x in [95.68,1295.68]:keep('distribution_cote',x-240,3400,x+240,3740)
keep('distribution_sud',725.68,3120,1065.68,3420)
keep('batteries',-4685,7750,-4235,8080)
keep('oxygene',4800,6480,5100,6920)
keep('air',4025,8050,4475,8380)
keep('reacteur',-1507.68,12600,-1057.68,12970)
keep('injection',60,10835,360,11285)
def collision(b,v,margin=0):return all(b[i]<v[i+3]+margin and b[i+3]>v[i]-margin for i in range(3))
checks=[];placed=[]
for a in sorted(base+small,key=lambda a: size(a)[0]*size(a)[1],reverse=True):
 name,cx,cy,rx,ry=room(a);sx,sy,sz=size(a);x0,y0,z0=center(a);xmin,xmax=cx-rx,cx+rx;ymin,ymax=cy-ry,cy+ry
 candidates=[]
 for y in range(math.ceil(ymin+sy/2+3),math.floor(ymax-sy/2-3)+1,10):
  candidates.extend([(xmin+sx/2+3,y,'west'),(xmax-sx/2-3,y,'east')])
 for x in range(math.ceil(xmin+sx/2+3),math.floor(xmax-sx/2-3)+1,10):
  candidates.extend([(x,ymin+sy/2+3,'south'),(x,ymax-sy/2-3,'north')])
 candidates.sort(key=lambda p:(p[0]-x0)**2+(p[1]-y0)**2)
 found=None
 for x,y,side in candidates:
  b=[x-sx/2,y-sy/2,60,x+sx/2,y+sy/2,60+sz]
  if any(collision(b,v,margin) for n,v,margin in obs):continue
  # A stack's footprint must remain inside the base footprint.
  found=(x,y,side,b);break
 if found is None:
  # Leave a clear secondary storage row when all wall bays are occupied.
  # Only small props may use it, and it stays within 120 cm of the wall.
  if a in base:
   for support,side in placed:
    if any(parents[st['label']]==support['label'] for st in stacks):continue
    pb=support['bounds'];px,py,pz=center(support);ps=size(support)
    if ps[0]+.1<sx or ps[1]+.1<sy or pb['max']['z']+1+sz>480:continue
    x=px;y=py
    if side=='west':x=xmin+sx/2+3
    elif side=='east':x=xmax-sx/2-3
    elif side=='south':y=ymin+sy/2+3
    else:y=ymax-sy/2-3
    # Supports must be in the same room and contain the entire footprint.
    if room(support)[0]!=name or x-sx/2<pb['min']['x']-.1 or x+sx/2>pb['max']['x']+.1 or y-sy/2<pb['min']['y']-.1 or y+sy/2>pb['max']['y']+.1:continue
    bottom=pb['max']['z']+1;b=[x-sx/2,y-sy/2,bottom,x+sx/2,y+sy/2,bottom+sz]
    if any(collision(b,v,margin) for n,v,margin in obs if n!=support['label']):continue
    found=(x,y,side,b);break
   if found is None:raise RuntimeError('No wall or supported stacking bay for '+a['label'])
  for x,y,side in ([] if found else candidates):
   inward={'west':(90,0),'east':(-90,0),'south':(0,90),'north':(0,-90)}[side];x+=inward[0];y+=inward[1];b=[x-sx/2,y-sy/2,60,x+sx/2,y+sy/2,60+sz]
   if not any(collision(b,v,margin) for n,v,margin in obs):found=(x,y,side,b);break
 if found is None:raise RuntimeError('No peripheral bay for '+a['label'])
 x,y,side,b=found;t=copy.deepcopy(a['transform']);t['location']['x']+=x-x0;t['location']['y']+=y-y0;t['location']['z']+=b[2]-a['bounds']['min']['z'];apply(a,t)
 a['bounds']={'min':dict(zip('xyz',b[:3])),'max':dict(zip('xyz',b[3:]))};obs.append((a['label'],b,8));
 if a in base:placed.append((a,side))
 checks.append({'label':a['label'],'room':name,'wall':side,'bounds':b,'wall_gap':min(b[0]-xmin,xmax-b[3],b[1]-ymin,ymax-b[4])})
 # Stack crates sit on the support surface instead of intersecting it.
 for s in [s for s in stacks if parents[s['label']]==a['label']]:
  sb=s['bounds'];ss=size(s);sc=center(s);t=copy.deepcopy(s['transform']);t['location']['x']+=x-sc[0];t['location']['y']+=y-sc[1];t['location']['z']+=b[5]+1-sb['min']['z'];apply(s,t)
  s['bounds']=call('get_actor_bounds',{'actor':s['actor']});sb=s['bounds'];obs.append((s['label'],[sb['min'][k] for k in 'xyz']+[sb['max'][k] for k in 'xyz'],0))
(O/'packed_after.json').write_text(json.dumps(A,indent=2));(O/'wall_checks.json').write_text(json.dumps(checks,indent=2));print('Wall-aligned base containers',len(base),'accessories',len(small),'stacks',len(stacks),flush=True)
