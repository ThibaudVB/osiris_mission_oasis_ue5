$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath("$PSScriptRoot/../../SourceAssets/PolyHaven")
New-Item -ItemType Directory -Force $root|Out-Null
$manifest=@()
foreach($id in @('tool_cart','metal_tool_chest','steel_frame_shelves_01')){
 $meta=Invoke-RestMethod "https://api.polyhaven.com/files/$id"
 $file=$meta.gltf.'2k'.gltf
 if(!$file.url){throw "Missing glTF for $id"}
 $dir=Join-Path $root $id
 New-Item -ItemType Directory -Force "$dir/textures"|Out-Null
 $dest=Join-Path $dir ([IO.Path]::GetFileName(([uri]$file.url).AbsolutePath))
 Invoke-WebRequest $file.url -OutFile $dest
 if((Get-FileHash $dest -Algorithm MD5).Hash -ne $file.md5){throw 'Download hash mismatch'}
 foreach($p in $file.include.PSObject.Properties){
  $target=[IO.Path]::GetFullPath((Join-Path $dir $p.Name))
  if(!$target.StartsWith($dir+[IO.Path]::DirectorySeparatorChar)){throw 'Invalid asset path'}
  New-Item -ItemType Directory -Force ([IO.Path]::GetDirectoryName($target))|Out-Null
  Invoke-WebRequest $p.Value.url -OutFile $target
  if((Get-FileHash $target -Algorithm MD5).Hash -ne $p.Value.md5){throw 'Dependency hash mismatch'}
 }
 $manifest+=@{id=$id;source="https://polyhaven.com/a/$id";license='CC0';licenseUrl='https://polyhaven.com/license';file=$dest;metadata=$file}
 $manifest|ConvertTo-Json -Depth 15|Set-Content "$root/manifest.json"
 Write-Output "Downloaded and hash-verified: $id"
}
