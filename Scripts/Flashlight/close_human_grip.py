"""Close Thibaud's right fist around the flashlight's 3.66 cm grip cylinder."""
import json
import math
import pathlib
import shutil
import sys
import unreal

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
OUT = ROOT / 'Saved/FlashlightGrip'
sys.path[:0] = [str(ROOT / 'Scripts/Characters'), str(ROOT / 'Scripts/Flashlight')]
from fix_human_flashlight import human_options
from grip_pose import between, mul


def apply():
    OUT.mkdir(parents=True, exist_ok=True)
    e = unreal.AnimPoseExtensions
    local, world = unreal.AnimPoseSpaces.LOCAL, unreal.AnimPoseSpaces.WORLD
    results = []
    for suffix in ['', '_Owner']:
        path = '/Game/Characters/Player/Equipment/Flashlight/Animations/A_FlashlightGrip_MetaHuman' + suffix
        source = ROOT / 'Content' / (path.removeprefix('/Game/') + '.uasset')
        backup = OUT / 'BackupBeforeClosedGrip' / source.relative_to(ROOT)
        if not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, backup)
        asset = unreal.load_asset(path)
        pose = e.get_anim_pose_at_time(asset, 0, human_options())
        def get(bone):
            return e.get_bone_pose(pose, bone, world)
        # A mostly upright forearm keeps the wrist close to neutral while the
        # row of knuckles follows the horizontal flashlight body.
        forearm = get('lowerarm_r')
        forearm.rotation = mul(between(get('hand_r').translation - forearm.translation,
            unreal.Vector(.02, .25, .968)), forearm.rotation)
        pose = e.set_bone_pose(pose, forearm, 'lowerarm_r', world)
        hand = e.get_bone_pose(pose, 'hand_r', local)
        hand.rotation = e.get_ref_bone_pose(pose, 'hand_r', local).rotation
        pose = e.set_bone_pose(pose, hand, 'hand_r', local)
        axis = (get('hand_r').translation - get('lowerarm_r').translation).normal()
        across = get('index_01_r').translation - get('pinky_01_r').translation
        current = (across - axis * across.dot(axis)).normal()
        along = unreal.Vector(0, 1, 0)
        target = (along - axis * along.dot(axis)).normal()
        angle = math.atan2(axis.dot(current.cross(target)), current.dot(target))
        s = math.sin(angle * .5)
        forearm = get('lowerarm_r')
        forearm.rotation = mul(unreal.Quat(axis.x*s, axis.y*s, axis.z*s, math.cos(angle*.5)), forearm.rotation)
        pose = e.set_bone_pose(pose, forearm, 'lowerarm_r', world)
        hand = get('hand_r')
        across = get('index_01_r').translation - get('pinky_01_r').translation
        hand.rotation = mul(between(across, along), hand.rotation)
        pose = e.set_bone_pose(pose, hand, 'hand_r', world)
        # Flex all three joints of each finger, preserving the idle finger spread.
        for finger in ['index', 'middle', 'ring', 'pinky']:
            for joint, angle in [(1, -75), (2, -100), (3, -55)]:
                bone = f'{finger}_{joint:02d}_r'
                tr = e.get_bone_pose(pose, bone, local)
                rotation = tr.rotation.rotator()
                rotation.yaw = angle
                tr.rotation = rotation.quaternion()
                pose = e.set_bone_pose(pose, tr, bone, local)
        thumb = get('thumb_01_r')
        target = (get('index_01_r').translation + get('index_02_r').translation) * .5
        thumb.rotation = mul(between(get('thumb_02_r').translation - thumb.translation,
            target - thumb.translation), thumb.rotation)
        pose = e.set_bone_pose(pose, thumb, 'thumb_01_r', world)
        for joint, angle in [(2, -35), (3, -30)]:
            bone = f'thumb_{joint:02d}_r'
            tr = e.get_bone_pose(pose, bone, local)
            rotation = tr.rotation.rotator()
            rotation.yaw = angle
            tr.rotation = rotation.quaternion()
            pose = e.set_bone_pose(pose, tr, bone, local)
        controller = asset.get_editor_property('controller')
        for bone in e.get_bone_names(pose):
            tr = e.get_bone_pose(pose, bone, local)
            ref = e.get_ref_bone_pose(pose, bone, local)
            assert controller.set_bone_track_keys(bone, [ref.translation], [tr.rotation], [ref.scale3d], False), bone
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset)
        results.append(path)
    (OUT / 'installed.json').write_text(json.dumps({'assets': results}, indent=2))


if __name__ == '__main__':
    apply()
