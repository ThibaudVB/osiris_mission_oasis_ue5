import json
def call(group,name,args):return execute_tool('editor_toolset.toolsets.'+group+'.'+name,json.dumps(args))['returnValue']
def run():
    rows=[]
    for name in ['Escalier','_00848_Ambiance','_01640_Ambiance']:
        for a in call('scene.SceneTools','find_actors',{'name':name,'tag':'','collision_channels':[]}):
            for c in call('actor.ActorTools','get_components',{'actor':a,'component_type':{'refPath':'/Script/Engine.LightComponent'}}):
                rows.append({'actor':a,'label':call('actor.ActorTools','get_label',{'actor':a}),'component':c,'props':json.loads(call('object.ObjectTools','get_properties',{'instance':c,'properties':['Intensity','IntensityUnits','AttenuationRadius','LightColor','CastShadows','bUseInverseSquaredFalloff','IndirectLightingIntensity','VolumetricScatteringIntensity','SpecularScale']}))})
    return {'lights':rows}
