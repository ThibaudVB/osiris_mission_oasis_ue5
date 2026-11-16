"""Fresh-editor test: unknown room feedback, normalized code and two-player join.

Launch with -ExecutePythonScript and -nullrhi; this test closes its editor.
It restores the prior PIE settings and never saves assets.
"""
import unreal as u,pathlib,time,json,re,traceback
from editor_toolset.toolsets.object import ObjectTools
u.EditorPythonScripting.set_keep_python_script_alive(True)
out=pathlib.Path(u.Paths.project_dir()).resolve()/'Saved/NetworkDiagnosis'
S={'start':time.monotonic(),'phase':0};hold=[]
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old=ObjectTools.get_properties(settings,['PlayNumberOfClients','RunUnderOneProcess','PlayNetMode','bLaunchSeparateServer'])
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'PlayNetMode':0,'bLaunchSeparateServer':False}))
bp=u.load_asset('/Game/WBP_MultiplayerMenu')
cls=bp.generated_class()
maincls=u.load_class(None,'/Game/WBP_MenuPrincipal.WBP_MenuPrincipal_C')
lobbycls=u.load_class(None,'/Game/Lobby/WBP_Lobby.WBP_Lobby_C')
def done(error=None):
 S['error']=error;(out/'natural-menu-test.json').write_text(json.dumps(S,indent=2,default=str));u.unregister_slate_post_tick_callback(handle);level.editor_request_end_play();ObjectTools.set_properties(settings,old);u.SystemLibrary.quit_editor()
def tick(dt):
 try:
  now=time.monotonic();t=now-S['start']
  if t>90:done('timeout');return
  if S['phase']==0:
   if t<4:return
   w=editor.get_game_world()
   if not w:return
   w0=u.find_object(None,re.sub(r'UEDPIE_\d+_','UEDPIE_0_',w.get_path_name()));w1=u.find_object(None,re.sub(r'UEDPIE_\d+_','UEDPIE_1_',w.get_path_name()))
   if not w0 or not w1:return
   S['worlds']=[w0.get_path_name(),w1.get_path_name()]
   pc0=u.GameplayStatics.get_player_controller(w0,0);pc1=u.GameplayStatics.get_player_controller(w1,0)
   for world in [w0,w1]:
    menus=u.WidgetLibrary.get_all_widgets_of_class(world,maincls,False)
    S['all_widgets']=str([(x.get_class().get_path_name(),x.get_path_name()) for x in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,False)])
    assert len(menus)==1,('main menu count',world.get_path_name(),len(menus))
    menus[0].call_method('BndEvt__WBP_MenuPrincipal_BTN_MULTIPLAYER_K2Node_ComponentBoundEvent_1_OnButtonClickedEvent__DelegateSignature')
   hostmenus=u.WidgetLibrary.get_all_widgets_of_class(w0,cls,False);guestmenus=u.WidgetLibrary.get_all_widgets_of_class(w1,cls,False)
   S['initial_menu_counts']=[len(hostmenus),len(guestmenus)]
   host=hostmenus[0];guest=guestmenus[0];hold.extend([host,guest,w1])
   S['menu_owners']=[str(host.get_owning_player()),str(guest.get_owning_player())]
   host.call_method('BndEvt__WBP_MainMenu_Héberger_K2Node_ComponentBoundEvent_0_OnButtonClickedEvent__DelegateSignature')
   S.update(phase=1,at=now)
  elif S['phase']==1 and now-S['at']>3:
   host,guest,w1=hold
   world=editor.get_game_world();gi=u.GameplayStatics.get_game_instance(world);code=str(gi.get_editor_property('RoomCode'));S['generated_code']=code
   lobbies=u.WidgetLibrary.get_all_widgets_of_class(world,lobbycls,False);S['host_lobby_widgets']=len(lobbies)
   visiblecode=str(lobbies[0].get_editor_property('Txt_RoomCode').get_text());S['displayed_code']=visiblecode;assert visiblecode==code,(visiblecode,code);S['code']=visiblecode
   guest.get_editor_property('TXT_RoomCode').set_text(u.Text('INVALID-CODE'))
   guest.call_method('BndEvt__WBP_MainMenu_Rejoindre_K2Node_ComponentBoundEvent_1_OnButtonClickedEvent__DelegateSignature');S.update(phase=2,at=now)
  elif S['phase']==2 and now-S['at']>8:
   host,guest,w1=hold
   label=str(guest.get_editor_property('TXT_CodeLabel').get_text());S['invalid_code_status']=label;assert label=='SALON INTROUVABLE',label
   guest.get_editor_property('TXT_RoomCode').set_text(u.Text('  '+S['code'].lower()+'  '))
   S['field_text']=str(guest.get_editor_property('TXT_RoomCode').get_text())
   guest.call_method('BndEvt__WBP_MainMenu_Rejoindre_K2Node_ComponentBoundEvent_1_OnButtonClickedEvent__DelegateSignature')
   normalized=str(guest.get_editor_property('RoomCodeString'));S['normalized_code']=normalized;assert normalized==S['code'],normalized
   S.update(phase=3,at=now)
  elif S['phase']==3 and now-S['at']>10:
   world=editor.get_game_world();pcs=u.GameplayStatics.get_all_actors_of_class(world,u.PlayerController);S['lobby_controllers']=len(pcs);assert len(pcs)==2,len(pcs)
   S['passed']=True;done()
 except:done(traceback.format_exc())
level.load_level('/Game/LvlMenu');handle=u.register_slate_post_tick_callback(tick);level.editor_request_begin_play()
