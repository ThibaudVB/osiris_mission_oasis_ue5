"""Two-player PIE: grip, standing/crouched drops, recovery by another player, fuse, empty G, flashlight."""
import unreal, pathlib, json, time, re, traceback
from editor_toolset.toolsets.object import ObjectTools

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
OUT = ROOT / 'Saved/InventoryDrop/PIE'
OUT.mkdir(parents=True, exist_ok=True)
settings = unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.LevelEditorPlaySettings'))
old_settings = ObjectTools.get_properties(settings, ['PlayNumberOfClients','RunUnderOneProcess','ServerPort','bLaunchSeparateServer','PlayNetMode'])
ObjectTools.set_properties(settings, json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'ServerPort':19874,'bLaunchSeparateServer':False,'PlayNetMode':1}))
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
world.get_world_settings().set_editor_property('default_game_mode', unreal.GameModeBase.static_class())
floor = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0,0,-50))
floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
floor.set_actor_scale3d(unreal.Vector(100,100,1))
actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0,0,110))
human = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/BP_Thibaud')
medkit_class = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Items/Medkit/BP_Medkit')
pickup_class = unreal.EditorAssetLibrary.load_blueprint_class('/Game/BP_Pickup')
S = {'wall':time.monotonic(),'rows':[],'actions':set(),'shots':set(),'done':False,'drop_samples':[]}


def spawn(w, cls, pos):
    api = unreal.get_default_object(unreal.GameplayStatics.static_class())
    tr = unreal.Transform(location=pos)
    actor = api.call_method('BeginDeferredActorSpawnFromClass',(w,cls,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    return api.call_method('FinishSpawningActor',(actor,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))


def finish(error=None):
    if S['done']: return
    S['done'] = True
    (OUT/'report.json').write_text(json.dumps({'passed':error is None,'error':error,'samples':S['rows'],'drop_samples':S['drop_samples']},indent=2))
    unreal.unregister_slate_post_tick_callback(drop_test_handle)
    level.editor_request_end_play()
    ObjectTools.set_properties(settings,old_settings)


def pickup_items(w):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w,pickup_class))


def tick(dt):
    try:
        assert time.monotonic()-S['wall'] < 300, 'PIE timeout'
        game=editor.get_game_world()
        if not game: return
        server,client=[unreal.find_object(None,re.sub(r'UEDPIE_\d+_','UEDPIE_%d_'%i,game.get_path_name())) for i in [0,1]]
        if not server or not client:return
        pcs=unreal.GameplayStatics.get_all_actors_of_class(server,unreal.PlayerController)
        if len(pcs)<2:return
        if 'spawned' not in S:
            for i,pc in enumerate(pcs):
                previous=unreal.GameplayStatics.get_player_pawn(server,i)
                pc.possess(spawn(server,human,unreal.Vector(-1000 if i==0 else 0,0,110)))
                if previous:previous.destroy_actor()
            S['pickup']=spawn(server,medkit_class,unreal.Vector(30,0,0))
            S['camera']=spawn(server,unreal.CameraActor,unreal.Vector(180,-180,120))
            pcs[0].set_view_target_with_blend(S['camera'],0)
            for w in [server,client]:unreal.SystemLibrary.execute_console_command(w,'viewmode unlit',unreal.GameplayStatics.get_player_controller(w,0))
            S['spawned']=True
            return
        owner=unreal.GameplayStatics.get_player_pawn(client,0)
        remote=unreal.GameplayStatics.get_player_pawn(server,1)
        host=unreal.GameplayStatics.get_player_pawn(server,0)
        if not owner or owner.get_class()!=human:return
        comp=owner.get_component_by_class(unreal.OsirisMedkitCarryComponent)
        remote_comp=remote.get_component_by_class(unreal.OsirisMedkitCarryComponent)
        if 'start' not in S:
            S['start']=unreal.GameplayStatics.get_time_seconds(server)
            S['lamp']=owner.get_component_by_class(unreal.OsirisFlashlightComponent).is_equipped()
        t=unreal.GameplayStatics.get_time_seconds(server)-S['start']
        phase=int(t/4)
        elapsed=t%4
        body=next(c for c in owner.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body')
        case=comp.get_editor_property('carried_medkit')
        alpha=body.get_anim_instance().get_editor_property('medkit_carry_alpha')
        cam=S['camera'];target=remote.get_actor_location()+unreal.Vector(0,-5,-10)
        pos=target+unreal.Vector(180,-180,25)
        cam.set_actor_location(pos,False,False)
        cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos,target),True)
        cam.get_component_by_class(unreal.CameraComponent).set_field_of_view(45)
        if phase not in S['actions'] and elapsed>.5:
            if phase==0:
                comp.drop_inventory_item()  # Empty inventory: no effect.
            elif phase==1:
                assert remote.get_editor_property('NearbyPickup')==S['pickup']
                remote.call_method('Server_Interact')
            elif phase==2:
                owner.character_movement.max_walk_speed=600
            elif phase==3:
                S['baseline_3']={a.get_path_name() for a in pickup_items(server)};comp.drop_inventory_item()
            elif phase==4:
                drops=pickup_items(server);assert len(drops)==1,drops
                S['dropped']=drops[0]
                host.set_actor_location(drops[0].get_actor_location()+unreal.Vector(0,0,100),False,True)
                assert host.get_editor_property('NearbyPickup')==drops[0], 'Dropped case did not overlap the other player'
                host.call_method('Server_Interact')
            elif phase==5:
                assert host.get_editor_property('HasMedKit')
                host.set_actor_location(unreal.Vector(-1000,0,110),False,True)
                S['pickup2']=spawn(server,medkit_class,remote.get_actor_location()+unreal.Vector(30,0,-90))
                assert remote.get_editor_property('NearbyPickup')==S['pickup2']
                remote.call_method('Server_Interact')
                owner.crouch()
            elif phase==6:
                assert owner.character_movement.is_crouching()
                S['baseline_6']={a.get_path_name() for a in pickup_items(server)}
                comp.drop_inventory_item()
            elif phase==7:
                owner.un_crouch()
                remote.set_actor_location(unreal.Vector(1000,0,110),False,True)
                S['fuse']=spawn(server,pickup_class,unreal.Vector(1030,0,0))
                assert 'FUSE' in str(S['fuse'].get_editor_property('ItemType')).upper()
            elif phase==8:
                assert remote.get_editor_property('HasFuse')
                S['baseline_8']={a.get_path_name() for a in pickup_items(server)}
                comp.drop_inventory_item()
            elif phase==9:
                S['count_empty']=len(pickup_items(server));comp.drop_inventory_item()
            elif phase==10:
                comp.drop_inventory_item()  # The lamp remains equipped when G has no other item.
            elif phase==11:
                assert len(pickup_items(server))==S['count_empty']
                for drop_phase in [3,6,8]:
                    zs=[r['z'] for r in S['drop_samples'] if r['phase']==drop_phase]
                    assert len(zs)>3,(drop_phase,zs)
                    if drop_phase!=6:assert zs[0]-zs[-1]>5,(drop_phase,zs)
                    assert all(b<=a+.15 for a,b in zip(zs,zs[1:])),('Rebound',drop_phase,zs)
                assert any(r['phase']==2 and r['speed']>400 for r in S['rows']), 'Run not exercised'
                assert any(r['phase']==5 and r['crouched'] for r in S['rows']), 'Crouch not exercised'
                finish()
                return
            S['actions'].add(phase)
        # Exercise locomotion with the case without moving out of the test floor.
        if phase==2:owner.add_movement_input(unreal.Vector(1,0,0),1,True)
        if phase==7 and elapsed>1.4 and 'fuse_picked' not in S:
            assert remote.get_editor_property('NearbyPickup')==S['fuse'],(str(remote.get_actor_location()),str(remote.get_editor_property('NearbyPickup')))
            remote.call_method('Server_Interact');S['fuse_picked']=True
        # Sample the full gravity arc to detect any upward rebound after release.
        if phase in [3,6,8] and phase in S['actions']:
            items=[a for a in pickup_items(server) if a.get_path_name() not in S['baseline_'+str(phase)]]
            if items:
                item=max(items,key=lambda a:a.get_actor_location().z)
                S['drop_samples'].append({'phase':phase,'time':t,'z':item.get_actor_location().z})
        if elapsed<2:return
        carried=phase in [1,2,5]
        assert comp.is_carrying()==carried and remote_comp.is_carrying()==carried,(phase,comp.is_carrying())
        assert case.get_editor_property('hidden_in_game')==(not carried)
        assert alpha>.98 if carried else alpha<.02,(phase,alpha)
        assert owner.get_component_by_class(unreal.OsirisFlashlightComponent).is_equipped()==S['lamp']
        if phase in [3,6,8,9]:
            assert 'NONE: 0' in str(owner.get_editor_property('SecondSlotItem'))
            assert not remote.get_editor_property('HasFuse') and not remote.get_editor_property('HasMedKit')
        if phase in [3,6]:
            dropped=[a for a in pickup_items(server) if a.get_class()==medkit_class]
            assert dropped
            assert any(abs(a.get_actor_location().z)<1 for a in dropped),[(a.get_name(),a.get_actor_location().z) for a in dropped]
        if phase==4:assert host.get_editor_property('HasMedKit') and not unreal.SystemLibrary.is_valid(S['dropped'])
        if phase==7:assert remote.get_editor_property('HasFuse') and owner.get_editor_property('HasFuse')
        if phase==8:
            dropped=[a for a in pickup_items(server) if a.get_class()==pickup_class]
            assert len(dropped)==1 and abs(dropped[0].get_actor_location().z)<1
            assert 'FUSE' in str(dropped[0].get_editor_property('ItemType')).upper()
            assert len(pickup_items(server))==len(pickup_items(client))
        if carried:
            assert case.get_attach_parent()==body
            assert case.get_world_transform().transform_location(unreal.Vector(0,0,-30.6213)).z>0
        row={'phase':phase,'time':t,'carrying':comp.is_carrying(),'alpha':alpha,'slot':str(owner.get_editor_property('SecondSlotItem')),'crouched':owner.character_movement.is_crouching(),'speed':owner.get_velocity().length(),'pickups_server':len(pickup_items(server)),'pickups_client':len(pickup_items(client))}
        S['rows'].append(row)
        if phase in [1,3,5,6] and phase not in S['shots']:
            unreal.SystemLibrary.execute_console_command(server,'HighResShot 1100x1000 filename="'+str(OUT/f'phase_{phase}.png')+'"',pcs[0])
            S['shots'].add(phase)
    except Exception:
        finish(traceback.format_exc())


unreal.EditorPythonScripting.set_keep_python_script_alive(True)
drop_test_handle=unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
