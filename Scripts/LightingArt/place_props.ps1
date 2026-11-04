$ErrorActionPreference='Stop'
. "$PSScriptRoot/../HorrorPolish/helpers.ps1"
$rows=@(
 @{id='tool_cart';name='Atelier_Chariot';x=-6300;y=6650;yaw=0},
 @{id='steel_frame_shelves_01';name='Atelier_Rangement';x=-6400;y=6800;yaw=90},
 @{id='steel_frame_shelves_01';name='Stockage_Etagere';x=-1500;y=2450;yaw=0},
 @{id='tool_cart';name='Stockage_Chariot';x=-1000;y=2170;yaw=15},
 @{id='steel_frame_shelves_01';name='Reception_Etagere';x=480;y=3800;yaw=0},
 @{id='tool_cart';name='Reception_Chariot';x=680;y=3800;yaw=-15},
 @{id='tool_cart';name='Pompes_Chariot';x=5500;y=6950;yaw=90},
 @{id='tool_cart';name='Ventilation_Chariot';x=4400;y=8750;yaw=90}
)
$report=@()
if(Test-Path "$PSScriptRoot/../../Saved/LightingArt/props.json"){$report=@(Get-Content "$PSScriptRoot/../../Saved/LightingArt/props.json" -Raw|ConvertFrom-Json)}
foreach($p in $rows){
 $name='LA_'+$p.name
 $existing=@(Invoke-UnrealMcp find_actors @{name=$name;tag='';collision_channels=@()} editor_toolset.toolsets.scene.SceneTools)
 if($existing.Count){continue}
 $d=Invoke-UnrealMcp trace_world @{start=@{x=$p.x;y=$p.y;z=240};end=@{x=$p.x;y=$p.y;z=-200}} editor_toolset.toolsets.scene.SceneTools
 if($null -eq $d -or $d -lt 120){throw "No clear floor: $name"}
 $floor=240-$d
 $asset="/Game/ThirdParty/PolyHaven/$($p.id)/$($p.id)_2k/StaticMeshes/$($p.id)_2k"
 $scale=if($p.id -eq 'steel_frame_shelves_01'){.1}else{1}
 $a=Invoke-UnrealMcp add_to_scene_from_asset @{asset_path=$asset;name=$name;xform=@{location=@{x=$p.x;y=$p.y;z=$floor};rotation=@{pitch=0;yaw=$p.yaw;roll=0};scale=@{x=$scale;y=$scale;z=$scale}};parent=@{refPath=''};snap_to_ground=$false} editor_toolset.toolsets.scene.SceneTools
 Invoke-UnrealMcp set_actor_folder @{actor=$a;folder_path='RDC/LightingArt_20261104/Mobilier_CC0'} editor_toolset.toolsets.scene.SceneTools|Out-Null
 $c=Invoke-UnrealMcp get_root_component @{actor=$a} editor_toolset.toolsets.actor.ActorTools
 $b=Invoke-UnrealMcp get_actor_bounds @{actor=$a} editor_toolset.toolsets.actor.ActorTools
 $z=$floor+($floor-$b.min.z)
 Set-UProps $c @{RelativeLocation=@{x=$p.x;y=$p.y;z=$z};BodyInstance=@{CollisionProfileName='BlockAll'};CastShadow=$true}
 $b=Invoke-UnrealMcp get_actor_bounds @{actor=$a} editor_toolset.toolsets.actor.ActorTools
 $report+=@{actor=$a;component=$c;label=$name;asset=$asset;floor=$floor;bounds=$b}
 $report|ConvertTo-Json -Depth 15|Set-Content "$PSScriptRoot/../../Saved/LightingArt/props.json"
}
$report|Select-Object label,floor,bounds|ConvertTo-Json -Depth 6
