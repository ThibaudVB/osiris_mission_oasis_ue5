import sys,pathlib,json,base64,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'MapPolish'))
import mcp_client as m
out=pathlib.Path(__file__).resolve().parents[2]/'Saved/Stairwells'
pose=json.loads(sys.argv[2])
transform={'location':dict(zip(['x','y','z'],pose[:3])),'rotation':dict(zip(['pitch','yaw','roll'],pose[3:]))}
m.call('SetCameraTransform',{'transform':transform},'EditorToolset.EditorAppToolset')
time.sleep(1)
r=m.call('CaptureViewport',{'bShowUI':False,'captureTransform':None,'annotations':None},'EditorToolset.EditorAppToolset')
r=r.get('returnValue',r)
(out/(sys.argv[1]+'.png')).write_bytes(base64.b64decode(r['image']['data']))
print('Saved',sys.argv[1])
