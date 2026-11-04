import unreal, json, pathlib, traceback
root = pathlib.Path(unreal.Paths.project_dir())
out = root / 'Saved/LightingArt/imports.json'
results = []
try:
    for item in json.loads((root / 'SourceAssets/PolyHaven/manifest.json').read_text(encoding='utf-8-sig')):
        existing = unreal.EditorAssetLibrary.list_assets('/Game/ThirdParty/PolyHaven/' + item['id'])
        if existing:
            results.append({'id': item['id'], 'assets': list(existing)})
            continue
        task = unreal.AssetImportTask()
        task.filename = item['file']
        task.destination_path = '/Game/ThirdParty/PolyHaven/' + item['id']
        task.automated = True
        task.save = True
        task.replace_existing = False
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        results.append({'id': item['id'], 'assets': list(task.imported_object_paths)})
        out.write_text(json.dumps(results, indent=2))
    out.write_text(json.dumps(results, indent=2))
except Exception:
    (root / 'Saved/LightingArt/import_error.txt').write_text(traceback.format_exc())
    raise
