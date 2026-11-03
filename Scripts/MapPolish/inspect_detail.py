import unreal, json, os
out=os.path.join(unreal.Paths.project_saved_dir(),'MapPolish');sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows=[]
for a in sub.get_all_level_actors():
    if not (a.get_actor_label().startswith(('MurExt','Porte','RDCP')) or 'Doorway' in a.get_actor_label()):continue
    row={'label':a.get_actor_label(),'folder':str(a.get_folder_path()),'meshes':[]}
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.static_mesh
        if not m:continue
        b=m.get_bounding_box()
        row['meshes'].append({'path':m.get_path_name(),'bounds':[b.min.to_tuple(),b.max.to_tuple()],'collision':str(c.get_collision_enabled()),'profile':str(c.get_collision_profile_name())})
    rows.append(row)
paths=['/Game/Materials/Sci_fi_hallway/Models/SM_Doorway_01','/Game/SciFi_Space_Station/Models/SM_Space_Station_wall_19','/Game/SciFi_Space_Station/Models/SM_Space_Station_door1_2x2']
for p in paths:
 m=unreal.load_asset(p);b=m.get_bounding_box();rows.append({'asset':p,'bounds':[b.min.to_tuple(),b.max.to_tuple()]})
json.dump(rows,open(os.path.join(out,'details.json'),'w'),indent=2)
unreal.log('DETAIL_DONE')
