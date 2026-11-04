"""Reusable station maintenance assemblies, centimetres, collision per solid part."""
import unreal as u, math, pathlib, json
ROOT=pathlib.Path(u.Paths.project_dir()); BASE='/Game/FirstPerson/Maintenance_20261104'
E=u.MaterialEditingLibrary; AT=u.AssetToolsHelpers.get_asset_tools()
def material(name,color,metal=.0,rough=.4,glow=0):
    path=BASE+'/Materials/M_'+name
    m=u.load_asset(path)
    if m:return m
    m=AT.create_asset('M_'+name,BASE+'/Materials',u.Material,u.MaterialFactoryNew())
    c=E.create_material_expression(m,u.MaterialExpressionConstant3Vector);c.constant=u.LinearColor(*color,1)
    E.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
    for v,p in [(metal,u.MaterialProperty.MP_METALLIC),(rough,u.MaterialProperty.MP_ROUGHNESS)]:
        x=E.create_material_expression(m,u.MaterialExpressionConstant);x.r=v;E.connect_material_property(x,'',p)
    if glow:
        x=E.create_material_expression(m,u.MaterialExpressionConstant3Vector);x.constant=u.LinearColor(*(v*glow for v in color),1);E.connect_material_property(x,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    E.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m);return m
M={'body':material('Ceramic',(.32,.38,.4),.55,.38),'steel':material('BrushedSteel',(.18,.22,.25),.85,.3),'dark':material('Graphite',(.018,.025,.033),.4,.52)}
themes={'REACTEUR':(.95,.22,.035),'OXYGENE':(.08,.75,.48),'EAU':(.04,.43,.95),'ELECTRICITE':(.8,.58,.08)}
for n,c in themes.items():
    M[n]=material(n,c,.45,.36);M[n+'_Glow']=material(n+'_Glow',c,.15,.3,3)
M['screen']=material('Screen',(.035,.4,.48),.15,.3,1.7)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(v):return mul(v,1/math.sqrt(sum(x*x for x in v)))
class Mesh:
    def __init__(self):self.v=[];self.t=[];self.uv=[]
    def face(self,vs):
        i=len(self.v);self.v+=vs;self.uv += [(v[0]/100+v[1]/100,v[2]/100) for v in vs]
        self.t.extend([(i,i+j,i+j+1) for j in range(1,len(vs)-1)])
    def box(self,c,d):
        x,y,z=c;a,b,h=[v/2 for v in d]
        p=[(x-a,y-b,z-h),(x+a,y-b,z-h),(x+a,y+b,z-h),(x-a,y+b,z-h),(x-a,y-b,z+h),(x+a,y-b,z+h),(x+a,y+b,z+h),(x-a,y+b,z+h)]
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face([p[i] for i in f])
    def tube(self,a,b,r,n=32):
        w=norm(tuple(y-x for x,y in zip(a,b)));v=norm(cross(w,(0,0,1) if abs(w[2])<.9 else (1,0,0)));q=cross(w,v)
        rings=[[add(c,add(mul(v,r*math.cos(i*2*math.pi/n)),mul(q,r*math.sin(i*2*math.pi/n)))) for i in range(n)]for c in [a,b]]
        for i in range(n):j=(i+1)%n;self.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]])
        self.face(list(reversed(rings[0])));self.face(rings[1])
    def lathe(self,c,profile,n=48):
        x,y,z=c
        for (r0,h0),(r1,h1) in zip(profile,profile[1:]):
            for i in range(n):
                a=i*2*math.pi/n;b=(i+1)*2*math.pi/n
                self.face([(x+r0*math.cos(a),y+r0*math.sin(a),z+h0),(x+r0*math.cos(b),y+r0*math.sin(b),z+h0),(x+r1*math.cos(b),y+r1*math.sin(b),z+h1),(x+r1*math.cos(a),y+r1*math.sin(a),z+h1)])
    def torus(self,c,R,r,n=64,m=8):
        x,y,z=c
        def p(i,j):a=2*math.pi*i/n;b=2*math.pi*j/m;return (x+(R+r*math.cos(b))*math.cos(a),y+(R+r*math.cos(b))*math.sin(a),z+r*math.sin(b))
        for i in range(n):
            for j in range(m):self.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)])
def groups():return {k:Mesh() for k in ['body','steel','dark','accent','glow','screen']}
def valve(g,x,y,z):
    g['steel'].tube((x,y,z-15),(x,y,z+20),5,16)
    g['accent'].torus((x,y,z+20),19,3,24)
    for a in [0,math.pi/2]:g['accent'].tube((x-18*math.cos(a),y-18*math.sin(a),z+20),(x+18*math.cos(a),y+18*math.sin(a),z+20),2,8)
def vessel(g,x=0,y=0,h=300,r=65):
    g['body'].lathe((x,y,0),[(0,25),(r*.45,25),(r*.8,40),(r,65),(r,h-65),(r*.8,h-40),(r*.45,h-25),(0,h-25)])
    for z in [65,h-65]:
        g['steel'].lathe((x,y,0),[(r,z-9),(r+5,z-9),(r+5,z+9),(r,z+9)])
        for i in range(12):
            a=i*math.pi/6;g['dark'].tube((x+(r+2)*math.cos(a),y+(r+2)*math.sin(a),z+9),(x+(r+2)*math.cos(a),y+(r+2)*math.sin(a),z+13),3,6)
    g['accent'].lathe((x,y,0),[(r+.4,95),(r+.4,112)])
    for dx in [-r*.65,r*.65]:g['steel'].box((x+dx,y,20),(15,r*1.7,40))
    g['steel'].tube((x,y,h-30),(x,y,h+5),13);valve(g,x,y,h+3)
    g['dark'].box((x,y-r-6,h*.56),(35,14,80));g['screen'].box((x,y-r-14,h*.56+13),(23,2,36))
    for z in [h*.56-20,h*.56-28]:g['glow'].box((x,y-r-14,z),(20,2,3))
    g['steel'].tube((x+r*.8,y-r*.5,120),(x+r*.8,y-r*.5,h-80),6,16)
def make(kind):
    g=groups()
    if kind=='PressureVessel':vessel(g)
    elif kind=='FilterBank':
        g['dark'].box((0,0,9),(235,130,18))
        for x in [-75,0,75]:vessel(g,x,0,255,29)
        for z in [60,275]:
            g['steel'].tube((-95,35,z),(95,35,z),9)
            for x in [-75,0,75]:g['steel'].tube((x,35,z),(x,0,z),7)
        g['body'].box((0,48,160),(225,28,40))
    elif kind=='PumpSkid':
        g['dark'].box((0,0,9),(250,140,18))
        for y in [-38,38]:
            g['body'].tube((-85,y,70),(45,y,70),31)
            for x in range(-75,0,10):g['steel'].tube((x,y,70),(x+4,y,70),35)
            g['accent'].tube((35,y,70),(65,y,70),37)
            g['steel'].tube((75,y,35),(75,y,135),16)
            valve(g,75,y,140)
            g['steel'].tube((60,y,70),(90,y,70),26)
        g['body'].box((-65,0,135),(75,55,40));g['screen'].box((-65,-29,137),(58,2,24))
    elif kind=='PowerCabinet':
        g['dark'].box((0,0,15),(150,90,30));g['body'].box((0,0,150),(140,80,260))
        g['dark'].box((0,-42,155),(120,4,228))
        for x in [-63,63]:g['steel'].box((x,-46,155),(6,8,240))
        for z in [42,266]:g['accent'].box((0,-47,z),(132,8,6))
        g['screen'].box((-16,-46,232),(72,4,40))
        for i in range(12):
            z=62+i*11;g['steel'].box((0,-47,z),(104,7,5));g['glow'].box((45,-52,z),(7,2,3))
        for z in [212,227,242]:g['glow'].tube((43,-45,z),(43,-49,z),4,12)
        g['steel'].box((55,-52,180),(5,12,30))
        for x in [-42,42]:g['steel'].tube((x,0,280),(x,0,305),9)
    elif kind=='Containment':
        for z in [38,470]:
            g['steel'].torus((0,0,z),265,12)
            g['glow'].torus((0,0,z+15),265,3)
        for a in [45,135,225,315]:
            a=math.radians(a);x=265*math.cos(a);y=265*math.sin(a)
            g['body'].box((x,y,254),(35,35,430));g['dark'].box((x,y,15),(70,70,30))
            g['accent'].box((x,y-19,260),(18,3,240))
        # No collision across the open service access around the existing core.
    elif kind=='ServicePipe':
        g['steel'].tube((-150,0,0),(150,0,0),12)
        for x in [-145,0,145]:g['body'].tube((x-4,0,0),(x+4,0,0),20)
        for x in [-100,100]:g['accent'].tube((x-8,0,0),(x+8,0,0),12.8)
    return g
result={}
for kind in ['PressureVessel','FilterBank','PumpSkid','PowerCabinet','Containment','ServicePipe']:
    result[kind]={}
    for key,g in make(kind).items():
        if not g.v:continue
        name='SM_'+kind+'_'+key;path=BASE+'/Meshes/'+name;mesh=u.load_asset(path)
        if not mesh:
            b=u.GeometryScriptSimpleMeshBuffers();b.vertices=[u.Vector(*v) for v in g.v];b.triangles=[u.IntVector(*v) for v in g.t];b.uv0=[u.Vector2D(*v) for v in g.uv]
            dm=u.DynamicMesh();u.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,b)
            opt=u.GeometryScriptCreateNewStaticMeshAssetOptions();opt.enable_recompute_normals=True;opt.enable_recompute_tangents=True;opt.enable_collision=True;opt.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
            ret=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opt);mesh=ret[0] if isinstance(ret,tuple) else ret
            mesh.set_material(0,M.get(key,M['steel']));u.EditorAssetLibrary.save_loaded_asset(mesh)
        result[kind][key]=mesh.get_path_name()
(ROOT/'Saved/Maintenance/equipment.json').write_text(json.dumps(result,indent=2))
u.EditorAssetLibrary.save_directory(BASE,only_if_is_dirty=True,recursive=True)
u.log('MAINTENANCE EQUIPMENT READY')
