param([string]$Suffix='after')
$ErrorActionPreference='Stop'
. "$PSScriptRoot/../HorrorPolish/client.ps1"
$views=Get-Content "$PSScriptRoot/../../Saved/HorrorPolish/views.json" -Raw|ConvertFrom-Json
foreach($v in $views){
 Invoke-UnrealMcp SetCameraTransform @{transform=@{location=@{x=$v.x;y=$v.y;z=$v.z};rotation=@{pitch=0;yaw=$v.yaw;roll=0}}} EditorToolset.EditorAppToolset|Out-Null
 Start-Sleep -Milliseconds 700
 $c=Invoke-UnrealMcp CaptureViewport @{bShowUI=$false;captureTransform=$null;annotations=$null} EditorToolset.EditorAppToolset
 [IO.File]::WriteAllBytes("$PSScriptRoot/../../Saved/LightingArt/$($v.name)_$Suffix.png",[Convert]::FromBase64String($c.image.data))
}
