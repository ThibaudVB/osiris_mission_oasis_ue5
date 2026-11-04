import json
def t(n,a={}):
 return execute_tool(n,json.dumps(a)).get('returnValue')
def run():
 out={'camera':t('EditorToolset.EditorAppToolset.GetCameraTransform'),'folders':t('editor_toolset.toolsets.scene.SceneTools.get_folders')}
 for name,cls in [('lights','/Script/Engine.Light'),('post','/Script/Engine.PostProcessVolume'),('sky','/Script/Engine.SkyLight'),('all','/Script/Engine.Actor')]:
  aa=t('editor_toolset.toolsets.scene.SceneTools.find_actors',{'name':'','tag':'','collision_channels':[],'actor_type':{'refPath':cls}})
  out[name]=[{'actor':a,'label':t('editor_toolset.toolsets.actor.ActorTools.get_label',{'actor':a}),'transform':t('editor_toolset.toolsets.actor.ActorTools.get_actor_transform',{'actor':a})} for a in aa]
 return out
