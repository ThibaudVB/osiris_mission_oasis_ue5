. "$PSScriptRoot/helpers.ps1"
$root="$PSScriptRoot/../../Saved/HorrorPolish"
$actors=@()
foreach($file in @('architecture_changes.json','material_changes.json','collision_changes.json','grate_collision_changes.json','light_changes.json','post_snapshot.json','environment_refs.json','walls.json','grating_material_before.json')){$rows=Get-Content -Raw "$root/$file"|ConvertFrom-Json;foreach($r in $rows){if($r.actor.refPath){$actors+=$r.actor.refPath}}}
foreach($line in (Get-Content "$root/created.jsonl")){$a=$line|ConvertFrom-Json;$actors+=$a.actor.refPath}
$actors+=@((Get-Content -Raw "$root/core_grating_changed.json"|ConvertFrom-Json).refPath)
$actors=@($actors|Sort-Object -Unique)
$results=@();foreach($path in $actors){$ok=Invoke-UnrealMcp save_actor @{actor=@{refPath=$path}} editor_toolset.toolsets.scene.SceneTools;$results+=@{actor=$path;saved=$ok}}
$assets=@(Invoke-UnrealMcp find_assets @{folder_path='/Game/FirstPerson/HorrorPolish_20261103';name='';recursive=$true} editor_toolset.toolsets.asset.AssetTools)
$assets+=@('/Game/FirstPerson/Lvl_FirstPerson','/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController')
Invoke-UnrealMcp save_assets @{asset_paths=$assets} editor_toolset.toolsets.asset.AssetTools|Out-Null
@{actors=$results;assets=$assets}|ConvertTo-Json -Depth 20|Set-Content "$root/save_report.json"
'Saved actor requests: '+$actors.Count+'; assets: '+$assets.Count
