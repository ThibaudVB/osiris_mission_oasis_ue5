$ErrorActionPreference='Stop'
. "$PSScriptRoot/../HorrorPolish/helpers.ps1"
$out="$PSScriptRoot/../../Saved/LightingArt"
$lights=Get-Content "$out/lights_before.json" -Raw|ConvertFrom-Json
$changes=@()
foreach($l in $lights){
 if($l.label -notmatch '^(HP_|RDCP_|C4_|Ext1RectLight)'){continue}
 $v=@{CastShadows=$true;IndirectLightingIntensity=1.35;VolumetricScatteringIntensity=.25;SpecularScale=.30;bUseTemperature=$false}
 $color=@{r=.64;g=.84;b=1;a=1}
 $intensity=[double]$l.props.Intensity
 if($l.label -match 'Secours|Alerte|Relais_Rouge|Balise'){
  $color=@{r=1;g=.17;b=.055;a=1}; $intensity=[Math]::Min(12,$intensity); $v.AttenuationRadius=380
 } elseif($l.label -match '02_Mecanique|C4_NW'){
  $color=@{r=1;g=.73;b=.43;a=1}; $intensity*=1.3
 } elseif($l.label -match '03_Fluides|C4_NE'){
  $color=@{r=.43;g=.83;b=1;a=1}; $intensity*=1.6
 } elseif($l.label -match '04_Logistique|C4_SE'){
  $color=@{r=1;g=.83;b=.61;a=1}; $intensity*=1.3
 } elseif($l.label -match 'C4_SW'){
  $color=@{r=.62;g=1;b=.87;a=1}; $intensity*=1.5
 } elseif($l.label -match 'HP_Ring_(\d+)'){
  $i=[int]$Matches[1]; if($i -ge 6 -and $i -le 10){$color=@{r=1;g=.70;b=.40;a=1}};
  $intensity=if($i%4 -eq 2){32}else{68}; $v.AttenuationRadius=930
 } elseif($l.label -match 'HP_Spoke_2'){
  $color=@{r=1;g=.72;b=.42;a=1}; $intensity*=1.4; $v.AttenuationRadius=900
 } elseif($l.label -match 'HP_'){
  $intensity*=1.5; $v.AttenuationRadius=900
 } else {$intensity*=1.3}
 $v.LightColor=$color; $v.Intensity=$intensity
 $extra=Invoke-UnrealMcp get_properties @{instance=$l.component;properties=@('IndirectLightingIntensity','VolumetricScatteringIntensity','SpecularScale')} editor_toolset.toolsets.object.ObjectTools
 $changes+=@{actor=$l.actor;component=$l.component;label=$l.label;extraBefore=$extra;values=$v}
 $changes|ConvertTo-Json -Depth 20|Set-Content "$out/changes.json"
 Set-UProps $l.component $v
}
$posts=Invoke-UnrealMcp find_actors @{name='C4_GlobalVolume';tag='';collision_channels=@()} editor_toolset.toolsets.scene.SceneTools
if($posts.Count -ne 1){throw 'Expected one global post-process volume'}
$global=$posts[0]
if(!(Test-Path "$out/post_before.json")){@{actor=$global;props=(Invoke-UnrealMcp get_properties @{instance=$global;properties=@('Settings','BlendWeight','Priority')} editor_toolset.toolsets.object.ObjectTools)}|ConvertTo-Json -Depth 40|Set-Content "$out/post_before.json"}
Set-UProps $global @{Settings=@{bOverride_AutoExposureMinBrightness=$true;AutoExposureMinBrightness=.5;bOverride_AutoExposureMaxBrightness=$true;AutoExposureMaxBrightness=.8;bOverride_AutoExposureBias=$true;AutoExposureBias=.10;bOverride_BloomIntensity=$true;BloomIntensity=.25;bOverride_ColorSaturation=$true;ColorSaturation=@{x=1;y=1;z=1;w=.95};bOverride_ColorContrast=$true;ColorContrast=@{x=1;y=1;z=1;w=1.02};bOverride_VignetteIntensity=$true;VignetteIntensity=.12;bOverride_MotionBlurAmount=$true;MotionBlurAmount=0}}
"Retouched $($changes.Count) lights"
