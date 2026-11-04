. "$PSScriptRoot/helpers.ps1"
$views=@(
 @{name='01_Central_North';x=-390;y=8750;z=220;yaw=90},
 @{name='02_Central_Core';x=-390;y=6800;z=220;yaw=90},
 @{name='03_Ring_East';x=2430;y=7200;z=220;yaw=90},
 @{name='04_Ring_West';x=-3230;y=7600;z=220;yaw=-90},
 @{name='05_Energy';x=-880;y=11400;z=220;yaw=90},
 @{name='06_Mechanical';x=-5060;y=7100;z=220;yaw=180},
 @{name='07_Fluids';x=4250;y=7350;z=220;yaw=-90},
 @{name='08_Logistics';x=-390;y=3700;z=220;yaw=-90},
 @{name='09_Connector_NE';x=4250;y=9750;z=220;yaw=90},
 @{name='10_Connector_NW';x=-4060;y=10900;z=220;yaw=90},
 @{name='11_Connector_SW';x=-4520;y=2170;z=220;yaw=0},
 @{name='12_Connector_SE';x=3950;y=3570;z=220;yaw=0})
$views|ConvertTo-Json|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/views.json"
foreach($v in $views){Invoke-UnrealMcp SetCameraTransform @{transform=@{location=@{x=$v.x;y=$v.y;z=$v.z};rotation=@{pitch=0;yaw=$v.yaw;roll=0}}} EditorToolset.EditorAppToolset|Out-Null;Start-Sleep -Milliseconds 900;$cap=Invoke-UnrealMcp CaptureViewport @{bShowUI=$false;captureTransform=$null;annotations=$null} EditorToolset.EditorAppToolset;[IO.File]::WriteAllBytes("$PSScriptRoot/../../Saved/HorrorPolish/$($v.name).png",[Convert]::FromBase64String($cap.image.data))}
'Captured '+$views.Count+' views'

