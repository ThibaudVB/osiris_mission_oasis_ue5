. "$PSScriptRoot/../HorrorPolish/client.ps1"
$routes=@(
 @{name='Reacteur_Entree';a=@(-1282.68,12550);b=@(-1282.68,13020)},
 @{name='Reacteur_Service_Est';a=@(-1090,13020);b=@(-1090,13900)},
 @{name='Reacteur_Sas_Ouest';a=@(-2400,13460);b=@(-1850,13460)},
 @{name='Injection_Entree';a=@(0,11060);b=@(850,11060)},
 @{name='Oxygene_Entree';a=@(4720,6701.68);b=@(5600,6701.68)},
 @{name='Oxygene_Air';a=@(4250,8000);b=@(4250,8810)},
 @{name='Eau_Entree';a=@(-1104.32,2880);b=@(-1104.32,2160)},
 @{name='Eau_Sas_Ouest';a=@(-1820,2170);b=@(-1150,2170)},
 @{name='Eau_Distribution';a=@(-10,3570);b=@(280,3570)},
 @{name='Electricite_Entree';a=@(-5520,6600);b=@(-6150,6600)},
 @{name='Electricite_Allee';a=@(-6150,6500);b=@(-6150,5690)},
 @{name='Batteries_Entree';a=@(-4460,7680);b=@(-4460,8890)}
)
$rows=@()
foreach($r in $routes){
 $dx=$r.b[0]-$r.a[0];$dy=$r.b[1]-$r.a[1];$len=[Math]::Sqrt($dx*$dx+$dy*$dy)
 foreach($offset in @(-42,0,42)){foreach($z in @(95,158,240)){
  $ox=-$dy/$len*$offset;$oy=$dx/$len*$offset
  $a=@{x=$r.a[0]+$ox;y=$r.a[1]+$oy;z=$z};$b=@{x=$r.b[0]+$ox;y=$r.b[1]+$oy;z=$z}
  $hit=Invoke-UnrealMcp trace_world @{start=$a;end=$b} editor_toolset.toolsets.scene.SceneTools
  $rows+=@{route=$r.name;offset=$offset;z=$z;distance=$hit;clear=($null -eq $hit)}
 }}
}
$rows|ConvertTo-Json -Depth 8|Set-Content "$PSScriptRoot/../../Saved/Maintenance/passages.json"
$rows|Group-Object route|ForEach-Object{[pscustomobject]@{route=$_.Name;clear=@($_.Group|Where-Object clear).Count;total=$_.Count}}|ConvertTo-Json -Compress
