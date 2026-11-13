"""Editor authoring entry point; the saved WBP is the runtime interface."""
import pathlib, unreal, traceback
root=pathlib.Path(unreal.Paths.project_dir()).resolve()
try:
    for name in ['import_artwork','apply_supplied_artwork','polish_saved_widget','repair_network_events','arrange_crew','adapt_reference_scene','prepare_preview']:
        path=root/'Scripts/Lobby'/(name+'.py')
        exec(compile(path.read_text(),str(path),'exec'),{'__name__':'__main__'})
    error=root/'Saved/LobbyUI/authoring_error.txt'
    if error.exists():error.unlink()
    (root/'Saved/LobbyUI/authoring_done.txt').write_text('OK')
except:
    (root/'Saved/LobbyUI/authoring_error.txt').write_text(traceback.format_exc())
    raise
