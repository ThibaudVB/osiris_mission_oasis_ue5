"""Clear two pre-existing obstacles from maintenance access and audit the result."""
import unreal as u, pathlib, json
R=pathlib.Path(u.Paths.project_dir());O=R/'Saved/Maintenance'
ats=u.get_editor_subsystem(u.EditorActorSubsystem);actors=ats.get_all_level_actors();by={a.get_actor_label():a for a in actors}
result={'clearance_changes':[],'actors':[]}
for label,x,y in [('RDCP_04_Logistique_01490_Conteneur',-920,2600),('SF_Atelier_Siege',-6050,6750)]:
    a=by[label];p=a.get_actor_location();o,e=a.get_actor_bounds(False)
    result['clearance_changes'].append({'label':label,'before':[p.x,p.y,p.z],'target_bounds_center':[x,y]})
    a.set_actor_location(u.Vector(p.x+x-o.x,p.y+y-o.y,p.z),False,False)
for a in actors:
    if not a.get_actor_label().startswith('MNT_'):continue
    o,e=a.get_actor_bounds(False);c=a.get_component_by_class(u.StaticMeshComponent)
    result['actors'].append({'label':a.get_actor_label(),'path':a.get_path_name(),'mesh':c.static_mesh.get_path_name() if c and c.static_mesh else None,'bounds':[o.x-e.x,o.y-e.y,o.z-e.z,o.x+e.x,o.y+e.y,o.z+e.z]})
result['actor_count']=len(result['actors'])
result['saved']=u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
(O/'final.json').write_text(json.dumps(result,indent=2))
u.log('MAINTENANCE FINAL SAVED '+str(result['actor_count']))
