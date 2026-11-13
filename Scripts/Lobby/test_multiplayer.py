"""Two-player lobby: replicated roster, Ready RPCs and host-only launch."""
import unreal, pathlib, time, json, re, traceback, os
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
keys=['PlayNumberOfClients','RunUnderOneProcess','bLaunchSeparateServer','PlayNetMode','ServerPort','NewWindowWidth','NewWindowHeight']
old=ObjectTools.get_properties(settings,keys)
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'bLaunchSeparateServer':False,'PlayNetMode':1,'ServerPort':26000+(os.getpid()%5000),'NewWindowWidth':1600,'NewWindowHeight':900}))
cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Lobby/WBP_Lobby')
S={'wall':time.monotonic(),'phase':0,'samples':[],'done':False}
driver=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Developers/OsirisLobbyTests/BP_DeferredLobbyActions')
def set_ready(widget,status):
    api=unreal.get_default_object(unreal.GameplayStatics.static_class());tr=unreal.Transform()
    actor=api.call_method('BeginDeferredActorSpawnFromClass',(widget,driver,tr,unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))
    actor.set_editor_property('Controller',widget.get_owning_player());actor.set_editor_property('ReadyStatus',status)
    api.call_method('FinishSpawningActor',(actor,tr,unreal.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT))

def snapshot(w):
    w.call_method('RefreshLobbyPresentation')
    return {'network_ready':[bool(ps.get_editor_property('IsReady')) for ps in unreal.GameplayStatics.get_game_state(w).get_editor_property('player_array')],'summary':str(w.get_editor_property('TXT_Username_1').get_text()),'crew':[str(w.get_editor_property('TXT_CrewName'+str(i)).get_text()) for i in range(4)],'launch_enabled':w.get_editor_property('Btn_Lauch').get_is_enabled(),'launch_visible':str(w.get_editor_property('Btn_Lauch').get_visibility()),'ready_label':str(w.get_editor_property('TextBlock_3').get_text())}
def finish(error=None):
    if S['done']:return
    S['done']=True;unreal.unregister_slate_post_tick_callback(lobby_network_handle);level.editor_request_end_play();ObjectTools.set_properties(settings,old)
    (OUT/'multiplayer_report.json').write_text(json.dumps({'passed':error is None,'error':error,'samples':S['samples']},indent=2))
def tick(dt):
    try:
        assert time.monotonic()-S['wall']<180,'Two-player lobby timeout'
        game=editor.get_game_world()
        if not game:return
        server,client=[unreal.find_object(None,re.sub(r'UEDPIE_\d+_','UEDPIE_%d_'%i,game.get_path_name())) for i in (0,1)]
        if not server or not client:return
        sw=unreal.WidgetLibrary.get_all_widgets_of_class(server,cls,False);cw=unreal.WidgetLibrary.get_all_widgets_of_class(client,cls,False)
        if not sw or not cw:return
        host=sw[0];guest=cw[0]
        if 'start' not in S:S['start']=time.monotonic()
        t=time.monotonic()-S['start']
        if S['phase']==0 and t>8:
            h=snapshot(host);c=snapshot(guest);S['samples'].append({'host':h,'client':c})
            assert h['crew']==c['crew'] and h['crew'][1]!='EMPLACEMENT LIBRE'
            assert not h['launch_enabled'] and not c['launch_enabled']
            pcs=unreal.GameplayStatics.get_all_actors_of_class(server,unreal.PlayerController)
            S['positions']=[str(p.get_controlled_pawn().get_actor_location()) for p in pcs]
            for world in [server,client]:unreal.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages',unreal.GameplayStatics.get_player_controller(world,0))
            set_ready(guest,True);S.update(phase=1,at=t)
        elif S['phase']==1 and t-S['at']>2:
            h=snapshot(host);c=snapshot(guest);S['samples'].append({'host':h,'client':c})
            assert h['summary'].startswith('1 / 2') and c['summary'].startswith('1 / 2')
            assert not h['launch_enabled'] and not c['launch_enabled']
            set_ready(host,True);S.update(phase=2,at=t)
        elif S['phase']==2 and t-S['at']>2:
            h=snapshot(host);c=snapshot(guest);S['samples'].append({'host':h,'client':c})
            assert h['summary'].startswith('2 / 2') and h['launch_enabled']
            assert not c['launch_enabled'] and 'COLLAPSED' in c['launch_visible']
            unreal.SystemLibrary.execute_console_command(client,'Shot showui filename="'+str(OUT/'lobby_client.png')+'"',unreal.GameplayStatics.get_player_controller(client,0))
            S.update(phase=3,at=t)
        elif S['phase']==3 and t-S['at']>2:
            set_ready(guest,False);S.update(phase=4,at=t)
        elif S['phase']==4 and t-S['at']>2:
            h=snapshot(host);c=snapshot(guest);S['samples'].append({'host':h,'client':c});assert h['summary'].startswith('1 / 2') and not h['launch_enabled']
            finish()
    except:finish(traceback.format_exc())
lobby_network_handle=unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
