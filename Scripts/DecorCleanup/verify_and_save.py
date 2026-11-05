"""Check live props against the scene snapshot, then save only edited actors."""
import pathlib,json,sys,itertools
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/DecorCleanup';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
m.SESSION=None;A=json.load(open(O/'decor_final.json'))
changes=[]
for file in ['changes.json','clearance_changes.json','group_changes.json']:changes+=json.load(open(O/file))
refs={r['actor']['refPath']:r['actor'] for r in changes}
for a in A:a['bounds']=m.call('get_actor_bounds',{'actor':a['actor']},'editor_toolset.toolsets.actor.ActorTools')['returnValue']
small=[a for a in A if a['label'].startswith('SF_') or '_Prop_' in a['label']]
obs=[]
for a in json.load(open(R/'Saved/MapPolish/actors_before.json')):
 c,e=a['bounds']
 if '00708_Machine_Demontee' in a['label'] or not a['components'] or max(e)>2500 or min(e)<=0 or c[2]+e[2]<=61 or c[2]-e[2]>=600:continue
 obs.append((a['label'],{'min':dict(zip('xyz',[c[i]-e[i] for i in range(3)])),'max':dict(zip('xyz',[c[i]+e[i] for i in range(3)]))}))
for a in A:
 if a not in small and not any(s in a['label'] for s in ['_Titre','_Eclairage']):obs.append((a['label'],a['bounds']))
def overlap(a,b):return all(a['min'][k]<b['max'][k]-1 and a['max'][k]>b['min'][k]+1 for k in 'xyz')
issues=[]
for a in small:
 if abs(a['bounds']['min']['z']-60)>.1:issues.append({'label':a['label'],'floor':a['bounds']['min']['z']})
 for n,b in obs:
  if overlap(a['bounds'],b):issues.append({'label':a['label'],'overlap':n})
for a,b in itertools.combinations(small,2):
 if overlap(a['bounds'],b['bounds']):issues.append({'label':a['label'],'overlap':b['label']})
report={'edited_actors':len(refs),'props_checked':len(small),'issues':issues,'saved':[],'limits':'Conservative AABB check against prior static scene snapshot and live equipment bounds; not a full playthrough.'}
(O/'decor_verified.json').write_text(json.dumps(A,indent=2));(O/'validation.json').write_text(json.dumps(report,indent=2))
if issues:print(json.dumps(issues,indent=2));raise RuntimeError('Clearance checks failed; actors not saved')
# World Partition actor packages are not standalone assets in the registry.
# The user explicitly authorized Save All for this intervention.
assert m.call('save_assets',{'asset_paths':[]},'editor_toolset.toolsets.asset.AssetTools')['returnValue']
report['saved']=list(refs)
report['save_method']='AssetTools.save_assets([]): Save All explicitly authorized by user'
(O/'validation.json').write_text(json.dumps(report,indent=2))
print('Saved',len(report['saved']),'actors; floor and overlap checks passed for',len(small),'props',flush=True)
