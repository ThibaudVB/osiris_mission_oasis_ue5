. "$PSScriptRoot/helpers.ps1"
$posts=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/post_snapshot.json"|ConvertFrom-Json
foreach($p in $posts){if($p.label -ne 'C4_GlobalVolume'){Set-UProps $p.actor @{BlendWeight=0.0}}}
$global=$posts|Where-Object label -eq 'C4_GlobalVolume'
$s=@{bOverride_AutoExposureMethod=$true;autoExposureMethod='AEM_Histogram';bOverride_AutoExposureMinBrightness=$true;autoExposureMinBrightness=.30;bOverride_AutoExposureMaxBrightness=$true;autoExposureMaxBrightness=1.25;bOverride_AutoExposureBias=$true;autoExposureBias=-.35;bOverride_AutoExposureSpeedUp=$true;autoExposureSpeedUp=2.0;bOverride_AutoExposureSpeedDown=$true;autoExposureSpeedDown=.65;bOverride_WhiteTemp=$true;whiteTemp=6500;bOverride_WhiteTint=$true;whiteTint=0;bOverride_ColorSaturation=$true;colorSaturation=@{x=1;y=1;z=1;w=.9};bOverride_ColorContrast=$true;colorContrast=@{x=1;y=1;z=1;w=1.04};bOverride_ColorGamma=$true;colorGamma=@{x=1;y=1;z=1;w=1};bOverride_ColorGain=$true;colorGain=@{x=1;y=1;z=1;w=1};bOverride_ColorOffset=$true;colorOffset=@{x=0;y=0;z=0;w=0};bOverride_BloomIntensity=$true;bloomIntensity=.18;bOverride_LensFlareIntensity=$true;lensFlareIntensity=0;bOverride_VignetteIntensity=$true;vignetteIntensity=.18;bOverride_MotionBlurAmount=$true;motionBlurAmount=.12;bOverride_SceneFringeIntensity=$true;sceneFringeIntensity=0;bOverride_LumenSceneLightingQuality=$true;lumenSceneLightingQuality=2;bOverride_LumenSceneDetail=$true;lumenSceneDetail=2;bOverride_LumenFinalGatherQuality=$true;lumenFinalGatherQuality=2;bOverride_LumenReflectionQuality=$true;lumenReflectionQuality=2;bOverride_LumenSkylightLeaking=$true;lumenSkylightLeaking=0}
Set-UProps $global.actor @{Settings=$s;Priority=10;bUnbound=$true;BlendWeight=1}
$lights=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/light_snapshot.json"|ConvertFrom-Json
$changes=@()
foreach($l in $lights){
 if($l.label -eq 'DirectionalLight'){Set-UProps $l.component @{Intensity=.02};$changes+=@{actor=$l.actor;reason='Exterior sunlight reduced for enclosed station'};continue}
 if($l.props.RelativeLocation.y -lt 1500){continue}
 $v=@{CastShadows=$true;IndirectLightingIntensity=1.0;VolumetricScatteringIntensity=.3}
 $red=($l.props.LightColor.r -gt ($l.props.LightColor.g*1.6) -and $l.props.LightColor.r -gt ($l.props.LightColor.b*1.6))
 if($red){$v.AttenuationRadius=[Math]::Min(500,$l.props.AttenuationRadius);$v.Intensity=[Math]::Min(20,$l.props.Intensity)}
 elseif($l.label -match 'Ext1RectLight'){$v.Intensity=22;$v.AttenuationRadius=700;$v.bUseTemperature=$true;$v.Temperature=4300;$v.LightColor=@{r=1;g=1;b=1;a=1};$v.SourceWidth=100;$v.SourceHeight=20}
 elseif($l.label -match 'Guidage|Lumiere|Travail|Key|Froid|Ventilation|Etabli'){$v.bUseTemperature=$true;$v.Temperature=if($l.label -match '03_Fluides|C4_NE'){5100}elseif($l.label -match '02_Mecanique|C4_NW'){3700}elseif($l.label -match 'C4_SW'){4600}else{4200};$v.LightColor=@{r=.95;g=1;b=.97;a=1};$v.SourceRadius=12;$v.AttenuationRadius=[Math]::Min(850,$l.props.AttenuationRadius)}
 Set-UProps $l.component $v;$changes+=@{actor=$l.actor;values=$v}
}
$changes|ConvertTo-Json -Depth 15|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/light_changes.json"
$env=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/environment_components.json"|ConvertFrom-Json
$sky=($env|Where-Object label -eq 'SkyLight').components|Where-Object refPath -match 'SkyLightComponent0'
$before=Invoke-UnrealMcp get_properties @{instance=$sky;properties=@('Intensity','LightColor','bRealTimeCapture')} editor_toolset.toolsets.object.ObjectTools
@{component=$sky;props=$before}|ConvertTo-Json -Depth 10|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/skylight_before.json"
Set-UProps $sky @{Intensity=.025;LightColor=@{r=.65;g=.75;b=1;a=1}}
$steel=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/steel.json"|ConvertFrom-Json
New-UCube HP_Central_Roof_Seal @{x=-390;y=7400;z=465} @{x=64;y=64;z=.30} $steel|Out-Null
New-UCube HP_Central_Underdeck_Seal @{x=-390;y=7400;z=-145} @{x=64;y=64;z=.30} $steel|Out-Null
$walls=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/walls.json"|ConvertFrom-Json
foreach($w in $walls){if($w.props.OverrideMaterials.refPath -match 'WorldGridMaterial'){Set-UProps $w.component @{OverrideMaterials=@($steel)}};Set-UProps $w.component @{bCastShadowAsTwoSided=$true}}
'Base pass applied: '+$changes.Count+' lights'
