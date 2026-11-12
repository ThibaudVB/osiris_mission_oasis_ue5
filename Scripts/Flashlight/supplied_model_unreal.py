"""Import the provided flashlight geometry and its original PBR textures."""
import unreal,pathlib,json
from editor_toolset.toolsets.static_mesh import StaticMeshTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();SOURCE=ROOT/'SourceAssets/Flashlight/Supplied'
FOLDER='/Game/Characters/Player/Equipment/Flashlight/Supplied'

def texture(name,filename,normal=False,mask=False):
    path=FOLDER+'/T_HorrorFlashlight_'+name
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        task=unreal.AssetImportTask();task.set_editor_properties({'filename':str(SOURCE/filename),'destination_path':FOLDER,'destination_name':'T_HorrorFlashlight_'+name,'automated':True,'save':True})
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex=unreal.load_asset(path);assert tex,path
    if normal:
        tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property('srgb',False);tex.set_editor_property('flip_green_channel',True)
    if mask:
        tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS);tex.set_editor_property('srgb',False)
    unreal.EditorAssetLibrary.save_loaded_asset(tex);return tex

def import_mesh():
    manifest=json.loads((SOURCE/'manifest.json').read_text())
    textures={name:texture(name,filename,normal=name=='Normal',mask=name=='ORM') for name,filename in manifest['textures'].items()}
    path=FOLDER+'/M_HorrorFlashlight'
    if unreal.EditorAssetLibrary.does_asset_exist(path):material=unreal.load_asset(path)
    else:
        material=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HorrorFlashlight',FOLDER,unreal.Material,unreal.MaterialFactoryNew())
        material.set_editor_property('two_sided',True);lib=unreal.MaterialEditingLibrary
        nodes={}
        for i,(name,tex) in enumerate(textures.items()):
            node=lib.create_material_expression(material,unreal.MaterialExpressionTextureSample,-500,i*200);node.set_editor_property('texture',tex)
            if name=='Normal':node.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            if name=='ORM':node.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
            nodes[name]=node
        lib.connect_material_property(nodes['BaseColor'],'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
        lib.connect_material_property(nodes['Normal'],'RGB',unreal.MaterialProperty.MP_NORMAL)
        lib.connect_material_property(nodes['ORM'],'R',unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
        lib.connect_material_property(nodes['ORM'],'G',unreal.MaterialProperty.MP_ROUGHNESS)
        lib.connect_material_property(nodes['ORM'],'B',unreal.MaterialProperty.MP_METALLIC)
        lib.connect_material_property(nodes['Emissive'],'RGB',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        lib.recompile_material(material);unreal.EditorAssetLibrary.save_loaded_asset(material)
    path=FOLDER+'/SM_HorrorFlashlight'
    mesh=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else StaticMeshTools.import_file(FOLDER,'SM_HorrorFlashlight',str(SOURCE/'SM_HorrorFlashlight.obj'))[0]
    for i in range(len(mesh.get_editor_property('static_materials'))):mesh.set_material(i,material)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    (ROOT/'Saved/Flashlight/supplied_import.json').write_text(json.dumps({'mesh':mesh.get_path_name(),'bounds':str(mesh.get_bounds()),'textures':{k:v.get_path_name() for k,v in textures.items()},'attribution':manifest['asset_attribution']},indent=2))
    return mesh
