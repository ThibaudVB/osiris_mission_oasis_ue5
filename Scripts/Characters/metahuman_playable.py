"""Turn an assembled MetaHuman Blueprint into an Osiris lobby character.

In Unreal's Python console:
    import sys, unreal
    sys.path.insert(0, unreal.Paths.project_dir() + 'Scripts/Characters')
    from metahuman_playable import add_metahuman
    add_metahuman('/Game/MetaHumans/Alice/BP_Alice', 'Alice')
The assembled source and its MetaHuman setup remain intact.
"""
import json,pathlib,re,shutil
import unreal
import toolset_registry
from editor_toolset.toolsets.blueprint import BlueprintTools as B

PLAYER='/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter'
BASE='/Game/Characters/Player/Playable/BP_OsirisMetaHumanBase'
LOCOMOTION='/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/ABP_Unarmed_Meta'
CATALOG='/Game/Lobby/DA_CharacterData'

def components(bp):
    ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    result={}
    for handle in ss.k2_gather_subobject_data_for_blueprint(bp):
        data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
        obj=unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data,bp)
        if obj:result[obj.get_name().removesuffix('_GEN_VARIABLE')]=(handle,obj)
    return result

def configure_owner_visibility(bp):
    """Show the complete MetaHuman, including the head, and hide mannequin layers."""
    all_components=components(bp)
    if 'Body' not in all_components:return
    for name,(_,obj) in all_components.items():
        if isinstance(obj,(unreal.SkeletalMeshComponent,unreal.GroomComponent)):
            mannequin=name in ['FirstPersonMesh','CharacterMesh0']
            obj.set_editor_property('owner_no_see',name=='CharacterMesh0')
            obj.set_editor_property('only_owner_see',name=='FirstPersonMesh')
            obj.set_editor_property('visible',not mannequin)
            obj.set_editor_property('hidden_in_game',mannequin)
            tags=[t for t in obj.get_editor_property('component_tags') if str(t)!='OsirisWorldBody']
            obj.set_editor_property('component_tags',tags)
        if isinstance(obj,unreal.SkeletalMeshComponent):
            obj.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)

def ensure_base():
    if unreal.EditorAssetLibrary.does_asset_exist(BASE):return unreal.load_asset(BASE)
    bp=B.create(BASE.rsplit('/',1)[0],BASE.rsplit('/',1)[1],unreal.EditorAssetLibrary.load_blueprint_class(PLAYER))
    B.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    return bp

def _check_compile(bp):
    B.compile_blueprint(bp)
    errors=[n.get_name() for g in B.list_graphs(bp) for n in unreal.BlueprintGraphEditor.get_graph_editor(g).list_nodes_with_errors()]
    if errors:raise RuntimeError('Erreurs de compilation: '+', '.join(errors))

def _compatible(mesh,anim):
    target=anim.get_editor_property('target_skeleton')
    skeleton=mesh.get_editor_property('skeleton')
    if skeleton==target:return True
    # Do not change skeleton compatibility globally: it affects every animation using it.
    for a,b in [(skeleton,target),(target,skeleton)]:
        if any(str(x)==b.get_path_name() or str(x)==str(b) for x in a.get_editor_property('compatible_skeletons')):return True
    return False

def _catalog_entry(cdo,bp,name,role,description):
    rows=cdo.get_editor_property('Characters')
    if not rows:raise RuntimeError('Catalogue vide: impossible de déduire les champs S_CharacterData.')
    class_path=bp.generated_class().get_path_name()
    if any(class_path in row.export_text() for row in rows):return None
    fields=re.findall(r'(\w+)=',rows[0].export_text())
    names={prefix:next(f for f in fields if f.startswith(prefix+'_')) for prefix in ['CharacterName','CharacterRole','Description','Portrait','CharacterClass']}
    values={'CharacterName':f'INVTEXT({json.dumps(name,ensure_ascii=False)})','CharacterRole':f'INVTEXT({json.dumps(role,ensure_ascii=False)})','Description':f'INVTEXT({json.dumps(description,ensure_ascii=False)})','Portrait':'None','CharacterClass':json.dumps("/Script/Engine.BlueprintGeneratedClass'"+class_path+"'")}
    row=rows[0].copy()
    row.import_text('('+','.join(names[k]+'='+v for k,v in values.items())+')')
    return row

def add_metahuman(source_path,display_name,role='Survivant',description='',animation_blueprint=LOCOMOTION,register=True,destination=None):
    """Duplicate an assembled MetaHuman, configure gameplay, optionally add it to the lobby.

    A body AnimBP retargeted for that MetaHuman's skeleton is required. The shared
    MetaHuman locomotion is used by default. Incompatible skeletons are rejected.
    Imported face animation, DNA, grooms, clothing and LOD setup are preserved.
    The full MetaHuman is visible locally; inherited mannequin meshes stay hidden.
    """
    with toolset_registry.tool_raising_exceptions():
        source=unreal.load_asset(source_path)
        if not isinstance(source,unreal.Blueprint):raise ValueError('Choisir le Blueprint du MetaHuman assemblé, pas le scan ou la MetaHuman Identity.')
        src_components=components(source)
        if 'Body' not in src_components or 'Face' not in src_components:raise ValueError('Le Blueprint doit contenir les composants MetaHuman Body et Face.')
        body=src_components['Body'][1]
        anim=unreal.load_asset(animation_blueprint)
        if not isinstance(anim,unreal.AnimBlueprint) or not _compatible(body.get_editor_property('skeletal_mesh_asset'),anim):
            raise ValueError('Squelette incompatible avec les animations partagées. Retargeter ABP_Unarmed_Meta vers le Body, puis passer son chemin dans animation_blueprint.')
        # Standard assembled MetaHumans inherit gameplay BeginPlay/Tick automatically.
        # A custom implementation must already forward to its parent.
        for g in B.list_graphs(source):
            nodes=list(unreal.BlueprintGraphEditor.get_graph_editor(g).list_all_nodes())
            for n in nodes:
                if str(n.get_node_title()).replace(' ','') in ['EventBeginPlay','EventTick']:
                    then=n.find_then_pin()
                    if then.is_valid() and then.list_connected_pins() and not any(isinstance(x,unreal.K2Node_CallParentFunction) for x in nodes):
                        raise ValueError('Le MetaHuman contient un BeginPlay/Tick personnalisé sans appel au parent. Ajouter cet appel avant intégration.')
        slug=re.sub(r'[^A-Za-z0-9_]','_',display_name).strip('_')
        if not slug:raise ValueError('Nom de personnage vide ou sans caractères utilisables.')
        destination=destination or '/Game/Characters/Player/Playable/BP_Playable_'+slug
        if unreal.EditorAssetLibrary.does_asset_exist(destination):raise ValueError('Ce personnage existe déjà: '+destination)
        base=ensure_base()
        pawn=unreal.EditorAssetLibrary.duplicate_asset(source_path,destination)
        if not pawn:raise RuntimeError('Échec de duplication du MetaHuman.')
        B.set_parent(pawn,base.generated_class())
        comps=components(pawn)
        ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        mesh_handle,mesh=comps['CharacterMesh0']
        body_handle,body=comps['Body']
        if not ss.attach_subobject(mesh_handle,body_handle):raise RuntimeError('Impossible de rattacher Body au Mesh de gameplay.')
        body.set_editor_property('relative_location',unreal.Vector())
        body.set_editor_property('relative_rotation',unreal.Rotator())
        body.set_editor_property('anim_class',anim.generated_class())
        configure_owner_visibility(pawn)
        cdo=unreal.get_default_object(pawn.generated_class())
        cdo.get_editor_property('mesh').set_editor_property('anim_class',unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed'))
        try:cdo.set_editor_property('UseLiveLink',False)
        except Exception:pass
        _check_compile(pawn)
        # Validate a real constructed instance before making it selectable.
        actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        preview=actors.spawn_actor_from_class(pawn.generated_class(),unreal.Vector(0,0,-100000))
        try:
            actual_body=next(x for x in preview.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Body')
            if actual_body.anim_class!=anim.generated_class():raise RuntimeError('La construction du MetaHuman remplace son animation de locomotion.')
            preview.call_method('CacheStandingCameraTransform')
            initial=preview.get_component_by_class(unreal.CameraComponent).relative_location.copy()
            preview.call_method('UpdateCrouchCamera',(0.0,))
            if (preview.get_component_by_class(unreal.CameraComponent).relative_location-initial).length()>0.001:raise RuntimeError('La caméra ne retrouve pas sa position initiale.')
        finally:actors.destroy_actor(preview)
        unreal.EditorAssetLibrary.save_loaded_asset(pawn)
        if register:
            catalog=unreal.load_asset(CATALOG);cdo=unreal.get_default_object(catalog.generated_class())
            row=_catalog_entry(cdo,pawn,display_name,role,description)
            if row is not None:
                project=pathlib.Path(unreal.Paths.project_dir()).resolve()
                src=project/'Content/Lobby/DA_CharacterData.uasset';dst=project/'Saved/CharacterSetup/BackupBeforeFix/Content/Lobby/DA_CharacterData.uasset'
                if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
                rows=list(cdo.get_editor_property('Characters'));rows.append(row);cdo.set_editor_property('Characters',rows)
                unreal.EditorAssetLibrary.save_loaded_asset(catalog)
        unreal.log('Personnage jouable prêt: '+destination)
        return pawn
