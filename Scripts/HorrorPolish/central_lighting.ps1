. "$PSScriptRoot/helpers.ps1"
$steel=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/steel.json"|ConvertFrom-Json
$cool=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/cool.json"|ConvertFrom-Json
$warm=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/warm.json"|ConvertFrom-Json
$positions=@()
for($i=0;$i -lt 16;$i++){$ang=($i*22.5+11.25)*[Math]::PI/180;$positions+=@{name=('Ring_{0:D2}' -f $i);x=(-390+2850*[Math]::Cos($ang));y=(7400+2850*[Math]::Sin($ang));yaw=($i*22.5+101.25);warm=($i%5 -eq 1);intensity=if($i%4 -eq 2){26}else{48}}}
for($axis=0;$axis -lt 4;$axis++){for($step=1;$step -le 3;$step++){$ang=$axis*[Math]::PI/2;$positions+=@{name="Spoke_${axis}_${step}";x=(-390+($step*750)*[Math]::Cos($ang));y=(7400+($step*750)*[Math]::Sin($ang));yaw=($axis*90);warm=($axis -eq 2 -and $step -eq 2);intensity=if($step -eq 2){34}else{50}}}}
$positions+=@{name='Core';x=-390;y=7400;yaw=45;warm=$false;intensity=60}
$plan=@()
foreach($p in $positions){
 $floor=Invoke-UnrealMcp trace_world @{start=@{x=$p.x;y=$p.y;z=220};end=@{x=$p.x;y=$p.y;z=-250}} editor_toolset.toolsets.scene.SceneTools
 $ceiling=Invoke-UnrealMcp trace_world @{start=@{x=$p.x;y=$p.y;z=220};end=@{x=$p.x;y=$p.y;z=550}} editor_toolset.toolsets.scene.SceneTools
 $z=[Math]::Min(340,220+$ceiling-22);if($ceiling -le 20){$z=320}
 $rot=@{pitch=0;yaw=$p.yaw;roll=0}
 $housing=New-UCube ('HP_'+$p.name+'_Housing') @{x=$p.x;y=$p.y;z=($z+10)} @{x=1.12;y=.24;z=.09} $steel $rot
 $em=if($p.warm){$warm}else{$cool}
 New-UCube ('HP_'+$p.name+'_Diffuser') @{x=$p.x;y=$p.y;z=($z+4)} @{x=1.0;y=.13;z=.025} $em $rot|Out-Null
 $a=New-UActor RectLight ('HP_'+$p.name+'_Light') @{x=$p.x;y=$p.y;z=$z} @{pitch=-90;yaw=$p.yaw;roll=0}
 $c=Invoke-UnrealMcp get_root_component @{actor=$a} editor_toolset.toolsets.actor.ActorTools
 Set-UProps $c @{Mobility='Movable';IntensityUnits='Candelas';Intensity=$p.intensity;AttenuationRadius=760;SourceWidth=100;SourceHeight=13;CastShadows=$true;bUseTemperature=$true;Temperature=if($p.warm){3100}else{4700};LightColor=@{r=1;g=1;b=1;a=1};IndirectLightingIntensity=1;VolumetricScatteringIntensity=.25;BarnDoorAngle=65;BarnDoorLength=12}
 $plan+=@{name=$p.name;actor=$a;component=$c;x=$p.x;y=$p.y;z=$z;floorDistance=$floor;ceilingDistance=$ceiling;intensity=$p.intensity}
 $plan|ConvertTo-Json -Depth 12|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/central_lights.json"
}
'Central lights installed: '+$plan.Count
