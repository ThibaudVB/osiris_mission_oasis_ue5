"""Extract the supplied Sketchfab GLB to reproducible, centimetre-scaled source assets."""
import pathlib, struct, json, shutil, math
ROOT=pathlib.Path(__file__).resolve().parents[2]
DEST=ROOT/'SourceAssets/Medkit';DEST.mkdir(parents=True,exist_ok=True)
source=pathlib.Path('C:/Users/Thibaud/Downloads/medkit.glb')
if source.exists():shutil.copy2(source,DEST/'medkit.glb')
data=(DEST/'medkit.glb').read_bytes();size=struct.unpack_from('<I',data,12)[0]
doc=json.loads(data[20:20+size]);blob=data[28+size:]
def read(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
 fmt='<'+{5123:'H',5125:'I',5126:'f'}[a['componentType']]*{'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
 step=struct.calcsize(fmt);offset=v.get('byteOffset',0)+a.get('byteOffset',0)
 return [struct.unpack_from(fmt,blob,offset+j*v.get('byteStride',step)) for j in range(a['count'])]
p=doc['meshes'][0]['primitives'][0];a=p['attributes'];ps=read(a['POSITION']);ns=read(a['NORMAL']);uv=read(a['TEXCOORD_0'])
ids=[v[0] for v in read(p['indices'])] if 'indices' in p else list(range(len(ps)))
lo=[min(p[i] for p in ps) for i in range(3)];hi=[max(p[i] for p in ps) for i in range(3)]
scale=38/(hi[0]-lo[0]);centre=[(lo[i]+hi[i])*.5 for i in range(3)]
# The embedded OBJ mesh is Z-up; the GLB scene root only converted it to Y-up.
# Keep the original Z-up basis for UE's OBJ importer. Put the pivot in the handle.
grip=[centre[0],centre[1],hi[2]-2.8/scale]
verts=[tuple((p[i]-grip[i])*scale for i in range(3)) for p in ps]
lines=['mtllib SM_Medkit.mtl','o SM_Medkit','s 1']
lines += ['v '+' '.join(map(str,v)) for v in verts]
lines += [f'vt {u} {1-v}' for u,v in uv]
lines += ['vn '+' '.join(map(str,n)) for n in ns]
lines += ['usemtl Medkit']
for k in range(0,len(ids),3):
 tri=ids[k:k+3];v0,v1,v2=[verts[i] for i in tri]
 ab=[v1[i]-v0[i] for i in range(3)];ac=[v2[i]-v0[i] for i in range(3)]
 cross=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
 if sum(cross[i]*ns[tri[0]][i] for i in range(3))<0:tri.reverse()
 lines.append('f '+' '.join(f'{i+1}/{i+1}/{i+1}' for i in tri))
(DEST/'SM_Medkit.obj').write_text('\n'.join(lines)+'\n')
(DEST/'SM_Medkit.mtl').write_text('newmtl Medkit\nKd 1 1 1\n')
for name,img in zip(['BaseColor','SpecularGlossiness'],doc['images']):
 view=doc['bufferViews'][img['bufferView']];start=view.get('byteOffset',0)
 (DEST/f'T_Medkit_{name}.png').write_bytes(blob[start:start+view['byteLength']])
extras=doc['asset'].get('extras',{})
(DEST/'ATTRIBUTION.md').write_text('# Medkit\n\n'+ '\n\n'.join(f'{k}: {v}' for k,v in extras.items())+'\n\nSupplied GLB preserved. Derived geometry resized to 38 cm wide with pivot at carrying handle; original textures preserved.\n',encoding='utf8')
(DEST/'manifest.json').write_text(json.dumps({'width_cm':38,'height_cm':(hi[2]-lo[2])*scale,'bottom_z':min(v[2] for v in verts),'top_z':max(v[2] for v in verts),'triangles':len(ids)//3,'attribution':extras},indent=2))
print((DEST/'manifest.json').read_text())
