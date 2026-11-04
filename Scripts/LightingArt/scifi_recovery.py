"""Import official CC0 sci-fi props, build PBR materials, dress rooms, save."""
import unreal as u, pathlib, json, traceback
root=pathlib.Path(u.Paths.project_dir())
out=root/'Saved/SciFiRecovery'
out.mkdir(exist_ok=True)
base='/Game/ThirdParty/SciFiPropsCC0'
ats=u.get_editor_subsystem(u.EditorActorSubsystem)
assets=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary
report={'source':'https://3dmodelscc0.itch.io/free-cc0-scifi-props','license':'CC0','imports':[],'placed':[]}
def dump(): (out/'report.json').write_text(json.dumps(report,indent=2))
try:
    meshes={}
    for f in sorted((root/'SourceAssets/SciFi/ScifiProps').rglob('*.fbx')):
        name=f.stem; dest=base+'/'+name
        mesh=u.load_asset(dest+'/'+name)
        if not mesh:
            task=u.AssetImportTask(); task.filename=str(f); task.destination_path=dest; task.destination_name=name
            task.automated=True; task.save=True; task.replace_existing=False
            opt=u.FbxImportUI(); opt.import_mesh=True; opt.import_as_skeletal=False; opt.import_materials=False; opt.import_textures=False
            opt.static_mesh_import_data.combine_meshes=True
            opt.static_mesh_import_data.auto_generate_collision=True
            task.options=opt
            assets.import_asset_tasks([task])
            mesh=u.load_asset(dest+'/'+name)
            if not isinstance(mesh,u.StaticMesh):
                mesh=next((x for x in task.get_objects() if isinstance(x,u.StaticMesh)),None)
        if not mesh: raise RuntimeError('Missing mesh '+name)
        meshes[name]=mesh
        textures={}
        for p in sorted(f.parent.glob('*.png')):
            tex=u.load_asset(dest+'/'+p.stem)
            if not tex:
                task=u.AssetImportTask(); task.filename=str(p); task.destination_path=dest; task.automated=True; task.save=True
                assets.import_asset_tasks([task]); tex=u.load_asset(dest+'/'+p.stem)
            textures[p.stem]=tex
        mats={}
        for k,tex in textures.items():
            suffix='_Base_Color' if k.endswith('_Base_Color') else '_Color' if k.endswith('_Color') else None
            if not suffix: continue
            prefix=k[:-len(suffix)]; mn='M_'+prefix
            mat=u.load_asset(dest+'/'+mn)
            if not mat:
                mat=assets.create_asset(mn,dest,u.Material,u.MaterialFactoryNew())
                maps=[(k,u.MaterialProperty.MP_BASE_COLOR), (prefix+'_Roughness',u.MaterialProperty.MP_ROUGHNESS),(prefix+'_Metallic',u.MaterialProperty.MP_METALLIC),(prefix+'_Normal_DirectX',u.MaterialProperty.MP_NORMAL),(prefix+'_Emissive',u.MaterialProperty.MP_EMISSIVE_COLOR)]
                for i,(key,prop) in enumerate(maps):
                    t=textures.get(key)
                    if not t: continue
                    if prop in [u.MaterialProperty.MP_ROUGHNESS,u.MaterialProperty.MP_METALLIC]:t.set_editor_property('srgb',False)
                    if prop==u.MaterialProperty.MP_NORMAL:t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
                    e=mel.create_material_expression(mat,u.MaterialExpressionTextureSample,-400,i*220); e.texture=t
                    e.sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if prop==u.MaterialProperty.MP_NORMAL else u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if prop in [u.MaterialProperty.MP_ROUGHNESS,u.MaterialProperty.MP_METALLIC] else u.MaterialSamplerType.SAMPLERTYPE_COLOR
                    mel.connect_material_property(e,'RGB',prop)
                if prefix=='Glass':
                    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
                    e=mel.create_material_expression(mat,u.MaterialExpressionConstant);e.r=.22;mel.connect_material_property(e,'',u.MaterialProperty.MP_OPACITY)
                mel.recompile_material(mat)
            mats[prefix.lower().replace('_','')]=mat
        for i,slot in enumerate(mesh.static_materials):
            key=str(slot.material_slot_name).lower().replace('_','')
            match=next((v for k,v in mats.items() if k in key),next(iter(mats.values()),None))
            if match:mesh.set_material(i,match)
        report['imports'].append({'name':name,'mesh':mesh.get_path_name(),'materials':len(mats)})
        dump()
        u.EditorAssetLibrary.save_directory(dest,only_if_is_dirty=True,recursive=True)
    # Replace only the rejected props from the prior pass if any were recovered.
    for a in ats.get_all_level_actors():
        if a.get_actor_label().startswith('LA_'):
            c=a.get_component_by_class(u.StaticMeshComponent)
            if c and c.static_mesh and '/PolyHaven/' in c.static_mesh.get_path_name():ats.destroy_actor(a)
    placements=[
      ('Atelier_Console','Control_Panel',-6300,6650,0,120),('Atelier_Casier','Scifi_Locker',-6400,6800,90,205),
      ('Stockage_Casier','Scifi_Locker',-1500,2450,0,205),('Stockage_Cargo','ScifiContainer',-1000,2170,15,90),
      ('Reception_Casier','Scifi_Locker',480,3800,0,205),('Reception_Cargo','ScifiContainer',680,3800,-15,80),
      ('Pompes_Console','Control_Panel',5500,6950,90,120),('Ventilation_Generateur','ScifiGenerator',4400,8750,90,130),
      ('Atelier_Siege','ScifiChair',-6100,6650,180,105),('Stockage_Baril','ScifiBarrel',-1000,2350,0,110),
      ('Reception_Baril','ScifiBarrel',800,3800,0,110),('Pompes_Baril','ScifiBarrel',5500,7100,0,110),
    ]
    existing={a.get_actor_label() for a in ats.get_all_level_actors()}
    for label,name,x,y,yaw,height in placements:
        label='SF_'+label
        if label in existing:continue
        mesh=meshes[name]
        a=ats.spawn_actor_from_object(mesh,u.Vector(x,y,60),u.Rotator(0,yaw,0));a.set_actor_label(label)
        a.set_folder_path('RDC/SciFi_Interior_20261104')
        origin,extent=a.get_actor_bounds(False)
        s=height/max(2*extent.z,.01);a.set_actor_scale3d(u.Vector(s,s,s))
        origin,extent=a.get_actor_bounds(False)
        pos=a.get_actor_location();pos.z+=60-(origin.z-extent.z);a.set_actor_location(pos,False,False)
        c=a.get_component_by_class(u.StaticMeshComponent);c.set_collision_profile_name('BlockAll')
        report['placed'].append({'label':label,'actor':a.get_path_name(),'mesh':name,'position':[pos.x,pos.y,pos.z],'scale':s})
        dump()
    report['saved']=u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    dump()
except Exception:
    report['error']=traceback.format_exc();dump();raise
