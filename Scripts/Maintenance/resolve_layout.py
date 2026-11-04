"""Find clear nearby bays using captured bounds, without changing the editor."""
import json,pathlib,math
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/Maintenance'
s=json.loads((O/'scene.json').read_text());d=json.loads((O/'dressing.json').read_text())
def hit(a,b,m=12):return all(a[i]<b[i+3]+m and a[i+3]>b[i]-m for i in range(3))
obs=[]
for a in s:
    if not a['mesh']:continue
    b=[a['origin'][i]-a['extent'][i] for i in range(3)]+[a['origin'][i]+a['extent'][i] for i in range(3)]
    if b[5]<=65 or b[2]>=650 or max(b[3]-b[0],b[4]-b[1])>5000:continue
    obs.append((a['label'],b))
obs += [(a['name'],a['bounds']) for a in d['assemblies'] if a['kind'] not in ['Containment','ServicePipe']]
obs += [(a['label'],a['bounds']) for a in d['props']]
for name,cx,cy,rx,ry in [('Reserve_Tampon',717.32,11060,600,400),('Distribution',695.68,3570,600,400)]:
    row=next(a for a in d['assemblies'] if a['name']==name);b=row['bounds'];x,y,_=row['position'];candidates=[]
    if name=='Distribution': b=[x+(b[0]-x)*.65,y+(b[1]-y)*.65,60,x+(b[3]-x)*.65,y+(b[4]-y)*.65,60+(b[5]-60)*.65]
    for dx in range(-600,601,25):
        for dy in range(-500,501,25):
            q=[b[0]+dx,b[1]+dy,b[2],b[3]+dx,b[4]+dy,b[5]]
            if q[0]<cx-rx+35 or q[3]>cx+rx-35 or q[1]<cy-ry+35 or q[4]>cy+ry-35:continue
            if any(hit(q,p) for n,p in obs if n!=name):continue
            candidates.append((dx*dx+dy*dy,x+dx,y+dy))
    print(name,sorted(candidates)[:5])

