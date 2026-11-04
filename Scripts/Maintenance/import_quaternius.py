"""Import a curated, non-weapon subset of Quaternius' CC0 Sci-Fi Essentials."""
import unreal as u, pathlib, re, json, traceback
root=pathlib.Path(u.Paths.project_dir()); src=root/'SourceAssets/SciFi/Quaternius'
out=root/'Saved/Maintenance'; base='/Game/ThirdParty/QuaterniusSciFi'
tools=u.AssetToolsHelpers.get_asset_tools(); mel=u.MaterialEditingLibrary
names=['Prop_Barrel1','Prop_Barrel2_Closed','Prop_Barrel2_Open','Prop_Chair','Prop_Chest','Prop_Crate_Large','Prop_Crate','Prop_Desk_L','Prop_Desk_Medium','Prop_Desk_Small','Prop_HealthPack_Tube','Prop_Locker','Prop_Shelves_ThinTall','Prop_Shelves_WideShort']
report={'imports':[],'errors':[]}
def dump():(out/'quaternius_import.json').write_text(json.dumps(report,indent=2))
def imp(file,dest,name,mesh=False):
    existing=u.load_asset(dest+'/'+name)
    if existing:return existing
    t=u.AssetImportTask();t.filename=str(file);t.destination_path=dest;t.destination_name=name;t.automated=True;t.save=True
    if mesh:
        o=u.FbxImportUI();o.import_mesh=True;o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False
        o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=True;t.options=o
    tools.import_asset_tasks([t])
    return u.load_asset(dest+'/'+name)
try:
    # The OBJ companion MTL identifies the exact texture set for every FBX slot.
    materials={}
    for name in names:
        txt=(src/'Models/OBJ'/f'{name}.mtl').read_text()
        for block in txt.split('newmtl ')[1:]:
            mn=block.splitlines()[0].strip()
            if mn in materials:continue
            mat=u.load_asset(base+'/Materials/'+mn)
            if not mat:
                mat=tools.create_asset(mn,base+'/Materials',u.Material,u.MaterialFactoryNew())
                color=re.search(r'map_Kd .*?(T_[^\\\n]+\.png)',block)
                if not color:raise RuntimeError('No texture for '+mn)
                color=color.group(1);stem=re.sub(r'_(BaseColor|Dark)\.png$','',color)
                maps=[(color,'color'),(stem+'_Normal.png','normal'),(stem+'_ORM.png','orm'),(stem+'_Emissive.png','emissive')]
                for i,(file,kind) in enumerate(maps):
                    p=src/'Textures/Textures'/file
                    if not p.exists():continue
                    t=imp(p,base+'/Textures',p.stem)
                    if kind=='orm':t.set_editor_property('srgb',False);t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
                    if kind=='normal':t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
                    e=mel.create_material_expression(mat,u.MaterialExpressionTextureSample,-400,i*220);e.texture=t
                    e.sampler_type={'normal':u.MaterialSamplerType.SAMPLERTYPE_NORMAL,'orm':u.MaterialSamplerType.SAMPLERTYPE_MASKS}.get(kind,u.MaterialSamplerType.SAMPLERTYPE_COLOR)
                    if kind=='orm':
                        for channel,prop in [('R',u.MaterialProperty.MP_AMBIENT_OCCLUSION),('G',u.MaterialProperty.MP_ROUGHNESS),('B',u.MaterialProperty.MP_METALLIC)]:mel.connect_material_property(e,channel,prop)
                    else:mel.connect_material_property(e,'RGB',{'color':u.MaterialProperty.MP_BASE_COLOR,'normal':u.MaterialProperty.MP_NORMAL,'emissive':u.MaterialProperty.MP_EMISSIVE_COLOR}[kind])
                mel.recompile_material(mat)
            materials[mn]=mat
        mesh=imp(src/'Models/FBX'/f'{name}.fbx',base+'/Meshes',name,True)
        if not isinstance(mesh,u.StaticMesh):raise RuntimeError('Missing '+name)
        slots=[]
        for i,s in enumerate(mesh.static_materials):
            key=str(s.material_slot_name)
            mat=materials.get(key)
            if not mat:
                key=next((k for k in materials if key.startswith(k)),key);mat=materials.get(key)
            if not mat:raise RuntimeError('Unmapped material '+str(s.material_slot_name))
            mesh.set_material(i,mat);slots.append(key)
        report['imports'].append({'name':name,'path':mesh.get_path_name(),'slots':slots});dump()
    report['saved']=u.EditorAssetLibrary.save_directory(base,only_if_is_dirty=True,recursive=True);dump()
except Exception:
    report['errors'].append(traceback.format_exc());dump();raise
