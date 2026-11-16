"""Read-only validation of four window sections and four unchanged solid sections."""
import pathlib,json,sys,math,copy,base64
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/CircularWindows';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
P=json.load(open(O/'placements.json'));before=json.load(open(O/'actors_before.json'));meshes=json.load(open(O/'imported_meshes.json'));frame=meshes['frame']['mesh'];glass=meshes['glass']['mesh'];issues=[];rays=[];actors=[]
windows=m.call('find_actors',{'name':'VitreExtCirculaire_','tag':'','collision_channels':[]},'editor_toolset.toolsets.scene.SceneTools')['returnValue']
if len(windows)!=4:issues.append({'window_actor_count':len(windows)})
wall_refs=m.call('find_actors',{'name':'MurExtCirculaire_','tag':'','collision_channels':[]},'editor_toolset.toolsets.scene.SceneTools')['returnValue'];window_frames=0;solid_frames=0
for ref in wall_refs:
 name=m.call('get_label',{'actor':ref},'editor_toolset.toolsets.actor.ActorTools')['returnValue'];comps=m.call('get_components',{'actor':ref,'component_type':{'refPath':'/Script/Engine.StaticMeshComponent'}},'editor_toolset.toolsets.actor.ActorTools')['returnValue'];props=json.loads(m.call('get_properties',{'instance':comps[0],'properties':['StaticMesh','OverrideMaterials']},'editor_toolset.toolsets.object.ObjectTools')['returnValue']);actors.append({'actor':ref,'label':name,'properties':props})
 if props['StaticMesh']==frame:window_frames+=1
 else:
  solid_frames+=1;old=next(a for a in before if a['label']==name);old_props=json.loads(old['mesh_components'][0]['properties'])
  if old_props!=props:issues.append({'solid_wall_changed':name})
if window_frames!=4 or solid_frames!=4:issues.append({'window_frames':window_frames,'solid_frames':solid_frames})
for row in P:
 angle=157.375+row['yaw']
 def pt(radius,z):return {'x':-390+radius*math.cos(math.radians(angle)),'y':7400+radius*math.sin(math.radians(angle)),'z':z}
 for z,target in [(80,3110),(340,3110),(200,3070)]:
  r=m.call('trace_world',{'start':pt(3300,z),'end':pt(2950,z)},'editor_toolset.toolsets.scene.SceneTools').get('returnValue');radius=3300-r if r is not None else None;rays.append({'section':row['section'],'z':z,'outer_hit_radius':radius,'expected':target})
  if radius is None or abs(radius-target)>1:issues.append(rays[-1])
 # Inward ray must reach the glass, proving there is no filled convex hull across the opening.
 r=m.call('trace_world',{'start':pt(2950,200),'end':pt(3125,200)},'editor_toolset.toolsets.scene.SceneTools').get('returnValue');radius=2950+r if r is not None else None;rays.append({'section':row['section'],'z':200,'inner_hit_radius':radius,'expected':3060})
 if radius is None or abs(radius-3060)>1:issues.append(rays[-1])
for kind,row in meshes.items():
 flag=json.loads(m.call('get_properties',{'instance':row['body_setup'],'properties':['CollisionTraceFlag']},'editor_toolset.toolsets.object.ObjectTools')['returnValue'])
 if flag['CollisionTraceFlag']!='CTF_UseComplexAsSimple':issues.append({'collision_mode':kind,'value':flag})
cam=json.load(open(O/'GetCameraTransform.json'))['returnValue']
for row in P:
 t=copy.deepcopy(cam);angle=math.radians(row['yaw']);x=cam['location']['x']+390;y=cam['location']['y']-7400;t['location']['x']=-390+x*math.cos(angle)-y*math.sin(angle);t['location']['y']=7400+x*math.sin(angle)+y*math.cos(angle);t['rotation']['yaw']+=row['yaw']
 r=m.call('CaptureViewport',{'captureTransform':t,'annotations':None,'bShowUI':False},'EditorToolset.EditorAppToolset')['returnValue'];(O/('final_'+row['section']+'.png')).write_bytes(base64.b64decode(r['image']['data']))
report={'window_sections':window_frames,'solid_sections':solid_frames,'glass_actors':len(windows),'geometry':json.load(open(O/'mesh_build.json')),'rays':rays,'issues':issues,'actors':actors,'saved':False};(O/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps({'windows':window_frames,'solid':solid_frames,'glass':len(windows),'ray_checks':len(rays),'issues':issues}),flush=True)
# Keep the original repaired window in view.
m.call('SetCameraTransform',{'transform':cam},'EditorToolset.EditorAppToolset')
