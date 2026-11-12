"""Reject an inverted/bent wrist in the authored flashlight poses."""
import unreal,math,json,pathlib
E=unreal.AnimPoseExtensions;L=unreal.AnimPoseSpaces.LOCAL;W=unreal.AnimPoseSpaces.WORLD
rows=[]
for rig in ['Manny','MetaHuman']:
 asset=unreal.load_asset('/Game/Characters/Player/Equipment/Flashlight/Animations/A_FlashlightGrip_'+rig)
 pose=E.get_anim_pose_at_time(asset,0,unreal.AnimPoseEvaluationOptions())
 q=E.get_bone_pose(pose,'hand_r',L).rotation;r=E.get_ref_bone_pose(pose,'hand_r',L).rotation
 dot=abs(q.x*r.x+q.y*r.y+q.z*r.z+q.w*r.w)
 deviation=math.degrees(2*math.acos(min(1,dot)))
 def at(b):return E.get_bone_pose(pose,b,W).translation
 forearm=(at('hand_r')-at('lowerarm_r')).normal()
 hand=((at('index_01_r')+at('pinky_01_r'))*.5-at('hand_r')).normal()
 angle=math.degrees(math.acos(max(-1,min(1,forearm.dot(hand)))))
 assert deviation<5,(rig,'Wrist rotated away from neutral',deviation)
 assert angle<20,(rig,'Hand is not aligned with forearm',angle)
 rows.append({'rig':rig,'passed':True,'wrist_deviation_degrees':deviation,'hand_forearm_angle_degrees':angle})
(pathlib.Path(unreal.Paths.project_saved_dir())/'Flashlight/arm_alignment.json').write_text(json.dumps(rows,indent=2))
