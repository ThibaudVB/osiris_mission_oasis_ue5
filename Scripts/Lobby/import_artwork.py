"""Import supplied artwork and author static UI materials for transparent margins.

These are editor authoring operations. WBP_Lobby stores the resulting brushes;
the game never runs this script or constructs a widget hierarchy from code.
"""
import unreal as u, pathlib, json
ROOT=pathlib.Path(u.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
manifest=json.loads((ROOT/'ArtSource/LobbyUI/manifest.json').read_text())
folder='/Game/Lobby/UI/Artwork'
for row in manifest:
    path=folder+'/'+row['name']
    if not u.EditorAssetLibrary.does_asset_exist(path):
        task=u.AssetImportTask();task.set_editor_property('filename',str(ROOT/row['source']));task.set_editor_property('destination_path',folder);task.set_editor_property('destination_name',row['name']);task.set_editor_property('automated',True);task.set_editor_property('save',False)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex=u.load_asset(path);tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI);tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON);tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS);u.EditorAssetLibrary.save_loaded_asset(tex)
parentpath=folder+'/M_UI_ArtworkRegion'
if True:
    m=u.load_asset(parentpath) if u.EditorAssetLibrary.does_asset_exist(parentpath) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_UI_ArtworkRegion',folder,u.Material,u.MaterialFactoryNew());u.MaterialEditingLibrary.delete_all_material_expressions(m);m.set_editor_property('material_domain',u.MaterialDomain.MD_UI);m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    def expr(cls,x,y):return u.MaterialEditingLibrary.create_material_expression(m,cls,x,y)
    def link(a,out,b,slot):assert u.MaterialEditingLibrary.connect_material_expressions(a,out,b,slot)
    uv=expr(u.MaterialExpressionTextureCoordinate,-800,0)
    scale=expr(u.MaterialExpressionVectorParameter,-800,150);scale.set_editor_property('parameter_name','UVScale');scale.set_editor_property('default_value',u.LinearColor(1,1,0,0))
    scale_rg=expr(u.MaterialExpressionComponentMask,-650,150);scale_rg.set_editor_property('r',True);scale_rg.set_editor_property('g',True);link(scale,'',scale_rg,'')
    mul=expr(u.MaterialExpressionMultiply,-550,0);link(uv,'',mul,'A');link(scale_rg,'',mul,'B')
    offset=expr(u.MaterialExpressionVectorParameter,-550,200);offset.set_editor_property('parameter_name','UVOffset');offset.set_editor_property('default_value',u.LinearColor(0,0,0,0))
    offset_rg=expr(u.MaterialExpressionComponentMask,-450,200);offset_rg.set_editor_property('r',True);offset_rg.set_editor_property('g',True);link(offset,'',offset_rg,'')
    add=expr(u.MaterialExpressionAdd,-330,0);link(mul,'',add,'A');link(offset_rg,'',add,'B')
    tex=expr(u.MaterialExpressionTextureSampleParameter2D,-100,0);tex.set_editor_property('parameter_name','Artwork');tex.set_editor_property('texture',u.load_asset(folder+'/'+manifest[0]['name']));link(add,'',tex,'UVs')
    tint=expr(u.MaterialExpressionVectorParameter,-100,300);tint.set_editor_property('parameter_name','InkTint');tint.set_editor_property('default_value',u.LinearColor(1,1,1,1))
    final=expr(u.MaterialExpressionMultiply,150,0);link(tex,'RGB',final,'A');link(tint,'',final,'B')
    assert u.MaterialEditingLibrary.connect_material_property(final,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert u.MaterialEditingLibrary.connect_material_property(tex,'A',u.MaterialProperty.MP_OPACITY)
    u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m)
parent=u.load_asset(parentpath)
for row in manifest:
    name=row['name'].replace('T_UI_','MI_UI_');path=folder+'/'+name
    mi=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    u.MaterialEditingLibrary.set_material_instance_parent(mi,parent)
    u.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mi,'Artwork',u.load_asset(folder+'/'+row['name']))
    x0,y0,x1,y1=row['uv'];u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'UVScale',u.LinearColor(x1-x0,y1-y0,0,0));u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'UVOffset',u.LinearColor(x0,y0,0,0))
    tone={'T_UI_RightPanel':.22,'T_UI_HeaderPlate':.42,'T_UI_CrewCard':.60,'T_UI_SquareButton':.65,'T_UI_SelectorField':.75,'T_UI_ReadyButton':.75}.get(row['name'],1.0)
    u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'InkTint',u.LinearColor(tone,tone,tone,1))
    u.EditorAssetLibrary.save_loaded_asset(mi)
(OUT/'artwork_imported.json').write_text(json.dumps({'textures':len(manifest),'materials':len(manifest)+1},indent=2))
