import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2];OUT=ROOT/'Saved/MapPolish'
A=json.load(open(OUT/'actors_before.json'));prefix='/Game/FirstPerson/Lvl_FirstPerson.Lvl_FirstPerson:PersistentLevel.'
selected=[a for a in A if a['label'].startswith('MurExtCirculaire_') or 'Sas_Entree' in a['label']]
script='''import json

def components(actor):
 return execute_tool("editor_toolset.toolsets.actor.ActorTools.get_components",json.dumps({"actor":actor,"component_type":{"refPath":"/Script/Engine.StaticMeshComponent"}}))["returnValue"]
def props(component):
 return execute_tool("editor_toolset.toolsets.object.ObjectTools.get_properties",json.dumps({"instance":component,"properties":["StaticMesh","OverrideMaterials"]}))["returnValue"]
def run():
 return {row["name"]:[{"component":c,"props":props(c)} for c in components({"refPath":PREFIX+row["name"]})] for row in ROWS}
'''.replace('PREFIX',repr(prefix)).replace('ROWS',repr([{'name':a['name']} for a in selected]))
json.dump({'name':'execute_tool_script','toolset':'editor_toolset.toolsets.programmatic.ProgrammaticToolset','arguments':{'script':script}},open('/tmp/osiris_live_components.json','w'))
