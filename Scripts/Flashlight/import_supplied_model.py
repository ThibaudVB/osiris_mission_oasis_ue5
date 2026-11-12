"""Extract the supplied GLB losslessly, bake its node transforms, and author a cm OBJ.
The original GLB and embedded PBR textures remain available alongside the derived mesh.
"""
import pathlib,json,struct,math,shutil
ROOT=pathlib.Path(__file__).resolve().parents[2]
DEST=ROOT/'SourceAssets/Flashlight/Supplied';DEST.mkdir(parents=True,exist_ok=True)
SOURCE=pathlib.Path('/Users/thibaudvb/Downloads/horror_game_flashlight_download_game-ready.glb')
if SOURCE.exists():shutil.copy2(SOURCE,DEST/SOURCE.name)
else:SOURCE=DEST/SOURCE.name
data=SOURCE.read_bytes();length=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+length]);offset=20+length
blen,btype=struct.unpack_from('<II',data,offset);blob=data[offset+8:offset+8+blen]
FMT={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'};WIDTH={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(index):
    a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']];fmt='<'+FMT[a['componentType']]*WIDTH[a['type']]
    size=struct.calcsize(fmt);start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',size)
    return [struct.unpack_from(fmt,blob,start+i*stride) for i in range(a['count'])]
def identity():return [1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
def multiply(a,b):return [sum(a[k*4+r]*b[c*4+k] for k in range(4)) for c in range(4) for r in range(4)]
def point(m,p,w):return tuple(sum(m[c*4+r]*p[c] for c in range(3))+m[12+r]*w for r in range(3))
parts=[]
def walk(index,parent):
    node=doc['nodes'][index];m=multiply(parent,node.get('matrix',identity()))
    if 'mesh' in node:
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            assert primitive.get('mode',4)==4
            attrs=primitive['attributes'];positions=[point(m,p,1) for p in read(attrs['POSITION'])]
            normals=[point(m,n,0) for n in read(attrs['NORMAL'])];uvs=read(attrs['TEXCOORD_0']);indices=[x[0] for x in read(primitive['indices'])]
            parts.append((positions,normals,uvs,indices))
    for child in node.get('children',[]):walk(child,m)
for root in doc['scenes'][doc.get('scene',0)]['nodes']:walk(root,identity())
all_positions=[p for ps,_,_,_ in parts for p in ps];xmin=min(p[0] for p in all_positions);xmax=max(p[0] for p in all_positions)
scale=22.0/(xmax-xmin);grip_x=xmin+.325*(xmax-xmin)
lines=['mtllib SM_HorrorFlashlight.mtl','o SM_HorrorFlashlight','s 1'];vertices=[];normals=[];uvs=[];triangles=[]
for ps,ns,ts,ids in parts:
    base=len(vertices)
    for p,n,uv in zip(ps,ns,ts):
        # Authored UE axes: lens +X, source +Y becomes UE +Z; compensate OBJ import Y.
        vertices.append(((p[0]-grip_x)*scale,p[2]*scale,p[1]*scale))
        normal=(n[0],n[2],n[1]);size=math.sqrt(sum(v*v for v in normal));normals.append(tuple(v/size for v in normal));uvs.append((uv[0],1.0-uv[1]))
    for i in range(0,len(ids),3):triangles.append(tuple(base+j+1 for j in ids[i:i+3]))
for p in vertices:lines.append('v '+' '.join(f'{v:.9f}' for v in p))
for uv in uvs:lines.append('vt '+' '.join(f'{v:.9f}' for v in uv))
for n in normals:lines.append('vn '+' '.join(f'{v:.9f}' for v in n))
lines.append('usemtl Flashlight')
for ids in triangles:
    a,b,c=[vertices[i-1] for i in ids];ab=[b[j]-a[j] for j in range(3)];ac=[c[j]-a[j] for j in range(3)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
    if sum(cross[j]*normals[ids[0]-1][j] for j in range(3))<0:ids=tuple(reversed(ids))
    lines.append('f '+' '.join(f'{i}/{i}/{i}' for i in ids))
(DEST/'SM_HorrorFlashlight.obj').write_text('\n'.join(lines)+'\n')
(DEST/'SM_HorrorFlashlight.mtl').write_text('newmtl Flashlight\nKd 0.2 0.2 0.2\n')
texture_names=['BaseColor','ORM','Emissive','Normal'];textures={}
for name,entry in zip(texture_names,doc['images']):
    view=doc['bufferViews'][entry['bufferView']];ext='.png' if entry['mimeType']=='image/png' else '.jpg';filename='T_HorrorFlashlight_'+name+ext
    start=view.get('byteOffset',0);(DEST/filename).write_bytes(blob[start:start+view['byteLength']]);textures[name]=filename
extras=doc['asset'].get('extras',{})
(DEST/'ATTRIBUTION.md').write_text('# Flashlight model\n\n'+extras.get('title','Flashlight')+'\n\nAuthor: '+extras.get('author','')+'\n\nLicense: '+extras.get('license','')+'\n\nSource: '+extras.get('source','')+'\n\nImported from the GLB supplied by the project owner. Geometry was resized to 22 cm and its grip pivot adjusted; the original GLB and textures are preserved.\n')
(DEST/'manifest.json').write_text(json.dumps({'source':SOURCE.name,'length_cm':22,'lens_axis':'+X','top_axis':'+Z','triangles':len(triangles),'textures':textures,'asset_attribution':extras},indent=2))
print(json.dumps({'length_cm':22,'triangles':len(triangles),'textures':textures}))
