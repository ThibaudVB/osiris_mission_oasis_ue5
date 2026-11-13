"""Capture the closed hand around the handle from two sides, plus the full stance."""
import unreal, pathlib, time, json, traceback
from editor_toolset.toolsets.object import ObjectTools

ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'Saved/InventoryDrop/Grip'
OUT.mkdir(parents=True,exist_ok=True)
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old_settings=ObjectTools.get_properties(settings,['PlayNumberOfClients','RunUnderOneProcess','bLaunchSeparateServer','PlayNetMode'])
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':1,'RunUnderOneProcess':True,'bLaunchSeparateServer':False,'PlayNetMode':0}))
world=unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world.get_world_settings().set_editor_property('default_game_mode',unreal.GameModeBase.static_class())
floor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-50))
floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(unreal.Vector(100,100,1))
actors.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,110))
human=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
pickup=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit')
P={'wall':time.monotonic(),'shots':set(),'done':False}


def spawn(w,cls,pos):
    api=unreal.get_default_object(unreal.GameplayStatics.static_class());tr=unreal.Transform(location=pos)
    actor=api.call_method('BeginDeferredActorSpawnFromClass',(w,cls,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    return api.call_method('FinishSpawningActor',(actor,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))


def finish(error=None):
    if P['done']:return
    P['done']=True
    (OUT/'report.json').write_text(json.dumps({'passed':error is None,'error':error,'captures':sorted(P['shots'])},indent=2))
    unreal.unregister_slate_post_tick_callback(grip_capture_handle)
    level.editor_request_end_play()
    ObjectTools.set_properties(settings,old_settings)


def tick(dt):
    try:
        assert time.monotonic()-P['wall']<150,'Preview timeout'
        w=editor.get_game_world();pc=unreal.GameplayStatics.get_player_controller(w,0) if w else None
        if not pc:return
        if 'pawn' not in P:
            old=unreal.GameplayStatics.get_player_pawn(w,0);pawn=spawn(w,human,unreal.Vector(0,0,110));pc.possess(pawn)
            if old:old.destroy_actor()
            P.update(pawn=pawn,pickup=spawn(w,pickup,unreal.Vector(30,0,0)),camera=spawn(w,unreal.CameraActor,unreal.Vector(180,-180,100)),start=unreal.GameplayStatics.get_time_seconds(w))
            pc.set_view_target_with_blend(P['camera'],0)
            unreal.SystemLibrary.execute_console_command(w,'viewmode unlit',pc)
            return
        pawn=P['pawn'];t=unreal.GameplayStatics.get_time_seconds(w)-P['start']
        if t>1 and 'picked' not in P:
            assert pawn.get_editor_property('NearbyPickup')==P['pickup']
            pawn.call_method('Server_Interact');P['picked']=True
        case=pawn.get_component_by_class(unreal.OsirisMedkitCarryComponent).get_editor_property('carried_medkit')
        phase=int(t/3)
        if phase<1:return
        if phase>3:finish();return
        name={1:'grip_front',2:'grip_back',3:'full_stance'}[phase]
        target=case.get_world_location()+unreal.Vector(0,0,-2) if phase<3 else pawn.get_actor_location()+unreal.Vector(0,0,-10)
        offset={1:unreal.Vector(45,-50,12),2:unreal.Vector(-45,-50,10),3:unreal.Vector(330,-330,10)}[phase]
        cam=P['camera'];pos=target+offset
        cam.set_actor_location(pos,False,False);cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos,target),True)
        cam.get_component_by_class(unreal.CameraComponent).set_field_of_view(35 if phase<3 else 45)
        if t%3>1 and name not in P['shots']:
            unreal.SystemLibrary.execute_console_command(w,'HighResShot 1100x1000 filename="'+str(OUT/(name+'.png'))+'"',pc)
            P['shots'].add(name)
    except Exception:finish(traceback.format_exc())


unreal.EditorPythonScripting.set_keep_python_script_alive(True)
grip_capture_handle=unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
