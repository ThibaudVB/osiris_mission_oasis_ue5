. "$PSScriptRoot/client.ps1"
function Set-UProps($Instance,$Values){$ok=Invoke-UnrealMcp set_properties @{instance=$Instance;values=($Values|ConvertTo-Json -Depth 60 -Compress)} editor_toolset.toolsets.object.ObjectTools;if($ok -ne $true){throw 'Property edit failed'}}
function Add-UExpression($Material,[string]$Class,$Values){$e=Invoke-UnrealMcp add_expression @{material_or_function=$Material;expression_class=@{refPath="/Script/Engine.$Class"}} editor_toolset.toolsets.material.MaterialTools;if($Values){Set-UProps $e $Values};return $e}
function Connect-UOutput($Expr,[string]$Property,[string]$Output=''){Invoke-UnrealMcp connect_to_output @{expression=$Expr;output_name=$Output;material_property=$Property} editor_toolset.toolsets.material.MaterialTools|Out-Null}
function Connect-UExpr($From,$To,[string]$Input,[string]$Output=''){Invoke-UnrealMcp connect_expressions @{from_expression=$From;from_output_name=$Output;to_expression=$To;to_input_name=$Input} editor_toolset.toolsets.material.MaterialTools|Out-Null}
function New-UMaterial([string]$Name,$Color,[double]$Rough=.6,[double]$Metal=.0,[double]$Emit=0){
 $path="/Game/FirstPerson/HorrorPolish_20261103/$Name";if(Invoke-UnrealMcp exists @{path=$path} editor_toolset.toolsets.asset.AssetTools){return @{refPath="$path.$Name"}}
 $m=Invoke-UnrealMcp create_material @{folder_path='/Game/FirstPerson/HorrorPolish_20261103';asset_name=$Name} editor_toolset.toolsets.material.MaterialTools
 $base=Add-UExpression $m MaterialExpressionConstant3Vector @{Constant=@{r=$Color[0];g=$Color[1];b=$Color[2];a=1}};Connect-UOutput $base MP_BaseColor
 $r=Add-UExpression $m MaterialExpressionConstant @{R=$Rough};Connect-UOutput $r MP_Roughness
 $mval=Add-UExpression $m MaterialExpressionConstant @{R=$Metal};Connect-UOutput $mval MP_Metallic
 if($Emit -gt 0){$e=Add-UExpression $m MaterialExpressionConstant3Vector @{Constant=@{r=($Color[0]*$Emit);g=($Color[1]*$Emit);b=($Color[2]*$Emit);a=1}};Connect-UOutput $e MP_EmissiveColor}
 Invoke-UnrealMcp recompile @{material_or_function=$m} editor_toolset.toolsets.material.MaterialTools|Out-Null;return $m
}
function New-UActor([string]$Class,[string]$Name,$Location,$Rotation=@{pitch=0;yaw=0;roll=0},$Scale=@{x=1;y=1;z=1}){
 $a=Invoke-UnrealMcp add_to_scene_from_class @{actor_type=@{refPath="/Script/Engine.$Class"};name=$Name;xform=@{location=$Location;rotation=$Rotation;scale=$Scale}} editor_toolset.toolsets.scene.SceneTools
 Invoke-UnrealMcp set_actor_folder @{actor=$a;folder_path='RDC/HorrorPolish_20261103'} editor_toolset.toolsets.scene.SceneTools|Out-Null
 $entry=@{actor=$a;label=$Name};$entry|ConvertTo-Json -Compress|Add-Content "$PSScriptRoot/../../Saved/HorrorPolish/created.jsonl"
 return $a
}
function New-UCube([string]$Name,$Location,$Scale,$Material,$Rotation=@{pitch=0;yaw=0;roll=0}){
 $a=New-UActor StaticMeshActor $Name $Location $Rotation $Scale
 $c=Invoke-UnrealMcp get_root_component @{actor=$a} editor_toolset.toolsets.actor.ActorTools
 Set-UProps $c @{StaticMesh=@{refPath='/Engine/BasicShapes/Cube.Cube'};OverrideMaterials=@($Material);CastShadow=$true;bCastShadowAsTwoSided=$true}
 return $a
}
