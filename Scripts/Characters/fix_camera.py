"""Compatibility entry point: retain the restored crouch/camera and show skin + head.

Previous vertical-camera and local-hiding implementation is archived in
Saved/CharacterSetup/BackupBeforeRestoreVisibleHead/Scripts/Characters/.
"""
import sys,unreal
sys.path.insert(0,unreal.Paths.project_dir()+'Scripts/Characters')
from restore_skin_visibility import apply
if __name__=='__main__':apply()
