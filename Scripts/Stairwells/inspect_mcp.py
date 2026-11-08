import json
def call(group,name,args):
    return execute_tool('editor_toolset.toolsets.'+group+'.'+name,json.dumps(args))['returnValue']
def run():
    actors=call('scene.SceneTools','find_actors',{'name':'ESCALIER','tag':'','collision_channels':[]})
    rows=[]
    for a in actors:
        rows.append({'actor':a,'label':call('actor.ActorTools','get_label',{'actor':a}),'transform':call('actor.ActorTools','get_actor_transform',{'actor':a}),'bounds':call('actor.ActorTools','get_actor_bounds',{'actor':a}),'components':call('actor.ActorTools','get_components',{'actor':a})})
    return {'level':call('scene.SceneTools','get_current_level',{}),'stairs':rows}
