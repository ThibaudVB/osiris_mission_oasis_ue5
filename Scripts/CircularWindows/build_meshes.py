"""Build closed, manifold curved wall and glass meshes without boolean slivers.

OBJ import calibration: Unreal's FBX/OBJ importer flips OBJ Y, so the authoring
coordinates below explicitly compensate. Shared position indices preserve the
closed topology; separate normal indices retain clean reveal edges.
"""
import math,pathlib,json,collections
R=pathlib.Path(__file__).resolve().parents[2];OUT=R/'SourceAssets/CircularWindows';OUT.mkdir(exist_ok=True)
RI=2984.0;RO=3110.0;BASE=50.127718925476074
ANGLES=sorted(set([136.75,178.15,143.0,173.0]+[136.75+i*.5 for i in range(1,83) if 136.75+i*.5<178.15]))
class Mesh:
 def __init__(self):self.vertices=[];self.lookup={};self.normals=[];self.uv=[];self.faces=[]
 def vertex(self,p):
  key=tuple(round(x,7) for x in p)
  if key not in self.lookup:self.lookup[key]=len(self.vertices)+1;self.vertices.append(p)
  return self.lookup[key]
 def face(self,ps,ns,uv):
  # Convert to OBJ coordinates before testing winding against the desired normal.
  ps=[(x,-y,z) for x,y,z in ps];ns=[(x,-y,z) for x,y,z in ns]
  ab=[ps[1][i]-ps[0][i] for i in range(3)];ac=[ps[2][i]-ps[0][i] for i in range(3)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
  if sum(cross[i]*ns[0][i] for i in range(3))<0:ps.reverse();ns.reverse();uv=list(reversed(uv))
  ids=[]
  for p,n,t in zip(ps,ns,uv):
   vi=self.vertex(p);self.normals.append(n);self.uv.append(t);ids.append((vi,len(self.uv),len(self.normals)))
  self.faces.extend([(ids[0],ids[i],ids[i+1]) for i in range(1,len(ids)-1)])
 def write(self,name):
  edges=collections.Counter()
  for f in self.faces:
   for i in range(3):edges[tuple(sorted([f[i][0],f[(i+1)%3][0]]))]+=1
  assert all(n==2 for n in edges.values()),(name,collections.Counter(edges.values()))
  p=OUT/(name+'.obj');lines=['o '+name,'usemtl Surface','s 1']+['v %.9f %.9f %.9f'%v for v in self.vertices]+['vt %.9f %.9f'%t for t in self.uv]+['vn %.9f %.9f %.9f'%n for n in self.normals]+['f '+' '.join('%d/%d/%d'%q for q in f) for f in self.faces];p.write_text('\n'.join(lines)+'\n')
  return {'file':str(p),'vertices':len(self.vertices),'triangles':len(self.faces),'edges':len(edges),'closed_manifold':True}
def pos(r,a,z):a=math.radians(a);return (r*math.cos(a),r*math.sin(a),z)
def normal(a,sign=1):a=math.radians(a);return (sign*math.cos(a),sign*math.sin(a),0)
def band(mesh,angles,zs,ri,ro,occupied):
 for i in range(len(angles)-1):
  a,b=angles[i:i+2]
  for j in range(len(zs)-1):
   if not occupied(i,j):continue
   lo,hi=zs[j:j+2]
   for r,sign in [(ri,-1),(ro,1)]:
    ps=[pos(r,a,lo),pos(r,b,lo),pos(r,b,hi),pos(r,a,hi)];ns=[normal(a,sign),normal(b,sign),normal(b,sign),normal(a,sign)];uv=[(math.radians(q)*r/200,z/200) for q,z in [(a,lo),(b,lo),(b,hi),(a,hi)]];mesh.face(ps,ns,uv)
   for index,q,sign in [(i-1,a,-1),(i+1,b,1)]:
    if 0<=index<len(angles)-1 and occupied(index,j):continue
    theta=math.radians(q);n=(-sign*math.sin(theta),sign*math.cos(theta),0);mesh.face([pos(ri,q,lo),pos(ro,q,lo),pos(ro,q,hi),pos(ri,q,hi)],[n]*4,[(0,lo/200),((ro-ri)/200,lo/200),((ro-ri)/200,hi/200),(0,hi/200)])
   for index,z,sign in [(j-1,lo,-1),(j+1,hi,1)]:
    if 0<=index<len(zs)-1 and occupied(i,index):continue
    mesh.face([pos(ri,a,z),pos(ri,b,z),pos(ro,b,z),pos(ro,a,z)],[(0,0,sign)]*4,[(math.radians(a)*ri/200,0),(math.radians(b)*ri/200,0),(math.radians(b)*ri/200,(ro-ri)/200),(math.radians(a)*ri/200,(ro-ri)/200)])
frame=Mesh();zs=[0,110-BASE,315-BASE,350.9698486328125-BASE]
band(frame,ANGLES,zs,RI,RO,lambda i,j:not(j==1 and ANGLES[i]>=143-1e-7 and ANGLES[i+1]<=173+1e-7))
glass=Mesh();ga=[142.95]+[143+i*.5 for i in range(61)]+[173.05];band(glass,ga,[109.5-BASE,315.5-BASE],3060,3070,lambda i,j:True)
report={'frame':frame.write('SM_CircularWindow_Frame'),'glass':glass.write('SM_CircularWindow_Glass'),'inner_radius':RI,'outer_radius':RO,'base_z':BASE,'arc_degrees':[136.75,178.15],'opening_degrees':[143,173],'opening_height_world':[110,315]}
(R/'Saved/CircularWindows/mesh_build.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
