from pathlib import Path
import json,math,re
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'Saved/Corridors';P=json.load(open(OUT/'plan.json'));A=json.load(open(ROOT/'Saved/MapPolish/actors_before.json'));BY={a['label']:a for a in A};rows=[]
def rot(x,y,a):
 a=math.radians(a);return x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)
def native(rid,label,source,center,angle=0,scale=(1,1,1),collision=True):
 a=BY[source];d=[(a['location'][i]-a['bounds'][0][i])*scale[i]for i in range(3)];dx,dy=rot(d[0],d[1],angle);yaw=float(re.search(r'yaw: ([-\d.]+)',a['rotation']).group(1))+angle
 rows.append({'label':'C4_'+rid+'_Salle_'+label,'asset':a['components'][0]['mesh'],'location':[center[0]+dx,center[1]+dy,center[2]+d[2]],'yaw':yaw,'scale':scale,'collision':collision,'materials':a['components'][0]['materials'],'variant':rid,'folder':'RDC/Quatre_Liaisons/'+rid+'/Salle_Transition/Habillage'})
for r in P['routes']:
 rid=r['id'];c=r['corner'];rx=r['room_width'];ry=r['room_depth'];h=r['room_height'];d1=[r['corner'][i]-r['start'][i]for i in range(2)];d2=[r['end'][i]-r['corner'][i]for i in range(2)];l1=math.hypot(*d1);l2=math.hypot(*d2);d1=[x/l1 for x in d1];d2=[x/l2 for x in d2];unused=[d1[i]-d2[i]for i in range(2)]
 angle=math.degrees(math.atan2(d1[1],d1[0]));along=rx if abs(d1[0])>.5 else ry;across=ry if abs(d1[0])>.5 else rx;sx=(along-140)/2600;sy=(across-120)/1200;sz=.70 if rid!='SW'else.55;clear=h-479*sz
 for label in ['top_01','top_02','top_03','top_04','top_5']:
  a=BY[label];p=a['location'];dx,dy=rot((p[0]+3050)*sx,(p[1]+1200)*sy,angle);yaw=float(re.search(r'yaw: ([-\d.]+)',a['rotation']).group(1))+angle
  rows.append({'label':f'C4_{rid}_Salle_Voute_{label}','asset':a['components'][0]['mesh'],'location':[c[0]+dx,c[1]+dy,60+clear+(p[2]-300)*sz],'yaw':yaw,'scale':[sx,sy,sz],'collision':False,'materials':a['components'][0]['materials'],'variant':rid,'folder':f'RDC/Quatre_Liaisons/{rid}/Salle_Transition/Habillage'})
 # Three panels on the unused north/south wall; the two door axes stay unobstructed.
 for i,u in enumerate([-400,0,400]if rx>=1400 else[-300,100,400]):
  source=('wall_7'if unused[1]>0 else'wall_8')
  native(rid,'Panneau_Fond_'+str(i),source,[c[0]+u,c[1]+unused[1]*(ry/2-25),185])
 # Console bays along the unused east/west side and one higher industrial service panel.
 for i,u in enumerate([-300,300]):
  source='wall_9'if unused[0]>0 else'wall_5'
  native(rid,'Console_Laterale_'+str(i),source,[c[0]+unused[0]*(rx/2-115),c[1]+u,185],90)
 source='wall_attachment_mr'
 if source in BY:
  native(rid,'Reseau_Haut',source,[c[0]+unused[0]*(rx/2-70),c[1],470],90,scale=(.8,.8,.8),collision=False)
json.dump(rows,open(OUT/'room_detail_plan.json','w'),indent=2)
script='''import json

def spawn(row):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset",json.dumps({"asset_path":row["asset"],"name":row["label"],"xform":{"location":dict(zip(["x","y","z"],row["location"])),"rotation":{"pitch":0,"yaw":row["yaw"],"roll":0},"scale":dict(zip(["x","y","z"],row["scale"]))},"parent":{"refPath":""},"snap_to_ground":False}))["returnValue"]
def folder(actor,path):
 return execute_tool("editor_toolset.toolsets.scene.SceneTools.set_actor_folder",json.dumps({"actor":actor,"folder_path":path}))
def root(actor):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.get_root_component",json.dumps({"actor":actor}))["returnValue"]
def set_props(component,values):
 return execute_tool("editor_toolset.toolsets.object.ObjectTools.set_properties",json.dumps({"instance":component,"values":json.dumps(values)}))["returnValue"]
def run():
 created=[]
 for row in ROWS:
  a=spawn(row);folder(a,row["folder"])
  values={}
  if not row["collision"]:values["BodyInstance"]={"CollisionEnabled":"NoCollision"}
  mats=[]
  for material in row["materials"]:
   if "/MI_Emissive_"in material:
    name="MI_"+row["variant"]+"_Veilleuse";material="/Game/FirstPerson/Corridors_20261103/"+name+"."+name
   mats.append({"refPath":material})
  values["OverrideMaterials"]=mats
  if not set_props(root(a),values):raise RuntimeError("Properties failed")
  created.append({"actor":a,"label":row["label"]})
 return {"created":created}
'''.replace('ROWS',repr(rows))
json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/corridors_room_details.json','w'));print('Room details:',len(rows))
