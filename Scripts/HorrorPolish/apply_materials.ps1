. "$PSScriptRoot/helpers.ps1"
$m=New-UMaterial M_HP_WornSteel @(.2,.23,.25) .60 .65
$pos=Add-UExpression $m MaterialExpressionWorldPosition @{}
$normalWS=Add-UExpression $m MaterialExpressionVertexNormalWS @{}
$uv=Add-UExpression $m MaterialExpressionCustom @{Code='float2 d=WorldPos.xy-float2(-390.0,7400.0); return float2(atan2(d.y,d.x)*(96.0/6.28318530718),WorldPos.z/180.0);';OutputType='CMOT_Float2';Inputs=@(@{InputName='WorldPos'})}
Connect-UExpr $pos $uv WorldPos
$base=Add-UExpression $m MaterialExpressionTextureSample @{Texture=@{refPath='/Game/SciFi_Space_Station/Textures/Scratched_Metal/T_Metal_Scratched_INST_basecolor1.T_Metal_Scratched_INST_basecolor1'};SamplerType='SAMPLERTYPE_Color'}
Connect-UExpr $uv $base Coordinates
$mul=Add-UExpression $m MaterialExpressionMultiply @{ConstB=.42};Connect-UExpr $base $mul A RGB;Connect-UOutput $mul MP_BaseColor
Invoke-UnrealMcp recompile @{material_or_function=$m} editor_toolset.toolsets.material.MaterialTools|Out-Null
$m|ConvertTo-Json|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/worn_steel.json"
$source='/Game/FirstPerson/RDC_Materials/M_Centre_Bitume';$dest='/Game/FirstPerson/HorrorPolish_20261103/M_HP_Centre_Floor'
$f=Invoke-UnrealMcp duplicate @{path=$source;new_path=$dest} editor_toolset.toolsets.asset.AssetTools
if(-not $f.refPath){$f=@{refPath="$dest.M_HP_Centre_Floor"}}
$expr=Invoke-UnrealMcp get_expressions @{material_or_function=$f} editor_toolset.toolsets.material.MaterialTools
$pos=Add-UExpression $f MaterialExpressionWorldPosition @{}
$uv=Add-UExpression $f MaterialExpressionCustom @{Code='return WorldPos.xy/180.0;';OutputType='CMOT_Float2';Inputs=@(@{InputName='WorldPos'})};Connect-UExpr $pos $uv WorldPos
foreach($e in $expr){if($e.refPath -match 'TextureSample'){Connect-UExpr $uv $e Coordinates}}
$normal=Invoke-UnrealMcp get_property_input @{material=$f;material_property='MP_Normal'} editor_toolset.toolsets.material.MaterialTools
$scale=Add-UExpression $f MaterialExpressionConstant3Vector @{Constant=@{r=.18;g=.18;b=1;a=1}};$mul=Add-UExpression $f MaterialExpressionMultiply @{};Connect-UExpr $normal.expression $mul A RGB;Connect-UExpr $scale $mul B;Connect-UOutput $mul MP_Normal
$rough=Invoke-UnrealMcp get_property_input @{material=$f;material_property='MP_Roughness'} editor_toolset.toolsets.material.MaterialTools;Set-UProps $rough.expression @{R=.78}
Invoke-UnrealMcp recompile @{material_or_function=$f} editor_toolset.toolsets.material.MaterialTools|Out-Null
$f|ConvertTo-Json|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/floor.json"
$stone=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/concrete.json"|ConvertFrom-Json
$steel=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/steel.json"|ConvertFrom-Json
$rows=Get-Content -Raw "$PSScriptRoot/../../Saved/HorrorPolish/central_material_snapshot.json"|ConvertFrom-Json
$changes=@()
foreach($r in $rows){$changed=$false;$mats=@();foreach($mat in $r.props.OverrideMaterials){if($mat.refPath -match 'M_Centre_Pierre_Humide'){$mats+=if($r.label -match 'Ventilateur|Pale'){$m}else{$stone};$changed=$true}elseif($mat.refPath -match 'M_Centre_Bitume'){$mats+=$f;$changed=$true}elseif($mat.refPath -match 'scratched_up_steel_preview'){$mats+=$m;$changed=$true}elseif($mat.refPath -match 'WorldGridMaterial'){$mats+=$steel;$changed=$true}else{$mats+=$mat}};if($r.label -eq 'Toit_Ext'){$mats=@($m);$changed=$true};if($changed){Set-UProps $r.component @{OverrideMaterials=$mats;bCastShadowAsTwoSided=$true};$changes+=@{component=$r.component;label=$r.label;materials=$mats}}}
$changes|ConvertTo-Json -Depth 15|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/material_changes.json"
'Material assignments corrected: '+$changes.Count

