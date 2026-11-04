"""Dress the four exterior maintenance sectors; preserve corridors and user edits."""
import unreal as u, pathlib, json, math, traceback
ROOT=pathlib.Path(u.Paths.project_dir()); OUT=ROOT/'Saved/Maintenance'; BASE='/Game/FirstPerson/Maintenance_20261104'
EQ=json.loads((OUT/'equipment.json').read_text()); ATS=u.get_editor_subsystem(u.EditorActorSubsystem)
initial=list(ATS.get_all_level_actors()); existing={a.get_actor_label():a for a in initial}
report={'assemblies':[],'props':[],'lights':[],'signs':[],'skipped':[],'changes':[]}
def dump():(OUT/'dressing.json').write_text(json.dumps(report,indent=2))
def vec(v):return [round(v.x,3),round(v.y,3),round(v.z,3)]
def bounds(a):o,e=a.get_actor_bounds(False);return [o.x-e.x,o.y-e.y,o.z-e.z,o.x+e.x,o.y+e.y,o.z+e.z]
def overlap(a,b,margin=10):return all(a[i]<b[i+3]+margin and a[i+3]>b[i]-margin for i in range(3))
obstacles=[]
for a in initial:
    if a.get_actor_label().startswith('MNT_'):continue
    c=a.get_component_by_class(u.StaticMeshComponent)
    if not c or not c.static_mesh:continue
    b=bounds(a)
    if b[5]<=65 or b[2]>=650:continue
    if b[3]-b[0]>5000 or b[4]-b[1]>5000:continue
    obstacles.append((a.get_actor_label(),b))
colors={'REACTEUR':(255,120,40),'OXYGENE':(75,245,185),'EAU':(55,170,255),'ELECTRICITE':(255,210,85)}
def folder(a,theme):a.set_folder_path('RDC/Maintenance_20261104/'+theme)
def spawn(label,mesh,p,yaw=0):
    label='MNT_'+label
    if label in existing:
        a=existing[label];a.set_actor_location(u.Vector(*p),False,False);a.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False);return a
    a=ATS.spawn_actor_from_object(u.load_asset(mesh),u.Vector(*p),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label(label);existing[label]=a
    return a
def assembly(theme,kind,name,x,y,yaw=0,z=60,scale=1):
    actors=[]
    for key,mesh in EQ[kind].items():
        a=spawn(theme+'_'+name+'_'+key,mesh,[x,y,z],yaw);folder(a,theme)
        a.set_actor_scale3d(u.Vector(scale,scale,scale))
        c=a.get_component_by_class(u.StaticMeshComponent);c.set_collision_profile_name('BlockAll')
        if key in ['accent','glow']:c.set_material(0,u.load_asset(BASE+'/Materials/M_'+theme+('_Glow' if key=='glow' else '')))
        actors.append(a)
    bs=[bounds(a) for a in actors];b=[min(v[i] for v in bs) for i in range(3)]+[max(v[i+3] for v in bs) for i in range(3)]
    row={'theme':theme,'kind':kind,'name':name,'actors':[a.get_actor_label() for a in actors],'bounds':b,'position':[x,y,z],'yaw':yaw}
    if kind not in ['Containment','ServicePipe']:
        row['near_existing']=[n for n,q in obstacles if overlap(b,q,0)]
        obstacles.append(('MNT_'+name,b))
    report['assemblies'].append(row);dump()
def title(theme,name,text,p,yaw,size=28):
    label='MNT_'+theme+'_'+name
    a=existing.get(label)
    if not a:a=ATS.spawn_actor_from_class(u.TextRenderActor,u.Vector(*p),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label(label);existing[label]=a
    a.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False)
    folder(a,theme);c=a.get_component_by_class(u.TextRenderComponent);c.set_text(text);c.set_world_size(size)
    c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);c.set_text_render_color(u.Color(*colors[theme],255))
    report['signs'].append(label)
def light(theme,name,p,power=1100):
    label='MNT_'+theme+'_'+name;a=existing.get(label)
    if not a:a=ATS.spawn_actor_from_class(u.PointLight,u.Vector(*p));a.set_actor_label(label);existing[label]=a
    folder(a,theme);c=a.get_component_by_class(u.PointLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(power);c.set_attenuation_radius(750);c.set_source_radius(35)
    rgb=colors[theme];c.set_light_color(u.LinearColor(*[.65+.35*v/255 for v in rgb],1));c.set_cast_shadows(False)
    report['lights'].append(label)
try:
    # NORTH: existing reactor gains a containment frame, pressure vessels and fuel supply.
    assembly('REACTEUR','Containment','Confinement',-1482.68,13460,z=85)
    for i,(x,y) in enumerate([(-2130,13200),(-2130,13700),(-835,13200),(-835,13700)]):assembly('REACTEUR','PressureVessel','Carburant_'+str(i+1),x,y,90 if x<-1400 else -90)
    assembly('REACTEUR','PumpSkid','Injection_A',570,11205,0)
    assembly('REACTEUR','PressureVessel','Reserve_Tampon',1140,11005,90)
    # EAST: oxygen generation, replaceable scrubber cartridges and air recycling.
    for i,y in enumerate([6200,6510,6820,7130]):assembly('OXYGENE','PressureVessel','O2_Pression_'+str(i+1),5790,y,-90)
    assembly('OXYGENE','FilterBank','Electrolyse',5075,6180,90)
    assembly('OXYGENE','FilterBank','Absorption_CO2',5190,7350,90)
    assembly('OXYGENE','FilterBank','Recyclage_Air_A',3950,8690,0)
    assembly('OXYGENE','FilterBank','Recyclage_Air_B',4600,8700,0)
    # SOUTH: filtration and clean/grey-water buffers; leave the E/W door axis open.
    for i,x in enumerate([-1420,-1010,-420]):assembly('EAU','PressureVessel','Eau_Propre_'+str(i+1),x,1970,0)
    assembly('EAU','FilterBank','Membranes',-450,2370,0)
    assembly('EAU','PumpSkid','Recyclage',-1380,2295,0)
    assembly('EAU','PumpSkid','Distribution',1080,3532,90,scale=.65)
    assembly('EAU','PressureVessel','Tampon_Distribution',470,3560,0)
    # WEST: two switchgear banks around a wide service aisle, plus battery backup.
    for bank,x,yaw in [('A',-6370,90),('B',-5900,-90)]:
        for i,y in enumerate([5800,6050,6300]):assembly('ELECTRICITE','PowerCabinet','Distribution_'+bank+str(i+1),x,y,yaw)
    for i,x in enumerate([-4630,-4290]):assembly('ELECTRICITE','PowerCabinet','Onduleur_'+str(i+1),x,8560,0)
    # High service conduits follow machine banks, above player head height.
    for theme,points,yaw in [
        ('REACTEUR',[(-2130,13200,470),(-2130,13500,470),(-2130,13800,470),(-835,13200,470),(-835,13500,470),(-835,13800,470)],90),
        ('OXYGENE',[(5790,y,490) for y in [6200,6500,6800,7100]],90),
        ('EAU',[(x,1970,455) for x in [-1420,-1120,-820,-520]],0),
        ('ELECTRICITE',[(x,y,450) for x in [-6370,-5900] for y in [5800,6100,6400]],90)]:
        for i,(x,y,z) in enumerate(points):assembly(theme,'ServicePipe','Reseau_'+str(i+1),x,y,yaw,z)
    # Branches join the pressure-vessel valves and switchgear cable sockets to headers.
    for row in list(report['assemblies']):
        if row['kind'] not in ['PressureVessel','PowerCabinet']:continue
        if row['name'] in ['Reserve_Tampon','Tampon_Distribution']:continue
        if row['name'].startswith('Onduleur'):continue
        theme=row['theme'];x,y,z=row['position'];low=z+(326 if row['kind']=='PressureVessel' else 305)
        high={'REACTEUR':470,'OXYGENE':490,'EAU':455,'ELECTRICITE':450}[theme]
        for key,mesh in EQ['ServicePipe'].items():
            a=spawn(theme+'_Branchement_'+row['name']+'_'+key,mesh,[x,y,(low+high)/2]);folder(a,theme)
            a.set_actor_rotation(u.Rotator(pitch=90,yaw=0,roll=0),False);a.set_actor_scale3d(u.Vector((high-low)/300,1,1))
            if key=='accent':a.get_component_by_class(u.StaticMeshComponent).set_material(0,u.load_asset(BASE+'/Materials/M_'+theme))
    # New authored game assets, placed only in free peripheral maintenance bays.
    rooms=[
      ('REACTEUR','Core',-1482.68,13460,800,800,['Prop_Barrel1','Prop_Barrel2_Closed','Prop_Chest']),
      ('REACTEUR','Injection',717.32,11060,600,400,['Prop_Desk_Small','Prop_Chair','Prop_Barrel2_Closed','Prop_Crate']),
      ('OXYGENE','O2',5450,6701.68,600,800,['Prop_Locker','Prop_Barrel2_Open','Prop_Chest','Prop_Shelves_ThinTall']),
      ('OXYGENE','Air',4250,8501.68,600,400,['Prop_Desk_Small','Prop_Chair','Prop_HealthPack_Tube','Prop_Crate']),
      ('EAU','Traitement',-904.32,2170,800,600,['Prop_Barrel1','Prop_Barrel2_Closed','Prop_Chest']),
      ('EAU','Distribution',695.68,3570,600,400,['Prop_Shelves_WideShort','Prop_Barrel1','Prop_HealthPack_Tube']),
      ('ELECTRICITE','Reseau',-6260,6400,600,800,['Prop_Desk_L','Prop_Chair','Prop_Chest','Prop_Crate']),
      ('ELECTRICITE','Batteries',-4460,8400,400,600,['Prop_Locker','Prop_Crate_Large','Prop_Shelves_ThinTall','Prop_Barrel2_Closed'])]
    sizes={'Prop_Desk_L':200,'Prop_Desk_Small':150,'Prop_Chair':105,'Prop_Locker':215,'Prop_Shelves_ThinTall':220,'Prop_Shelves_WideShort':190,'Prop_HealthPack_Tube':60,'Prop_Crate_Large':130,'Prop_Chest':85,'Prop_Crate':80,'Prop_Barrel1':115,'Prop_Barrel2_Closed':110,'Prop_Barrel2_Open':110}
    for theme,room,cx,cy,rx,ry,names in rooms:
        for index,name in enumerate(names):
            label=theme+'_'+room+'_'+name
            a=spawn(label,'/Game/ThirdParty/QuaterniusSciFi/Meshes/'+name,[cx,cy,-5000]);folder(a,theme)
            a.set_actor_scale3d(u.Vector(1,1,1));o,e=a.get_actor_bounds(False);s=sizes[name]/max(2*e.x,2*e.y,2*e.z);a.set_actor_scale3d(u.Vector(s,s,s))
            found=False
            # Near-wall bays; preserve a 240 cm cross through every room.
            candidates=[]
            for side in range(4):
                for t in range(-3,4):
                    if side in [0,1]:x=cx+(-rx+115 if side==0 else rx-115);y=cy+t*(ry-130)/3;yaw=90 if side==0 else -90
                    else:x=cx+t*(rx-130)/3;y=cy+(-ry+115 if side==2 else ry-115);yaw=0 if side==3 else 180
                    if abs(x-cx)<125 or abs(y-cy)<125:continue
                    candidates.append((x,y,yaw))
            for x,y,yaw in candidates:
                a.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False);o,e=a.get_actor_bounds(False);p=a.get_actor_location()
                a.set_actor_location(u.Vector(p.x+x-o.x,p.y+y-o.y,p.z+60-(o.z-e.z)),False,False);b=bounds(a)
                if b[0]<cx-rx+35 or b[3]>cx+rx-35 or b[1]<cy-ry+35 or b[4]>cy+ry-35:continue
                if any(overlap(b,q,15) for n,q in obstacles):continue
                found=True;break
            if not found:
                ATS.destroy_actor(a);report['skipped'].append(label);continue
            a.get_component_by_class(u.StaticMeshComponent).set_collision_profile_name('BlockAll')
            obstacles.append((a.get_actor_label(),b));report['props'].append({'label':a.get_actor_label(),'bounds':b,'room':room,'asset':name});dump()
    # A readable room identity, technical subfunctions and consistent pipe colors.
    title('REACTEUR','Titre','01 / REACTEUR\nCARBURANT - CONFINEMENT',[-1482.68,14235,545],-90,30)
    title('OXYGENE','Titre','02 / OXYGENE\nELECTROLYSE - AIR RECYCLE',[6015,6701.68,535],180,30)
    title('EAU','Titre','03 / EAU\nFILTRATION - RECYCLAGE',[-904.32,1595,485],90,30)
    title('ELECTRICITE','Titre','04 / ELECTRICITE\nDISTRIBUTION - SECOURS',[-6260,5625,500],90,30)
    titles={'RDCP_01_Energie_00310_Signaletique':'REACTEUR / CARBURANT','RDCP_01_Energie_00384_Signaletique':'INJECTION / RESERVE','RDCP_02_Mecanique_00696_Signaletique':'DISTRIBUTION ELECTRIQUE','RDCP_02_Mecanique_00765_Signaletique':'BATTERIES / ONDULEURS','RDCP_02_Mecanique_00780_Signaletique':'SECOURS ELECTRIQUE','RDCP_03_Fluides_01157_Signaletique':'PRODUCTION OXYGENE','RDCP_03_Fluides_01225_Signaletique':'FILTRATION AIR / CO2','RDCP_04_Logistique_01483_Signaletique':'TRAITEMENT DES EAUX','RDCP_04_Logistique_01501_Signaletique':'EAU PROPRE / EAU GRISE','RDCP_04_Logistique_01551_Signaletique':'DISTRIBUTION EAU','RDCP_04_Logistique_01556_Signaletique':'POMPES / CONTROLE'}
    for label,text in titles.items():
        a=existing.get(label)
        if not a:continue
        for c in a.get_components_by_class(u.TextRenderComponent):
            report['changes'].append({'actor':label,'old_text':str(c.get_editor_property('text')),'new_text':text});c.set_text(text)
    for theme,ps in {'REACTEUR':[(-1850,13200,490),(-1100,13700,490),(650,11060,460)],'OXYGENE':[(5300,6200,490),(5500,7150,490),(4250,8500,470)],'EAU':[(-1350,2050,460),(-400,2350,460),(700,3570,460)],'ELECTRICITE':[(-6200,5900,470),(-6200,6380,470),(-4460,8500,470)]}.items():
        for i,p in enumerate(ps):light(theme,'Eclairage_Service_'+str(i+1),p)
    report['saved']=u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True);dump()
except Exception:
    report['error']=traceback.format_exc();dump();raise


