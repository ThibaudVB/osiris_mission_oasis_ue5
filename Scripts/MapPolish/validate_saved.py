"""Read-only collision validation of the saved polished level."""
import unreal,json,os,math
OUT=os.path.join(unreal.Paths.project_saved_dir(),'MapPolish');P=json.load(open(os.path.join(OUT,'plan_final.json')))
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def point(row,u,v,z):
 a=math.radians(row['yaw']);c=math.cos(a);s=math.sin(a);p=row['location']
 return unreal.Vector(p[0]+c*u-s*v,p[1]+s*u+c*v,60+z)
def trace(start,end):
 hit=unreal.SystemLibrary.line_trace_single(world,start,end,unreal.TraceTypeQuery.ECC_VISIBILITY,True,[],unreal.DrawDebugTrace.NONE,True)
 if not hit:return None
 d=hit.to_dict();return {'distance':d.get('distance'),'location':list(d['location'].to_tuple()),'component':str(d.get('component'))}
rows=[]
for row in P['portals']:
 checks=[]
 for u in [-42,0,42]:
  for z in [96,170]:checks.append({'kind':'passage','u':u,'z':z,'hit':trace(point(row,u,-105,z),point(row,u,45,z))})
 for u,z in [(-220,120),(220,120),(0,360)]:checks.append({'kind':'fermeture','u':u,'z':z,'hit':trace(point(row,u,-110,z),point(row,u,45,z))})
 for v in [-85,0,35]:checks.append({'kind':'sol','v':v,'hit':trace(point(row,0,v,12),point(row,0,v,-15))})
 start=point(row,0,-125,100);end=point(row,0,65,100)
 capsule=unreal.SystemLibrary.capsule_trace_single(world,start,end,42,96,unreal.TraceTypeQuery.ECC_VISIBILITY,True,[],unreal.DrawDebugTrace.NONE,True)
 checks.append({'kind':'capsule','blocked':bool(capsule),'details':str(capsule) if capsule else None})
 rows.append({'label':row['label'],'kind':row['kind'],'checks':checks})
actors=sub.get_all_level_actors();labels=[a.get_actor_label() for a in actors]
missing=[a['label'] for a in P['spawn'] if a['label'] not in labels]
report={'portals':rows,'actors':len(actors),'created_count':len(P['spawn']),'missing_actors':missing,'material':P['material'],'material_actors':[]}
for a in actors:
 if a.get_actor_label().startswith('MurExtCirculaire_'):
  report['material_actors'].append({'label':a.get_actor_label(),'materials':[m.get_path_name() for m in a.static_mesh_component.get_materials()]})
json.dump(report,open(os.path.join(OUT,'validation_saved.json'),'w'),indent=2)
unreal.log('MAP_POLISH_VALIDATION_DONE')
