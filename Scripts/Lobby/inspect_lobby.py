import unreal, pathlib, json, traceback
from editor_toolset.toolsets.blueprint import BlueprintTools as B
ROOT=pathlib.Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'Saved/LobbyUI'; OUT.mkdir(parents=True,exist_ok=True)
try:
    U=unreal.get_default_object(unreal.UMGToolSet.static_class())
    data={'api':{n:str(getattr(U,n).__doc__) for n in dir(U) if any(s in n for s in ['widget','root','slot','compile'])},'assets':{}}
    for path in ['/Game/Lobby/WBP_Lobby','/Game/Lobby/BP_LobbyGameMode','/Game/Lobby/BP_LobbyPlayerController','/Game/Lobby/DA_CharacterData']:
        bp=unreal.load_asset(path)
        row={'class':bp.get_class().get_name()}
        if isinstance(bp,unreal.Blueprint):
            row.update(parent=str(B.get_parent(bp)),variables=str(B.list_variables(bp)),graphs={g.get_name():B.read_graph_dsl(g) for g in B.list_graphs(bp)})
        if isinstance(bp,unreal.WidgetBlueprint):
            row['widgets']=[]
            for info in U.call_method('GetWidgets',(bp,)).widgets:
                w=info.widget
                r={'name':w.get_name(),'class':w.get_class().get_name(),'parent':info.parent.get_name() if info.parent else None,'properties':{}}
                for prop in ['text','visibility','render_opacity','brush','widget_style','font','color_and_opacity','padding','horizontal_alignment','vertical_alignment','is_enabled']:
                    try:r['properties'][prop]=str(w.get_editor_property(prop))
                    except:pass
                if info.slot:
                    r['slot_class']=info.slot.get_class().get_name();r['slot']={}
                    for prop in ['layout_data','padding','size','horizontal_alignment','vertical_alignment','z_order','auto_size']:
                        try:r['slot'][prop]=str(info.slot.get_editor_property(prop))
                        except:pass
                row['widgets'].append(r)
        data['assets'][path]=row
    world=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Lobby/Lvl_Lobby')
    data['actors']=[{'name':a.get_name(),'label':a.get_actor_label(),'class':a.get_class().get_name(),'location':str(a.get_actor_location()),'rotation':str(a.get_actor_rotation())} for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()]
    (OUT/'inspection.json').write_text(json.dumps(data,indent=2),encoding='utf8')
except:
    (OUT/'inspection_error.txt').write_text(traceback.format_exc())
    raise
