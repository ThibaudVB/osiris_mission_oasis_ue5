"""Check the restored head-socket camera and full MetaHuman visibility."""
import unreal,json,pathlib
from editor_toolset.toolsets.blueprint import BlueprintTools as B

def validate():
    paths=['/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter','/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud']
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);rows=[]
    for path in paths:
        bp=unreal.load_asset(path);B.compile_blueprint(bp)
        assert 'UpdateFirstPersonVisibility' not in [g.get_name() for g in B.list_graphs(bp)]
        errors=[n.get_name() for g in B.list_graphs(bp) for n in unreal.BlueprintGraphEditor.get_graph_editor(g).list_nodes_with_errors()]
        assert not errors,errors
        a=actors.spawn_actor_from_class(bp.generated_class(),unreal.Vector(0,0,-100000))
        try:
            cam=a.get_component_by_class(unreal.CameraComponent)
            assert str(cam.get_attach_socket_name())=='head'
            initial=cam.relative_location.copy();a.call_method('CacheStandingCameraTransform')
            for cycle in range(10):
                for offset in [0,5,15,30,15,5,0]:
                    a.call_method('UpdateCrouchCamera',(offset,))
                    assert (cam.relative_location-initial-unreal.Vector(offset,0,0)).length()<0.001
            visible=[]
            if path.endswith('BP_Thibaud'):
                for c in a.get_components_by_class(unreal.PrimitiveComponent):
                    if isinstance(c,(unreal.SkeletalMeshComponent,unreal.GroomComponent)):
                        if c.get_name() in ['CharacterMesh0','FirstPersonMesh']:
                            assert c.get_editor_property('hidden_in_game'),c.get_name()
                        else:
                            assert c.is_visible() and not c.owner_no_see and not c.only_owner_see,c.get_name()
                            visible.append(c.get_name())
                assert 'Body' in visible and 'Face' in visible and 'SkeletalMesh' in visible
            rows.append({'path':path,'passed':True,'camera_socket':str(cam.get_attach_socket_name()),'visible_skin_components':visible,'crouch_cycles':10})
        finally:actors.destroy_actor(a)
    (pathlib.Path(unreal.Paths.project_saved_dir())/'CharacterSetup/restored_skin_head_validation.json').write_text(json.dumps(rows,indent=2))
    return rows
if __name__=='__main__':validate()
