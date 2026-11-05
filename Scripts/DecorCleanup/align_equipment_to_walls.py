"""Second decor pass: place equipment assemblies against room walls."""
import json,pathlib,sys,copy,math
R=pathlib.Path(__file__).resolve().parents[2];O=R/'Saved/WallAlignment';sys.path.insert(0,str(R/'Scripts/MapPolish'));import mcp_client as m
A=json.load(open(O/'before.json'));changes=[];by={a['label']:a for a in A}
def call(n,args):return m.call(n,args,'editor_toolset.toolsets.actor.ActorTools')['returnValue']
def apply(a,t):
 assert call('set_actor_transform',{'actor':a['actor'],'xform':t,'worldspace':True})
 changes.append({'label':a['label'],'actor':a['actor'],'before':a['transform'],'after':copy.deepcopy(t)});a['transform']=t
 (O/'equipment_changes.json').write_text(json.dumps(changes,indent=2))
def union(aa):
 for a in aa:a['bounds']=call('get_actor_bounds',{'actor':a['actor']})
 return {edge:{k:fn(a['bounds'][edge][k] for a in aa) for k in 'xyz'} for edge,fn in [('min',min),('max',max)]}
def move(aa,dx=0,dy=0,angle=0,pivot=(0,0)):
 c=math.cos(math.radians(angle));s=math.sin(math.radians(angle))
 for a in aa:
  t=copy.deepcopy(a['transform']);p=t['location'];x=p['x']-pivot[0];y=p['y']-pivot[1]
  p['x']=pivot[0]+c*x-s*y+dx;p['y']=pivot[1]+s*x+c*y+dy;t['rotation']['yaw']+=angle
  apply(a,t)
def group(prefix):return [a for a in A if a['label'].startswith(prefix+'_') and '_Prop_' not in a['label']]
def wall(aa,axis,edge,coordinate):
 b=union(aa);d=coordinate-b[edge][axis];move(aa,dx=d if axis=='x' else 0,dy=d if axis=='y' else 0);return d
# Left-hand cabinets and their service connections become a single rear-wall bank.
left=[a for a in A if a['label'].startswith(('MNT_ELECTRICITE_Distribution_A','MNT_ELECTRICITE_Branchement_Distribution_A')) or any(a['label'].startswith('MNT_ELECTRICITE_Reseau_'+str(i)+'_') for i in [1,2,3])]
move(left,dx=110,dy=1107,angle=-90,pivot=(-6370,6050));wall(left,'y','max',7197)
right=[a for a in A if a['label'].startswith(('MNT_ELECTRICITE_Distribution_B','MNT_ELECTRICITE_Branchement_Distribution_B')) or any(a['label'].startswith('MNT_ELECTRICITE_Reseau_'+str(i)+'_') for i in [4,5,6])]
wall(right,'x','max',-5663)
# Fuel and oxygen vessels move together with the headers and risers.
for side,nums,edge,target in [('L',[1,2],'min',-2279.68),('R',[3,4],'max',-685.68)]:
 aa=[a for a in A if any(a['label'].startswith('MNT_REACTEUR_Carburant_'+str(i)+'_') for i in nums)]
 d=wall(aa,'x',edge,target)
 aux=[a for a in A if any(a['label'].startswith('MNT_REACTEUR_Branchement_Carburant_'+str(i)+'_') for i in nums) or any(a['label'].startswith('MNT_REACTEUR_Reseau_'+str(i)+'_') for i in ([1,2,3] if side=='L' else [4,5,6]))]
 move(aux,dx=d)
oxy=[a for a in A if a['label'].startswith('MNT_OXYGENE_O2_Pression_')]
d=wall(oxy,'x','max',6047)
move([a for a in A if a['label'].startswith(('MNT_OXYGENE_Branchement_O2_Pression_','MNT_OXYGENE_Reseau_')) and '_Prop_' not in a['label']],dx=d)
for prefix,axis,edge,target in [
 ('MNT_OXYGENE_Electrolyse','x','min',4853),('MNT_OXYGENE_Absorption_CO2','x','min',4853),
 ('MNT_OXYGENE_Recyclage_Air_A','y','max',8898.68),('MNT_OXYGENE_Recyclage_Air_B','y','max',8898.68),
 ('MNT_ELECTRICITE_Onduleur_1','y','max',8997),('MNT_ELECTRICITE_Onduleur_2','y','max',8997),
 ('MNT_REACTEUR_Reserve_Tampon','x','max',1314.32),('MNT_REACTEUR_Injection_A','y','max',11457),
 ('MNT_EAU_Membranes','y','max',2767)]:wall(group(prefix),axis,edge,target)
# Water vessels: control faces toward the center, rear faces against the south wall.
ys=[]
for i in [1,2,3]:
 aa=group('MNT_EAU_Eau_Propre_'+str(i));pivot=(aa[0]['transform']['location']['x'],aa[0]['transform']['location']['y']);move(aa,angle=180,pivot=pivot);ys.append(wall(aa,'y','min',1573))
move([a for a in A if a['label'].startswith(('MNT_EAU_Branchement_Eau_Propre_','MNT_EAU_Reseau_')) and '_Prop_' not in a['label']],dy=ys[0])
# Pump skids and water buffers use the rear wall; keep the side door open.
aa=group('MNT_EAU_Recyclage');move(aa,dx=-170);wall(aa,'y','max',2767)
aa=group('MNT_EAU_Distribution');pivot=(aa[0]['transform']['location']['x'],aa[0]['transform']['location']['y']);move(aa,dx=-100,angle=-90,pivot=pivot);wall(aa,'y','max',3967)
aa=group('MNT_EAU_Tampon_Distribution');move(aa,dx=-70);wall(aa,'y','max',3967)
# Record actual geometry, not only intended translations.
for a in A:
 if a['label'].startswith('MNT_'):a['bounds']=call('get_actor_bounds',{'actor':a['actor']})
(O/'equipment_after.json').write_text(json.dumps(A,indent=2));print('Equipment actors changed',len({a['actor']['refPath'] for a in changes}),flush=True)
