import bpy,importlib.util
from pathlib import Path
root=Path(__file__).resolve().parents[1]
from mathutils import Quaternion
path=str(root/'review'/'hair_spring_turn'/'hair_motion_demo.blend')
bpy.ops.wm.open_mainfile(filepath=path,load_ui=False);s=bpy.context.scene;r=bpy.data.objects['Draconia Body Rig - experimental'];p=r.pose.bones['HairTip.C'];p.rotation_mode='QUATERNION'
for f,angle in ((0,.05),(60,-.07)):
 s.frame_set(f);p.rotation_quaternion=Quaternion((1,0,0),angle);p.keyframe_insert(data_path='rotation_quaternion',frame=f)
s.frame_set(10);p.location.x=.123;p.keyframe_insert(data_path='location',frame=10)
a=r.animation_data.action;pathq='pose.bones["HairTip.C"].rotation_quaternion';pathl='pose.bones["HairTip.C"].location'
def get(path, index, frame):
 c=a.fcurves.find(path,index=index);return next((k.co.y,k.interpolation) for k in c.keyframe_points if abs(k.co.x-frame)<1e-5)
before=[get(pathq,0,f) for f in (0,60)]+[get(pathl,0,10)]
spec=importlib.util.spec_from_file_location('bake',str(root/'scripts'/'bake_hair_springs.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.bake(r,s,1,45)
after=[get(pathq,0,f) for f in (0,60)]+[get(pathl,0,10)]
assert before==after,(before,after)
print('OUTSIDE_KEYS_AND_LOCATION_PRESERVED',before)
# Incompatible Euler keys must be rejected before the baker mutates curves.
p.rotation_mode='XYZ';p.rotation_euler.x=.1;p.keyframe_insert(data_path='rotation_euler',frame=60)
try:
    m.bake(r,s,1,45)
except ValueError as exc:
    assert 'Euler/axis-angle' in str(exc)
    print('INCOMPATIBLE_ROTATION_KEYS_REJECTED')
else:
    raise AssertionError('Euler tip keys should be rejected')
