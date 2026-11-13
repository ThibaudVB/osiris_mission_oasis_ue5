"""Exercise actual lobby actions in PIE and capture the complete UMG screen."""
import unreal, pathlib, json, time, traceback
from editor_toolset.toolsets.object import ObjectTools
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'Saved/LobbyUI'
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
settings=unreal.get_default_object(unreal.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
PROPS=['PlayNumberOfClients','RunUnderOneProcess','bLaunchSeparateServer','PlayNetMode','NewWindowWidth','NewWindowHeight']
previous=ObjectTools.get_properties(settings,PROPS)
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':1,'RunUnderOneProcess':True,'bLaunchSeparateServer':False,'PlayNetMode':0,'NewWindowWidth':1600,'NewWindowHeight':900}))
widgetclass=unreal.EditorAssetLibrary.load_blueprint_class('/Game/Lobby/WBP_Lobby')
T={'wall':time.monotonic(),'phase':0,'samples':[]}
def action(w,name):
    names={'ready':'BndEvt__WBP_Lobby_Btn_Ready_K2Node_ComponentBoundEvent_7_OnButtonClickedEvent__DelegateSignature','next':'BndEvt__WBP_Lobby_BTN_CharNext_K2Node_ComponentBoundEvent_1_OnButtonClickedEvent__DelegateSignature','prev':'BndEvt__WBP_Lobby_BTN_CharPrev_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature'}
    w.call_method(names[name])
def sample(w,pc):
    return {'ready':bool(pc.player_state.get_editor_property('IsReady')),'index':int(w.get_editor_property('CurrentCharIndex')),'pawn':pc.get_controlled_pawn().get_class().get_name() if pc.get_controlled_pawn() else None,'summary':str(w.get_editor_property('TXT_Username_1').get_text()),'ready_label':str(w.get_editor_property('TextBlock_3').get_text()),'launch_enabled':w.get_editor_property('Btn_Lauch').get_is_enabled(),'crew':[str(w.get_editor_property('TXT_CrewName'+str(i)).get_text()) for i in range(4)]}
def finish(error=None):
    unreal.unregister_slate_post_tick_callback(lobby_test_handle)
    level.editor_request_end_play();ObjectTools.set_properties(settings,previous)
    (OUT/'singleplayer_report.json').write_text(json.dumps({'passed':error is None,'error':error,'samples':T['samples']},indent=2))
def tick(dt):
    try:
        assert time.monotonic()-T['wall']<150,'Lobby test timeout'
        world=editor.get_game_world()
        if not world:return
        pc=unreal.GameplayStatics.get_player_controller(world,0)
        if not pc or not pc.player_state:return
        found=unreal.WidgetLibrary.get_all_widgets_of_class(world,widgetclass,False)
        if not found:return
        w=next((w for w in found if w.get_owning_player()==pc),found[0])
        if 'start' not in T:T['start']=time.monotonic()
        t=time.monotonic()-T['start']
        if T['phase']==0 and t>8:
            T['samples'].append(sample(w,pc));assert not T['samples'][-1]['launch_enabled'],'Launch enabled before Ready'
            unreal.SystemLibrary.execute_console_command(world,'Shot showui nosuffix filename="'+str(OUT/'lobby_waiting.png')+'"',pc)
            action(w,'ready');T['phase']=1;T['at']=t
        elif T['phase']==1 and t-T['at']>2:
            T['samples'].append(sample(w,pc));assert T['samples'][-1]['ready'] and T['samples'][-1]['launch_enabled']
            unreal.SystemLibrary.execute_console_command(world,'Shot showui nosuffix filename="'+str(OUT/'lobby_ready.png')+'"',pc)
            action(w,'ready');T['phase']=2;T['at']=t
        elif T['phase']==2 and t-T['at']>2:
            T['samples'].append(sample(w,pc));assert not T['samples'][-1]['ready'] and not T['samples'][-1]['launch_enabled']
            action(w,'next');T['phase']=3;T['at']=t
        elif T['phase']==3 and t-T['at']>3:
            T['samples'].append(sample(w,pc));assert T['samples'][-1]['index']==1
            assert 'BP_FirstPersonCharacter' in T['samples'][-1]['pawn'],'Selected Jarvis does not match pawn'
            unreal.SystemLibrary.execute_console_command(world,'Shot showui nosuffix filename="'+str(OUT/'lobby_jarvis.png')+'"',pc)
            action(w,'prev');T['phase']=4;T['at']=t
        elif T['phase']==4 and t-T['at']>3:
            T['samples'].append(sample(w,pc));assert T['samples'][-1]['index']==0 and 'BP_Thibaud' in T['samples'][-1]['pawn']
            finish()
    except:finish(traceback.format_exc())
lobby_test_handle=unreal.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
