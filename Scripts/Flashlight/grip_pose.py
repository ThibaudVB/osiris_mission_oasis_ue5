"""Author a flashlight grip with a neutral wrist and a continuous forearm rotation."""
import unreal,math
FOLDER='/Game/Characters/Player/Equipment/Flashlight/Animations'
E=unreal.AnimPoseExtensions;W=unreal.AnimPoseSpaces.WORLD;L=unreal.AnimPoseSpaces.LOCAL

def mul(a,b):
 return unreal.Quat(a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z)
def between(a,b):
 a=a.normal();b=b.normal();v=a.cross(b);q=unreal.Quat(v.x,v.y,v.z,1+a.dot(b));q.normalize();return q

def create_pose(source,name):
 path=FOLDER+'/'+name
 p=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else unreal.EditorAssetLibrary.duplicate_asset(source.get_path_name(),path)
 idle='/Game/Characters/Player/MetaHumans_Thibaud/Thibaud/Animation/MM_Idle' if 'MetaHuman' in name else '/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle'
 pose=E.get_anim_pose_at_time(unreal.load_asset(idle),0,unreal.AnimPoseEvaluationOptions())
 pistol=E.get_anim_pose_at_time(source,0,unreal.AnimPoseEvaluationOptions())
 def g(b):return E.get_bone_pose(pose,b,W)
 def orient(b,child,direction):
  nonlocal pose
  t=g(b);delta=between(g(child).translation-t.translation,direction)
  t.rotation=mul(delta,t.rotation);pose=E.set_bone_pose(pose,t,b,W)
 # Fold the elbow below the hand. Start from the unarmed shoulder/arm roll.
 orient('upperarm_r','lowerarm_r',unreal.Vector(-.10,.50,-.86))
 orient('lowerarm_r','hand_r',unreal.Vector(.02,.24,.97))
 # The hand keeps its reference wrist rotation. Rotate the forearm as a whole
 # to turn the palm to the opposite side without bending the wrist itself.
 hand=E.get_bone_pose(pose,'hand_r',L)
 hand.rotation=E.get_ref_bone_pose(pose,'hand_r',L).rotation
 pose=E.set_bone_pose(pose,hand,'hand_r',L)
 axis=(g('hand_r').translation-g('lowerarm_r').translation).normal()
 across=g('index_01_r').translation-g('pinky_01_r').translation
 current=(across-axis*across.dot(axis)).normal()
 forward=unreal.Vector(0,-1,0);target=(forward-axis*forward.dot(axis)).normal()
 angle=math.atan2(axis.dot(current.cross(target)),current.dot(target))
 sine=math.sin(angle*.5);roll=unreal.Quat(axis.x*sine,axis.y*sine,axis.z*sine,math.cos(angle*.5))
 forearm=g('lowerarm_r');forearm.rotation=mul(roll,forearm.rotation)
 pose=E.set_bone_pose(pose,forearm,'lowerarm_r',W)
 for f in ['index','middle','ring','pinky']:
  for j,angle in [(1,-60),(2,-85),(3,-45)]:
   b=f'{f}_{j:02d}_r';t=E.get_bone_pose(pose,b,L);r=t.rotation.rotator();r.yaw=angle;t.rotation=r.quaternion();pose=E.set_bone_pose(pose,t,b,L)
 for j in [1,2,3]:
  b=f'thumb_{j:02d}_r';t=E.get_bone_pose(pistol,b,L)
  if j==3:
   r=t.rotation.rotator();r.yaw=-35;t.rotation=r.quaternion()
  pose=E.set_bone_pose(pose,t,b,L)
 c=p.get_editor_property('controller')
 for b in E.get_bone_names(pose):
  t=E.get_bone_pose(pose,b,L)
  if not c.set_bone_track_keys(b,[t.translation],[t.rotation],[t.scale3d],False):
   c.add_bone_curve(b,False)
   assert c.set_bone_track_keys(b,[t.translation],[t.rotation],[t.scale3d],False),b
 unreal.EditorAssetLibrary.save_loaded_asset(p);return p

def create_owner_pose(source,name):
 # Preserve bone lengths and wrist alignment in the local view as well.
 path=FOLDER+'/'+name
 p=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else unreal.EditorAssetLibrary.duplicate_asset(source.get_path_name(),path)
 pose=E.get_anim_pose_at_time(source,0,unreal.AnimPoseEvaluationOptions());c=p.get_editor_property('controller')
 for b in E.get_bone_names(pose):
  t=E.get_bone_pose(pose,b,L)
  if not c.set_bone_track_keys(b,[t.translation],[t.rotation],[t.scale3d],False):
   c.add_bone_curve(b,False)
   assert c.set_bone_track_keys(b,[t.translation],[t.rotation],[t.scale3d],False),b
 unreal.EditorAssetLibrary.save_loaded_asset(p);return p
