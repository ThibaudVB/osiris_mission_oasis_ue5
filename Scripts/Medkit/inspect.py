"""Read existing pickup/inventory Blueprints before integrating the supplied medkit."""
import json, pathlib, traceback
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B

root=pathlib.Path(unreal.Paths.project_dir()).resolve()
out=root/'Saved/Medkit';out.mkdir(parents=True,exist_ok=True)
result={}
try:
    unreal.InternationalizationLibrary.set_current_language('en')
    for path in ['/Game/BP_Pickup','/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter','/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController','/Game/HUD/WBP_InventorySlot']:
        bp=unreal.load_asset(path)
        result[path]={'parent':str(B.get_parent(bp)),'variables':str(B.list_variables(bp)),
            'graphs':{g.get_name():B.read_graph_dsl(g) for g in B.list_graphs(bp)}}
    result['item_enum']=str(unreal.load_asset('/Game/E_ItemType'))
except Exception:
    result['error']=traceback.format_exc()
(out/'inspection.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
