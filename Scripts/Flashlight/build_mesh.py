"""Original low-poly right-angle service flashlight; centimetres, lens +X, head +Z."""
import math,pathlib,json
ROOT=pathlib.Path(__file__).resolve().parents[2];OUT=ROOT/'SourceAssets/Flashlight';OUT.mkdir(parents=True,exist_ok=True)
vertices=[];normals=[];uvs=[];faces=[]
def face(points,normal,material):
    start=len(vertices)+1
    for p in points:
        vertices.append(p);normals.append(normal)
        axis=max(range(3),key=lambda j:abs(normal[j]));indices=[j for j in range(3) if j!=axis];uvs.append((p[indices[0]]*.1,p[indices[1]]*.1))
    for i in range(1,len(points)-1):faces.append((material,(start,start+i,start+i+1)))
def cylinder(axis,lo,hi,radius,center,material,segments=40):
    def pos(t,a):
        u,v=radius*math.cos(a),radius*math.sin(a)
        return (center[0]+t,center[1]+u,center[2]+v) if axis=='X' else (center[0]+u,center[1]+v,center[2]+t)
    for i in range(segments):
        a=math.tau*i/segments;b=math.tau*(i+1)/segments;mid=(a+b)/2
        normal=(0,math.cos(mid),math.sin(mid)) if axis=='X' else (math.cos(mid),math.sin(mid),0)
        face([pos(lo,a),pos(lo,b),pos(hi,b),pos(hi,a)],normal,material)
    for t,sign in [(lo,-1),(hi,1)]:
        normal=(sign,0,0) if axis=='X' else (0,0,sign)
        pts=[pos(t,math.tau*i/segments) for i in range(segments)]
        if sign<0:pts.reverse()
        face(pts,normal,material)
# Handle, non-slip rings, bottom cap and right-angle optical head.
cylinder('Z',-6.5,7.0,1.6,(0,0,0),'Body')
for z in [-5,-3.7,-2.4,-1.1,0.2,1.5,2.8,4.1]:cylinder('Z',z,z+.22,1.78,(0,0,0),'Grip')
cylinder('Z',-7.1,-6.2,1.9,(0,0,0),'Trim')
cylinder('Z',5.6,6.2,1.85,(0,0,0),'Trim')
cylinder('X',-1.7,3.3,2.85,(0,0,7.3),'Body')
cylinder('X',2.8,3.55,3.0,(0,0,7.3),'Grip')
cylinder('X',3.5,3.8,2.7,(0,0,7.3),'Trim')
cylinder('X',3.8,3.86,2.32,(0,0,7.3),'Lens')
cylinder('X',-1.95,-1.65,.8,(0,0,7.3),'Button')
# OBJ importer flips Y; compensate, then correct winding against authored normals.
lines=['mtllib SM_OsirisFlashlight.mtl','o SM_OsirisFlashlight']
for x,y,z in vertices:lines.append(f'v {x:.6f} {-y:.6f} {z:.6f}')
for x,y,z in normals:lines.append(f'vn {x:.6f} {-y:.6f} {z:.6f}')
for u,v in uvs:lines.append(f'vt {u:.6f} {v:.6f}')
lines.append('s 1')
last=None
for material,ids in faces:
    if material!=last:lines.append('usemtl '+material);last=material
    a,b,c=[(vertices[i-1][0],-vertices[i-1][1],vertices[i-1][2]) for i in ids]
    ab=[b[j]-a[j] for j in range(3)];ac=[c[j]-a[j] for j in range(3)]
    cross=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
    n=normals[ids[0]-1];n=(n[0],-n[1],n[2])
    if sum(cross[j]*n[j] for j in range(3))<0:ids=tuple(reversed(ids))
    lines.append('f '+' '.join(f'{i}/{i}/{i}' for i in ids))
mtl=[]
for name,color in {'Body':(.045,.065,.07),'Grip':(.012,.016,.018),'Trim':(.4,.45,.48),'Lens':(.6,.85,1),'Button':(.12,.3,.5)}.items():
    mtl.extend(['newmtl '+name,'Kd '+' '.join(str(v) for v in color),'Ks 0.2 0.2 0.2','Ns 60',''])
(OUT/'SM_OsirisFlashlight.mtl').write_text('\n'.join(mtl))
p=OUT/'SM_OsirisFlashlight.obj';p.write_text('\n'.join(lines)+'\n')
(OUT/'manifest.json').write_text(json.dumps({'original_asset':True,'units':'cm','lens_direction':'+X','head_direction':'+Z','triangles':len(faces),'file':p.name},indent=2))
print(p)
