"""Prepare the four closed L-shaped galleries, their transition rooms and native-kit placements.
No engine launch or source-map edit occurs here. Units: cm, source floor at Z=60.
"""
from pathlib import Path
import json, math, re, collections
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'Saved/Corridors'; GEOM=OUT/'Geometry';GEOM.mkdir(exist_ok=True)
A=json.load(open(ROOT/'Saved/MapPolish/actors_before.json')); BY={a['label']:a for a in A}
PACK='/Game/SciFi_Space_Station/Materials/'
ASSET='/Game/FirstPerson/Corridors_20261103'
ROUTES=json.load(open(OUT/'design_draft.json'))
SPECS={'NE':(1200,540,1600,1400,680,(.38,.70,.78)), 'NW':(1000,650,1600,1600,760,(.85,.46,.22)), 'SW':(700,420,1200,1200,560,(.38,.65,.48)), 'SE':(1200,560,1600,1400,720,(.78,.42,.30))}
MATS={'Floor':PACK+'MI_Metal_Tile_03','Shell':PACK+'MI_Concrete_01','Steel':PACK+'MI_Metal_Trim','Grille':PACK+'MI_Grate_Tiling_04','Accent':ASSET+'/MI_NE_Veilleuse'}
PLAN={'assets':[],'native':[],'lights':[],'volumes':[],'gates':[],'routes':[],'archive':[],'relocate':[],'material_variants':[]}

def rot(p,angle):
 a=math.radians(angle);return (p[0]*math.cos(a)-p[1]*math.sin(a),p[0]*math.sin(a)+p[1]*math.cos(a))
def unit(a,b):
 d=math.dist(a,b);return ((b[0]-a[0])/d,(b[1]-a[1])/d)
def rect(a,b,width):
 w=width/2
 return (min(a[0],b[0]),a[1]-w,max(a[0],b[0]),a[1]+w) if abs(a[1]-b[1])<.1 else (a[0]-w,min(a[1],b[1]),a[0]+w,max(a[1],b[1]))
def within(p,r):return r[0]-.01<p[0]<r[2]+.01 and r[1]-.01<p[1]<r[3]+.01

def add_native(label,source,center,angle=0,scale=(1,1,1),folder='',collision=True,variant=None):
 # The source bounds include baked offsets. Translate its actual centre rather than its pivot.
 src=BY[source];o=src['bounds'][0];p=src['location'];delta=[(p[i]-o[i])*scale[i] for i in range(3)];dx,dy=rot(delta,angle)
 yaw=float(re.search(r'yaw: ([-\d.]+)',src['rotation']).group(1))+angle
 PLAN['native'].append({'label':label,'asset':src['components'][0]['mesh'],'location':[center[0]+dx,center[1]+dy,center[2]+delta[2]],'yaw':yaw,'scale':scale,'folder':folder,'collision':collision,'materials':src['components'][0]['materials'],'variant':variant})

def gate(r,p,d,width,height,kind):
 rid=r['id'];angle=math.degrees(math.atan2(d[1],d[0]))-90
 PLAN['gates'].append({'route':rid,'point':list(p),'direction':list(d),'width':width,'height':height,'kind':kind,'yaw':angle})
 PLAN['native'].append({'label':f'C4_{rid}_{kind}_Cadre_{len(PLAN["gates"]):02d}','asset':'/Game/Materials/Sci_fi_hallway/Models/SM_Doorway_01','location':[p[0]+d[0]*19.95258574,p[1]+d[1]*19.95258574,226.10885620117188],'yaw':angle,'scale':[1,1,1],'folder':f'RDC/Quatre_Liaisons/{rid}/Portes','collision':True})

class Mesh:
 def __init__(self,origin):self.origin=origin;self.v=[];self.uv=[];self.faces=[]
 def quad(self,pts,uv=None):
  start=len(self.v)
  if uv is None:
   lengths=[math.dist(pts[0],pts[1]),math.dist(pts[1],pts[2])];uv=[(0,0),(lengths[0]/200,0),(lengths[0]/200,lengths[1]/200),(0,lengths[1]/200)]
  self.v.extend(pts);self.uv.extend(uv);self.faces.append(tuple(range(start,start+4)))
 def box(self,x0,y0,z0,x1,y1,z1):
  if min(x1-x0,y1-y0,z1-z0)<.01:return
  c=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
  for ids,ax in [((0,3,2,1),(0,1)),((4,5,6,7),(0,1)),((0,1,5,4),(0,2)),((1,2,6,5),(1,2)),((2,3,7,6),(0,2)),((3,0,4,7),(1,2))]:
   self.quad([c[i]for i in ids],[(c[i][ax[0]]/200,c[i][ax[1]]/200)for i in ids])
 def cylinder(self,a,b,r,sides=12):
  axis=[b[i]-a[i] for i in range(3)];length=math.dist(a,b);axis=[x/length for x in axis]
  cross=lambda u,v:(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
  helper=(0,0,1) if abs(axis[2])<.9 else (1,0,0);u=cross(axis,helper);ll=math.sqrt(sum(x*x for x in u));u=[x/ll for x in u];v=cross(axis,u)
  rings=[]
  for center in [a,b]:rings.append([tuple(center[j]+r*(math.cos(i*2*math.pi/sides)*u[j]+math.sin(i*2*math.pi/sides)*v[j])for j in range(3))for i in range(sides)])
  for i in range(sides):
   n=(i+1)%sides;self.quad([rings[0][i],rings[0][n],rings[1][n],rings[1][i]],[(i/sides*2*math.pi*r/200,0),((i+1)/sides*2*math.pi*r/200,0),((i+1)/sides*2*math.pi*r/200,length/200),(i/sides*2*math.pi*r/200,length/200)])
  for ring,reverse in [(rings[0],True),(rings[1],False)]:
   ids=list(range(sides));ids=ids[::-1]if reverse else ids
   for i in range(1,sides-1):
    pts=[ring[ids[0]],ring[ids[i]],ring[ids[i+1]]];self.quad([pts[0],pts[1],pts[2],pts[2]])
 def save(self,path):
  # UE's OBJ import flips Y; reflect Y and reverse winding in the exported right-handed mesh.
  lines=['o '+path.stem]
  for x,y,z in self.v:lines.append('v %.6f %.6f %.6f'%(x-self.origin[0],-(y-self.origin[1]),z))
  for u,v in self.uv:lines.append('vt %.6f %.6f'%(u,v))
  for face in self.faces:
   f=list(face)[::-1]
   # Explicit triangles keep OBJ import deterministic, including cylinder end caps.
   for tri in [(f[0],f[1],f[2]),(f[0],f[2],f[3])]:
    if len(set(self.v[i]for i in tri))==3:lines.append('f '+' '.join(f'{i+1}/{i+1}'for i in tri))
  path.write_text('\n'.join(lines)+'\n')

for r in ROUTES:
 rid=r['id'];W,H,RX,RY,RH,color=SPECS[rid];S=r['start'];C=r['corner'];T=r['end'];F=f'RDC/Quatre_Liaisons/{rid}';room=(C[0]-RX/2,C[1]-RY/2,C[0]+RX/2,C[1]+RY/2)
 d1=unit(S,C);d2=unit(C,T);legs=[(S,C,d1),(C,T,d2)];regions=[rect(S,C,W),rect(C,T,W),room]
 r.update(width=W,height=H,room_width=RX,room_depth=RY,room_height=RH,regions=regions);PLAN['routes'].append(r)
 meshes={key:Mesh(C)for key in MATS}
 for key in ['start','end']:
  p=r[key];d=unit(p,C);gate(r,p,d,W,max(H,650),'Raccord_'+key)
 room_entry=[C[i]-d1[i]*(RX/2 if abs(d1[0])>.5 else RY/2)for i in range(2)]
 room_exit=[C[i]+d2[i]*(RX/2 if abs(d2[0])>.5 else RY/2)for i in range(2)]
 gate(r,room_entry,d1,W,RH,'Sas_Entree');gate(r,room_exit,[-d2[0],-d2[1]],W,RH,'Sas_Sortie')
 gates=[g for g in PLAN['gates']if g['route']==rid]
 xs={x for q in regions for x in [q[0],q[2]]};ys={y for q in regions for y in [q[1],q[3]]}
 for g in gates[:2]:
  if abs(g['direction'][0])>.5:ys.update([g['point'][1]-200,g['point'][1]+200])
  else:xs.update([g['point'][0]-200,g['point'][0]+200])
 xs=sorted(xs);ys=sorted(ys);cells={}
 for i in range(len(xs)-1):
  for j in range(len(ys)-1):
   center=((xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2)
   if any(within(center,q)for q in regions):cells[i,j]=RH if within(center,room)else H
 for (i,j),h in cells.items():
  x0,x1=xs[i],xs[i+1];y0,y1=ys[j],ys[j+1]
  meshes['Floor'].box(x0,y0,36,x1,y1,60)
  meshes['Grille'].box(x0,y0,60+h,x1,y1,90+h)
  for di,dj,axis,pos,lo,hi in [(-1,0,0,x0,y0,y1),(1,0,0,x1,y0,y1),(0,-1,1,y0,x0,x1),(0,1,1,y1,x0,x1)]:
   neighbor=cells.get((i+di,j+dj));bottom=60 if neighbor is None else 60+neighbor
   if neighbor is not None and neighbor>=h:continue
   is_port=neighbor is None and any(abs(g['point'][axis]-pos)<.1 and abs((lo+hi)/2-g['point'][1-axis])<199.99 for g in gates[:2])
   if is_port:continue
   if axis==0:meshes['Shell'].box(pos-18,lo,bottom,pos+18,hi,60+h)
   else:meshes['Shell'].box(lo,pos-18,bottom,hi,pos+18,60+h)
 # Fitted portal facades, deep returns, flush thresholds and metal perimeter joints.
 for g in gates:
  p=g['point'];d=g['direction'];t=(-d[1],d[0]);h=g['height']
  def gatebox(mesh,u0,v0,z0,u1,v1,z1):
   corners=[(p[0]+t[0]*u+d[0]*v,p[1]+t[1]*u+d[1]*v)for u in [u0,u1]for v in [v0,v1]]
   mesh.box(min(x for x,y in corners),min(y for x,y in corners),60+z0,max(x for x,y in corners),max(y for x,y in corners),60+z1)
  for u0,u1 in [(-W/2,-168),(168,W/2)]:gatebox(meshes['Shell'],u0,-38,0,u1,38,332.3)
  gatebox(meshes['Shell'],-W/2,-38,332.3,W/2,38,h)
  for sign in [-1,1]:gatebox(meshes['Steel'],sign*176 if sign<0 else 168,39,0,-168 if sign<0 else 176,42,332.3)
  gatebox(meshes['Steel'],-176,39,332.3,176,42,339.3)
  gatebox(meshes['Steel'],-112,-66,-6,112,66,.6)
 # Different spacing, ceiling depths and side services for each quarter.
 for leg_index,(a,b,d) in enumerate(legs):
  length=math.dist(a,b);t=(-d[1],d[0]);angle=math.degrees(math.atan2(d[1],d[0]));spacing={'NE':500,'NW':400,'SW':450,'SE':650}[rid]
  def wp(s,v,z):return (a[0]+d[0]*s+t[0]*v,a[1]+d[1]*s+t[1]*v,z)
  room_margin=RX/2 if abs(d[0])>.5 else RY/2
  low=160 if leg_index==0 else room_margin+140;high=length-room_margin-140 if leg_index==0 else length-160
  for num,s in enumerate(range(math.ceil(low/spacing)*spacing,int(high),spacing)):
   for side in [-1,1]:
    pos=wp(s,side*(W/2-28),185);source='wall_8'if side<0 else'wall_7'
    if num%3==1 and (side<0 or rid=='SE'):source='wall_9'if side<0 else'wall_5';pos=wp(s,side*(W/2-110),185)
    add_native(f'C4_{rid}_Panneau_{leg_index}_{num}_{side}',source,pos,angle,folder=F+'/Panneaux')
   # Box-section rib: two uprights and a ceiling beam, using physical UVs.
   p=wp(s,0,0)
   if abs(d[0])>.5:
    for side in [-1,1]:meshes['Steel'].box(p[0]-6,p[1]+side*W/2-14,60,p[0]+6,p[1]+side*W/2+14,60+H)
    meshes['Steel'].box(p[0]-10,p[1]-W/2,60+H-24,p[0]+10,p[1]+W/2,60+H)
   else:
    for side in [-1,1]:meshes['Steel'].box(p[0]+side*W/2-14,p[1]-6,60,p[0]+side*W/2+14,p[1]+6,60+H)
    meshes['Steel'].box(p[0]-W/2,p[1]-10,60+H-24,p[0]+W/2,p[1]+10,60+H)
  # Deep vaulted source assemblies fit above the walkable capsule, never as blocking collision.
  usable=max(0,high-low);count=max(1,int(usable/1400));module=min(1600,usable/max(1,count)-80)
  if module>450:
   for bay in range(count):
    s=low+usable*(bay+.5)/count;mid=wp(s,0,0);sx=module/2600;sy=(W-45)/1200;clear={'NE':300,'NW':350,'SW':240,'SE':300}[rid];sz=(H-clear)/479.0
    for label in ['top_01','top_02','top_03','top_04','top_5']:
     src=BY[label];p=src['location'];local=((p[0]+3050)*sx,(p[1]+1200)*sy);dx,dy=rot(local,angle)
     yaw=float(re.search(r'yaw: ([-\d.]+)',src['rotation']).group(1))+angle
     PLAN['native'].append({'label':f'C4_{rid}_Voute_Modele_{leg_index}_{bay}_{label}','asset':src['components'][0]['mesh'],'location':[mid[0]+dx,mid[1]+dy,60+clear+(p[2]-300)*sz],'yaw':yaw,'scale':[sx,sy,sz],'folder':F+'/Voutes_du_Modele','collision':False,'materials':src['components'][0]['materials'],'variant':rid})
  # Overhead parallel services and occasional protected floor channels.
  for pipe in range({'NE':3,'NW':1,'SW':2,'SE':1}[rid]):
   v=-W/2+85+pipe*38;z=60+H-65-pipe*18
   meshes['Steel'].cylinder(wp(max(70,low-60),v,z),wp(min(length-70,high+60),v,z),12 if rid=='SW'else 16)
  # Discontinuous pools of light: no uniform fluorescent wash.
  ls={'NE':950,'NW':1050,'SW':850,'SE':1100}[rid]
  for n,s in enumerate(range(int(low+150),int(high),ls)):
   off=0 if n%2==0 else W/2-100;z=60+min(H-70,420);loc=wp(s,off,z)
   PLAN['lights'].append({'label':f'C4_{rid}_Lumiere_{leg_index}_{n}','location':loc,'color':color,'intensity':{'NE':48,'NW':42,'SW':25,'SE':46}[rid],'radius':{'NE':950,'NW':1050,'SW':800,'SE':1050}[rid],'folder':F+'/Lumieres','shadow':False})
   # A native ceiling fixture anchors each light in architecture.
   fixture=next(x for x in A if x['label'].startswith('RDCP')and 'Neon_Couloir'in x['label'])
   BY['_fixture']=fixture;add_native(f'C4_{rid}_Applique_{leg_index}_{n}','_fixture',(loc[0],loc[1],60+H-35),angle,scale=(.65,.65,.65),folder=F+'/Lumieres',collision=False,variant=rid)
  center=[(a[0]+b[0])/2,(a[1]+b[1])/2,60+H/2];ext=[abs(b[0]-a[0])/2+80,W/2+50,H/2+80]if abs(d[0])>.5 else[W/2+50,abs(b[1]-a[1])/2+80,H/2+80]
  PLAN['volumes'].append({'id':rid+f'_Leg{leg_index}','location':center,'extent':ext,'priority':25,'color':color,'room':False})
 # Transition chamber: equipment lives in the unused corner, away from the L-shaped through-route.
 unused=[-d1[0]+d2[0],-d1[1]+d2[1]];unused=[-x for x in unused]
 equip=[C[0]+unused[0]*RX*.28,C[1]+unused[1]*RY*.28]
 for i,source in enumerate(['electric','prop_3']if rid in ['NE','NW']else['prop_3','electric']):
  add_native(f'C4_{rid}_Salle_Equipement_{i}',source,(equip[0]+i*110,equip[1],170 if i==0 else 210),90*i,scale=(.55,.55,.65),folder=F+'/Salle_Transition/Equipements',collision=True,variant=rid)
 # Room gantry/raised service platform, with clear routes along both portal axes.
 for sx in [-1,1]:
  for sy in [-1,1]:meshes['Steel'].box(C[0]+sx*(RX/2-75)-18,C[1]+sy*(RY/2-75)-18,60,C[0]+sx*(RX/2-75)+18,C[1]+sy*(RY/2-75)+18,60+RH)
 meshes['Steel'].box(C[0]-RX/2+60,C[1]-20,60+RH-70,C[0]+RX/2-60,C[1]+20,60+RH-35)
 PLAN['lights'].extend([{'label':f'C4_{rid}_Salle_Key','location':[C[0]-unused[0]*220,C[1]-unused[1]*220,60+RH-140],'color':color,'intensity':85 if rid!='SW'else 55,'radius':1000,'folder':F+'/Lumieres','shadow':True},{'label':f'C4_{rid}_Salle_Secours','location':[equip[0],equip[1],270],'color':(.80,.08,.035),'intensity':18,'radius':480,'folder':F+'/Lumieres','shadow':False}])
 PLAN['volumes'].append({'id':rid+'_Salle','location':[C[0],C[1],60+RH/2],'extent':[RX/2+50,RY/2+50,RH/2+50],'priority':30,'color':color,'room':True})
 for kind,mesh in meshes.items():
  if not mesh.v:continue
  path=GEOM/f'SM_C4_{rid}_{kind}.obj';mesh.save(path)
  material=MATS[kind]if kind!='Accent'else ASSET+f'/MI_{rid}_Veilleuse'
  PLAN['assets'].append({'route':rid,'kind':kind,'asset':ASSET+'/'+path.stem,'file':str(path),'material':material,'location':[C[0],C[1],0],'folder':F+'/Architecture','bounds':[[min(v[i]for v in mesh.v)-(C[i]if i<2 else 0)for i in range(3)],[max(v[i]for v in mesh.v)-(C[i]if i<2 else 0)for i in range(3)]]})
 PLAN['material_variants'].append({'id':rid,'color':color})

# Archive only the four wall components at each exact source port (two visual, two collision).
ports=json.load(open(OUT/'ports_draft.json'))
for p in ports:
 for a in p['walls']:PLAN['archive'].append({'name':a['name'],'label':a['label'],'location':a['location'],'scale':a['scale'],'rotation':a['rotation']})
# Existing apparatus in front of two new openings is moved sideways within its own room.
for label,delta in [('RDCP_01_Energie_00395_Diagnostic',(0,-260,0)),('RDCP_03_Fluides_01231_Filtre',(-370,0,0)),('RDCP_02_Mecanique_00708_Machine_Demontee',(-360,80,0))]:
 a=BY[label];PLAN['relocate'].append({'name':a['name'],'label':label,'location':[a['location'][i]+delta[i]for i in range(3)],'original':a['location']})
json.dump(PLAN,open(OUT/'plan.json','w'),indent=2)
print({k:len(v)for k,v in PLAN.items()})
