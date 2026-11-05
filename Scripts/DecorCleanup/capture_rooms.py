"""Capture the eight maintained rooms through Unreal's viewport MCP tool."""
import pathlib,json,sys,base64
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/DecorCleanup';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
m.SESSION=None
views=[('reacteur',[-1482,14200,240],-90),('injection',[700,10740,220],90),('oxygene',[5450,6350,220],90),('air',[4250,8200,220],90),('eau',[-200,2170,230],180),('distribution_eau',[700,3280,220],90),('atelier',[-6260,6900,230],-90),('batteries',[-4460,8000,220],90)]
meta=[]
for n,pos,yaw in views:
 t={'location':dict(zip('xyz',pos)),'rotation':{'pitch':-6,'yaw':yaw,'roll':0},'scale':{'x':1,'y':1,'z':1}}
 r=m.call('CaptureViewport',{'captureTransform':t,'annotations':None,'bShowUI':False},'EditorToolset.EditorAppToolset')['returnValue']
 (O/('final_'+n+'.png')).write_bytes(base64.b64decode(r['image']['data']));meta.append({'name':n,'transform':t});print(n,flush=True)
(O/'final_views.json').write_text(json.dumps(meta,indent=2))
# Leave a useful aisle view open in the level viewport.
m.call('SetCameraTransform',{'transform':{'location':{'x':-6260,'y':6900,'z':230},'rotation':{'pitch':-6,'yaw':-90,'roll':0},'scale':{'x':1,'y':1,'z':1}}},'EditorToolset.EditorAppToolset')
