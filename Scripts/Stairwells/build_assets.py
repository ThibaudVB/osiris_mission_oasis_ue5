"""Build reusable stair flights and locked bulkhead finishes, without loading/saving the map."""
import unreal as u, math, pathlib, json
BASE='/Game/FirstPerson/Stairwells_20261105'
E=u.MaterialEditingLibrary
AT=u.AssetToolsHelpers.get_asset_tools()
def material(name,color,metal=0,rough=.5,glow=0,pulse=False):
    path=BASE+'/M_'+name
    m=u.load_asset(path)
    if m:return m
    m=AT.create_asset('M_'+name,BASE,u.Material,u.MaterialFactoryNew())
    c=E.create_material_expression(m,u.MaterialExpressionConstant3Vector);c.constant=u.LinearColor(*color,1)
    E.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
    for value,prop in [(metal,u.MaterialProperty.MP_METALLIC),(rough,u.MaterialProperty.MP_ROUGHNESS)]:
        n=E.create_material_expression(m,u.MaterialExpressionConstant);n.r=value;E.connect_material_property(n,'',prop)
    if glow:
        n=E.create_material_expression(m,u.MaterialExpressionConstant3Vector);n.constant=u.LinearColor(*(v*glow for v in color),1)
        if pulse:
            time=E.create_material_expression(m,u.MaterialExpressionTime)
            sine=E.create_material_expression(m,u.MaterialExpressionSine);sine.set_editor_property('period',4.5)
            mul=E.create_material_expression(m,u.MaterialExpressionMultiply);mul.set_editor_property('const_b',.25)
            add=E.create_material_expression(m,u.MaterialExpressionAdd);add.set_editor_property('const_b',.75)
            result=E.create_material_expression(m,u.MaterialExpressionMultiply)
            E.connect_material_expressions(time,'',sine,'Input');E.connect_material_expressions(sine,'',mul,'A');E.connect_material_expressions(mul,'',add,'A')
            E.connect_material_expressions(add,'',result,'A');E.connect_material_expressions(n,'',result,'B');n=result
        E.connect_material_property(n,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    E.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m);return m
M={
 'steel':u.load_asset('/Game/FirstPerson/HorrorPolish_20261103/M_HP_WornSteel'),
 'floor':u.load_asset('/Game/SciFi_Space_Station/Materials/MI_Metal_Tile_03'),
 'dark':material('Graphite',(.027,.036,.045),.6,.6),
 'edge':material('SafetyAmber',(.75,.4,.055),.25,.5,.45),
 'red':material('LockRed',(.9,.015,.008),.2,.35,3,True),
 'cold':material('ColdStrip',(.32,.65,.8),.15,.35,3),
}
class Mesh:
    def __init__(self):self.v=[];self.t=[];self.uv=[]
    def face(self,pts):
        k=len(self.v);self.v.extend(pts)
        self.uv.extend([(p[0]/100+p[1]/100,p[2]/100) for p in pts])
        self.t.extend([(k,k+i,k+i+1) for i in range(1,len(pts)-1)])
    def box(self,c,d):
        x,y,z=c;a,b,h=[v/2 for v in d]
        p=[(x-a,y-b,z-h),(x+a,y-b,z-h),(x+a,y+b,z-h),(x-a,y+b,z-h),(x-a,y-b,z+h),(x+a,y-b,z+h),(x+a,y+b,z+h),(x-a,y+b,z+h)]
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face([p[i] for i in f])
    def tube(self,a,b,r=4,n=10):
        w=[b[i]-a[i] for i in range(3)];length=math.sqrt(sum(t*t for t in w));w=[t/length for t in w]
        def cross(v,q):return [v[1]*q[2]-v[2]*q[1],v[2]*q[0]-v[0]*q[2],v[0]*q[1]-v[1]*q[0]]
        v=cross(w,[0,0,1] if abs(w[2])<.9 else [1,0,0]);ll=math.sqrt(sum(t*t for t in v));v=[t/ll for t in v];q=cross(w,v)
        rings=[[tuple(c[j]+r*(v[j]*math.cos(i*2*math.pi/n)+q[j]*math.sin(i*2*math.pi/n)) for j in range(3))for i in range(n)] for c in [a,b]]
        for i in range(n):j=(i+1)%n;self.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]])
        self.face(rings[0][::-1]);self.face(rings[1])
    def save(self,name,mat):
        path=BASE+'/SM_'+name
        if u.load_asset(path):return path
        buffers=u.GeometryScriptSimpleMeshBuffers();buffers.vertices=[u.Vector(*v)for v in self.v];buffers.triangles=[u.IntVector(*t)for t in self.t];buffers.uv0=[u.Vector2D(*v)for v in self.uv]
        dm=u.DynamicMesh();u.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,buffers)
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions();opts.enable_recompute_normals=True;opts.enable_recompute_tangents=True;opts.enable_collision=True;opts.collision_mode=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts);sm=result[0]if isinstance(result,tuple)else result
        assert sm;sm.set_material(0,M[mat]);u.EditorAssetLibrary.save_loaded_asset(sm);return path
flight=Mesh();edges=Mesh();rails=Mesh()
for i in range(18):
    h=(i+1)*25+2;y=(i+.5)*1200/18
    flight.box((0,y,h/2),(300,1200/18,h))
    edges.box((0,i*1200/18+2,h+.4),(300,4,.8))
    # Dark grip ribs keep the otherwise broad treads readable.
for x in [-164,164]:
    for s in range(0,1201,200):
        z=2+450*s/1200
        rails.tube((x,s,z),(x,s,z+105),4)
    for h in [55,105]:rails.tube((x,0,h+2),(x,1200,450+h+2),4)
flight.save('Flight_18Steps','floor');edges.save('StepNosings','edge');rails.save('FlightGuardrails','steel')
for room,offset in [('A',130),('B',-170)]:
    landing=Mesh();landing.box((offset,1300,447),(800,200,10));landing.save('Landing_'+room,'floor')
    guard=Mesh()
    for low,high in [(offset-400,-164),(164,offset+400)]:
        if high-low<10:continue
        for z in [507,557]:guard.tube((low,1201,z),(high,1201,z),4)
        count=math.ceil((high-low)/100)
        for i in range(count+1):
            x=low+(high-low)*i/count;guard.tube((x,1201,452),(x,1201,557),4)
    guard.save('LandingGuard_'+room,'steel')
# The bulkhead is deliberately opaque and physically closed. Local +Y faces the room.
panel=Mesh();panel.box((0,-8,128),(228,22,256));panel.save('BulkheadSeal','dark')
locks=Mesh()
for x in [-100,100]:
    for z in [60,196]:locks.box((x,19,z),(30,12,28))
locks.box((0,20,128),(110,14,22));locks.save('LockBraces','steel')
red=Mesh()
for x in [-100,100]:
    for z in [60,196]:red.box((x,25.5,z),(17,2,4))
red.box((0,20,278),(165,4,5));red.save('LockIndicators','red')
housing=Mesh();housing.box((0,0,0),(130,20,12));housing.save('LampHousing','dark')
strip=Mesh();strip.box((0,0,-6.5),(112,12,2));strip.save('LampStrip','cold')
u.log('STAIR_ASSETS_READY')
