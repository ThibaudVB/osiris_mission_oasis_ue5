import json
def call(group,name,args):return execute_tool('editor_toolset.toolsets.'+group+'.'+name,json.dumps(args))['returnValue']
def run():
    rows=[]
    for prefix in ['RDCP_02_Mecanique_S','RDCP_04_Logistique_S']:
        for a in call('scene.SceneTools','find_actors',{'name':prefix,'tag':'','collision_channels':[]}):
            label=call('actor.ActorTools','get_label',{'actor':a})
            transform=call('actor.ActorTools','get_actor_transform',{'actor':a})
            if transform['location']['z'] < -9000:continue
            rows.append({'actor':a,'label':label,'transform':transform})
    return {'originals':rows}
