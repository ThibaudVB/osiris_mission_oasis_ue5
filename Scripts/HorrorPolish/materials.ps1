. "$PSScriptRoot/helpers.ps1"
$source='/Game/FirstPerson/RDC_Materials/M_Centre_Pierre_Humide'
$dest='/Game/FirstPerson/HorrorPolish_20261103/M_HP_Centre_Concrete'
$m=Invoke-UnrealMcp duplicate @{path=$source;new_path=$dest} editor_toolset.toolsets.asset.AssetTools
if(-not $m.refPath){$m=@{refPath="$dest.M_HP_Centre_Concrete"}}
$expr=Invoke-UnrealMcp get_expressions @{material_or_function=$m} editor_toolset.toolsets.material.MaterialTools
$pos=Add-UExpression $m MaterialExpressionWorldPosition @{}
$uv=Add-UExpression $m MaterialExpressionCustom @{Code='float2 d = WorldPos.xy - float2(-390.0,7400.0); return float2(atan2(d.y,d.x)*(96.0/6.28318530718),WorldPos.z/200.0);';OutputType='CMOT_Float2';Inputs=@(@{InputName='WorldPos'})}
Connect-UExpr $pos $uv WorldPos
foreach($e in $expr){if($e.refPath -match 'MaterialExpressionTextureSample_'){Connect-UExpr $uv $e Coordinates}}
$normal=Invoke-UnrealMcp get_property_input @{material=$m;material_property='MP_Normal'} editor_toolset.toolsets.material.MaterialTools
$scale=Add-UExpression $m MaterialExpressionConstant3Vector @{Constant=@{r=.22;g=.22;b=1;a=1}}
$mul=Add-UExpression $m MaterialExpressionMultiply @{}
Connect-UExpr $normal.expression $mul A RGB;Connect-UExpr $scale $mul B
$norm=Add-UExpression $m MaterialExpressionNormalize @{};Connect-UExpr $mul $norm VectorInput;Connect-UOutput $norm MP_Normal
$rough=Invoke-UnrealMcp get_property_input @{material=$m;material_property='MP_Roughness'} editor_toolset.toolsets.material.MaterialTools;Set-UProps $rough.expression @{R=.7}
$base=Invoke-UnrealMcp get_property_input @{material=$m;material_property='MP_BaseColor'} editor_toolset.toolsets.material.MaterialTools;Set-UProps $base.expression @{ConstB=.32}
$spec=Invoke-UnrealMcp get_property_input @{material=$m;material_property='MP_Specular'} editor_toolset.toolsets.material.MaterialTools;Set-UProps $spec.expression @{R=.22}
Invoke-UnrealMcp recompile @{material_or_function=$m} editor_toolset.toolsets.material.MaterialTools|Out-Null
$m|ConvertTo-Json|Set-Content "$PSScriptRoot/../../Saved/HorrorPolish/concrete.json"
'Concrete material prepared'
