. "$PSScriptRoot/helpers.ps1"
$rows=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/center_structure.json"|ConvertFrom-Json
$changed=@()
foreach($r in ($rows|Where-Object label -match '^Sol|sol_plat')){
 $compbefore=Invoke-UnrealMcp get_properties @{instance=$r.component;properties=@('StaticMesh','BodyInstance')} editor_toolset.toolsets.object.ObjectTools
 $name='SM_HP_Collision_'+($r.label -replace '[^a-zA-Z0-9_]','_');$path='/Game/FirstPerson/HorrorPolish_20261103/'+$name
 $new=Invoke-UnrealMcp duplicate @{path=$r.props.StaticMesh.refPath;new_path=$path} editor_toolset.toolsets.asset.AssetTools
 if(-not $new.refPath){$new=@{refPath="$path.$name"}}
 $bp=Invoke-UnrealMcp get_properties @{instance=$new;properties=@('BodySetup')} editor_toolset.toolsets.object.ObjectTools
 Set-UProps $bp.BodySetup @{CollisionTraceFlag='CTF_UseComplexAsSimple';bDoubleSidedGeometry=$true}
 Set-UProps $r.component @{StaticMesh=$new;BodyInstance=@{CollisionProfileName='BlockAll';CollisionEnabled='QueryAndPhysics'}}
 $changed+=@{actor=$r.actor;component=$r.component;label=$r.label;before=$compbefore;mesh=$new;body=$bp.BodySetup}
}
$changed|ConvertTo-Json -Depth 30|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/collision_changes.json"
$points=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/central_lights.json"|ConvertFrom-Json
$results=@();foreach($p in $points){$d=Invoke-UnrealMcp trace_world @{start=@{x=$p.x;y=$p.y;z=220};end=@{x=$p.x;y=$p.y;z=-250}} editor_toolset.toolsets.scene.SceneTools;$results+=@{name=$p.name;before=$p.floorDistance;after=$d}}
$results|ConvertTo-Json|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/floor_validation.json"
$results|ConvertTo-Json -Compress
