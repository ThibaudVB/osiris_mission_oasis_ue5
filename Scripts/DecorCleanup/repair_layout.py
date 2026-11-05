"""Apply reviewed decor corrections through the running editor's MCP API.

The before snapshot is the rollback source. Always send complete transforms:
Unreal's set_actor_transform resets omitted translation/scale to identity.
Run from the project root; see Saved/DecorCleanup for snapshots and reports.
"""
import copy,json,pathlib,sys,math
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Scripts/MapPolish'))
import mcp_client as m
OUT=ROOT/'Saved/DecorCleanup'
m.SESSION=None
A=json.loads((OUT/'decor_initial_before.json').read_text())
def call(n,a):return m.call(n,a,'editor_toolset.toolsets.actor.ActorTools')['returnValue']
def set_x(a,t):
 if not call('set_actor_transform',{'actor':a['actor'],'xform':t,'worldspace':True}):raise RuntimeError(a['label'])
def bounds(a):return call('get_actor_bounds',{'actor':a['actor']})
# Centers of dedicated near-wall storage bays, away from doors and machine banks.
spots={
'SF_Reception_Baril':(1120,3840,0),'SF_Reception_Cargo':(960,3840,0),'SF_Reception_Casier':(330,3840,0),
'SF_Atelier_Casier':(-6640,7040,90),'SF_Atelier_Console':(-6610,6720,90),'SF_Atelier_Siege':(-6470,6720,180),
'SF_Stockage_Casier':(-1550,2490,90),'SF_Stockage_Baril':(-1510,2660,0),'SF_Stockage_Cargo':(-1360,2660,0),
'SF_Ventilation_Generateur':(4720,8850,180),'SF_Pompes_Baril':(5920,7270,0),'SF_Pompes_Console':(4940,7260,90),
'MNT_EAU_Traitement_Prop_Barrel1':(-270,2520,0),'MNT_EAU_Traitement_Prop_Barrel2_Closed':(-420,2630,0),'MNT_EAU_Traitement_Prop_Chest':(-270,2680,0),
'MNT_EAU_Distribution_Prop_Shelves_WideShort':(255,3320,90),'MNT_EAU_Distribution_Prop_Barrel1':(250,3440,0),'MNT_EAU_Distribution_Prop_HealthPack_Tube':(250,3740,0),
'MNT_REACTEUR_Core_Prop_Barrel1':(-2180,12850,0),'MNT_REACTEUR_Core_Prop_Barrel2_Closed':(-2180,14060,0),'MNT_REACTEUR_Core_Prop_Chest':(-820,12800,0),
'MNT_REACTEUR_Injection_Prop_Desk_Small':(260,10830,90),'MNT_REACTEUR_Injection_Prop_Chair':(400,10830,90),'MNT_REACTEUR_Injection_Prop_Crate':(1070,10780,0),'MNT_REACTEUR_Injection_Prop_Barrel2_Closed':(920,10780,0),
'MNT_OXYGENE_O2_Prop_Locker':(4960,6020,0),'MNT_OXYGENE_O2_Prop_Shelves_ThinTall':(5150,6020,0),'MNT_OXYGENE_O2_Prop_Chest':(4950,7040,90),'MNT_OXYGENE_O2_Prop_Barrel2_Open':(4950,6890,0),
'MNT_OXYGENE_Air_Prop_Desk_Small':(3930,8250,0),'MNT_OXYGENE_Air_Prop_Chair':(3930,8400,180),'MNT_OXYGENE_Air_Prop_Crate':(4730,8460,0),'MNT_OXYGENE_Air_Prop_HealthPack_Tube':(4740,8300,0),
'MNT_ELECTRICITE_Reseau_Prop_Chair':(-6460,5800,90),'MNT_ELECTRICITE_Reseau_Prop_Crate':(-5780,6030,0),'MNT_ELECTRICITE_Reseau_Prop_Chest':(-5780,5850,0),
'MNT_ELECTRICITE_Batteries_Prop_Locker':(-4750,8860,90),'MNT_ELECTRICITE_Batteries_Prop_Shelves_ThinTall':(-4750,8560,90),'MNT_ELECTRICITE_Batteries_Prop_Crate_Large':(-4740,8160,0),'MNT_ELECTRICITE_Batteries_Prop_Barrel2_Closed':(-4740,8330,0),
}
heights={'SF_Atelier_Casier':205,'SF_Pompes_Console':120,'SF_Ventilation_Generateur':130,'SF_Atelier_Siege':105,'SF_Reception_Cargo':80,'SF_Stockage_Cargo':90}
report=[]
for a in A:
 n=a['label'];old=a['transform'];t=copy.deepcopy(old);r=old['rotation'];small=n in spots
 if not n.startswith(('MNT_','SF_')):continue
 # Vertical branch pipes intentionally pitch upward; preserve their geometry.
 if '_Branchement_' in n:continue
 if small:
  x,y,yaw=spots[n];t['rotation']={'pitch':0,'yaw':yaw,'roll':0}
 elif abs(r['pitch'])>45 or abs(r['roll'])>45:
  yaw=r['pitch'] if abs(r['pitch'])>45 else 180
  t['rotation']={'pitch':0,'yaw':yaw,'roll':0}
 else:continue
 set_x(a,t)
 if small:
  b=bounds(a)
  if n in heights:
   factor=heights[n]/(b['max']['z']-b['min']['z'])
   t['scale']={k:v*factor for k,v in t['scale'].items()};set_x(a,t);b=bounds(a)
  t['location']['x']+=x-(b['max']['x']+b['min']['x'])/2
  t['location']['y']+=y-(b['max']['y']+b['min']['y'])/2
  t['location']['z']+=60-b['min']['z']
  set_x(a,t)
 report.append({'actor':a['actor'],'label':n,'before':old,'after':t})
 (OUT/'changes.json').write_text(json.dumps(report,indent=2))
 print('Corrected',n,flush=True)
print('TOTAL',len(report),flush=True)
