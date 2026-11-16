"""Fresh-editor test: unknown room feedback, normalized code and two-player join.

Launch with -ExecutePythonScript and -nullrhi; this test closes its editor.
It restores the prior PIE settings and never saves assets.
"""
import unreal as u,pathlib,time,json,re,traceback
from editor_toolset.toolsets.object import ObjectTools
u.EditorPythonScripting.set_keep_python_script_alive(True)
out=pathlib.Path(u.Paths.project_dir())/'Saved/NetworkDiagnosis'
S={'start':time.monotonic(),'phase':0};hold=[]
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.LevelEditorPlaySettings'))
old=ObjectTools.get_properties(settings,['PlayNumberOfClients','RunUnderOneProcess','PlayNetMode','bLaunchSeparateServer'])
ObjectTools.set_properties(settings,json.dumps({'PlayNumberOfClients':2,'RunUnderOneProcess':True,'PlayNetMode':1,'bLaunchSeparateServer':False}))
bp=u.load_asset('/Game/WBP_MultiplayerMenu')
from editor_toolset.toolsets.blueprint import BlueprintTools as B
mg=B.get_graph(bp,'EventGraph');med=u.BlueprintGraphEditor.get_graph_editor(mg)
proxy=med.add_custom_event_node('OsirisTestHost')
original=next(n for n in B.find_nodes(mg) if n.get_name()=='K2Node_ComponentBoundEvent_0')
source=next(x for x in original.list_all_pins() if str(x.get_pin_name())=='then')
newsource=next(x for x in proxy.list_all_pins() if str(x.get_pin_name())=='then')
for dest in source.list_connected_pins():B.connect_pins(B._pin_to_id(newsource),B._pin_to_id(dest))
B.compile_blueprint(bp)
cls=bp.generated_class()
maincls=u.load_class(None,'/Game/WBP_MenuPrincipal.WBP_MenuPrincipal_C')
lobbycls=u.load_class(None,'/Game/Lobby/WBP_Lobby.WBP_Lobby_C')
# Run the host action on a game tick: Python editor calls force local RPC routing.
from editor_toolset.toolsets.blueprint import BlueprintTools as B
fixture=B.create('/Game/Developers/OsirisLobbyTests','BP_TransientHostAction',u.Actor.static_class())
B.add_object_variable(fixture,'Menu',cls);B.set_variable_instance_editable(fixture,'Menu',True);B.compile_blueprint(fixture)
fg=B.get_graph(fixture,'EventGraph');fed=u.BlueprintGraphEditor.get_graph_editor(fg)
fi=u.EdGraphPinDirection.EGPD_INPUT;fo=u.EdGraphPinDirection.EGPD_OUTPUT
def fp(n,name,d):return next(p for p in B._list_pins(n,d) if str(p.get_pin_name())==name)
def fc(a,b):B.connect_pins(B._pin_to_id(a),B._pin_to_id(b))
event=next(n for n in B.find_nodes(fg) if 'BeginPlay' in str(n.get_node_title()))
delay=fed.add_call_function_node('/Script/Engine.KismetSystemLibrary:Delay');B.set_pin_value(B._pin_to_id(fp(delay,'Duration',fi)),'.1')
action=fed.add_call_function_node(cls.get_path_name()+':OsirisTestHost');owner=fed.add_get_member_variable_node('Menu');fc(fp(owner,'Menu',fo),fp(action,'self',fi));fc(fp(event,'then',fo),fp(delay,'execute',fi));fc(fp(delay,'then',fo),fp(action,'execute',fi));B.compile_blueprint(fixture)
def host_on_tick(world,menu):
 api=u.get_default_object(u.GameplayStatics.static_class());tr=u.Transform();a=api.call_method('BeginDeferredActorSpawnFromClass',(world,fixture.generated_class(),tr,u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,None,u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT));a.set_editor_property('Menu',menu);api.call_method('FinishSpawningActor',(a,tr,u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT));hold.append(a)
def done(error=None):
 S['error']=error;(out/'listen-travel-test.json').write_text(json.dumps(S,indent=2,default=str));u.unregister_slate_post_tick_callback(handle);level.editor_request_end_play();ObjectTools.set_properties(settings,old);u.SystemLibrary.quit_editor()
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
   host_on_tick(w0,host)
   S.update(phase=1,at=now)
  elif S['phase']==1 and now-S['at']>8:
   world=editor.get_game_world();S['server_world']=world.get_path_name()
   pcs=u.GameplayStatics.get_all_actors_of_class(world,u.PlayerController);S['lobby_controllers']=len(pcs);assert len(pcs)==2,len(pcs)
   assert 'Lvl_Lobby' in world.get_path_name(),world.get_path_name()
   client=u.find_object(None,re.sub(r'UEDPIE_0_','UEDPIE_1_',world.get_path_name()));assert client
   S['lobby_widget_counts']=[len(u.WidgetLibrary.get_all_widgets_of_class(w,lobbycls,True)) for w in [world,client]]
   S['main_menu_counts']=[len(u.WidgetLibrary.get_all_widgets_of_class(w,maincls,True)) for w in [world,client]]
   S['multiplayer_menu_counts']=[len(u.WidgetLibrary.get_all_widgets_of_class(w,cls,True)) for w in [world,client]]
   assert S['multiplayer_menu_counts']==[0,0],S['multiplayer_menu_counts']
   assert S['lobby_widget_counts']==[1,1],S['lobby_widget_counts'];assert S['main_menu_counts']==[0,0],S['main_menu_counts']
   S['passed']=True;done()
 except:done(traceback.format_exc())
level.load_level('/Game/LvlMenu');handle=u.register_slate_post_tick_callback(tick);level.editor_request_begin_play()
