"""In-memory guard safety check: outside keys, unrelated keys, invalid setups."""
from pathlib import Path
import bpy,importlib.util
from mathutils import Quaternion
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(root/'review'/'hair_rest_turn'/'hair_motion_demo.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['Draconia Body Rig - experimental'];p=r.pose.bones['HairTip.C'];p.rotation_mode='QUATERNION'
for frame,angle in ((0,.05),(60,-.07)):
    s.frame_set(frame);p.rotation_quaternion=Quaternion((1,0,0),angle);p.keyframe_insert(data_path='rotation_quaternion',frame=frame)
s.frame_set(10);p.location.x=.123;p.keyframe_insert(data_path='location',frame=10)
a=r.animation_data.action;quat_path='pose.bones["HairTip.C"].rotation_quaternion';loc_path='pose.bones["HairTip.C"].location'
def get(path,index,frame):
    curve=a.fcurves.find(path,index=index)
    return next((key.co.y,key.interpolation) for key in curve.keyframe_points if abs(key.co.x-frame)<1e-5)
before=[get(quat_path,0,f) for f in (0,60)]+[get(loc_path,0,10)]
spec=importlib.util.spec_from_file_location('guard',Path(__file__).resolve().parent/'bake_guarded_hair_springs.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.bake_guarded(r,s,1,3)
after=[get(quat_path,0,f) for f in (0,60)]+[get(loc_path,0,10)]
assert before==after,(before,after)
print('GUARD_OUTSIDE_KEYS_AND_LOCATION_PRESERVED')
# An incompatible rotation type must fail before changing any guarded keys.
p.rotation_mode='XYZ';p.rotation_euler.x=.1;p.keyframe_insert(data_path='rotation_euler',frame=60)
try:m.bake_guarded(r,s,1,3)
except ValueError as exc:assert 'Euler/axis-angle' in str(exc)
else:raise AssertionError('Euler tip keys should be rejected')
print('GUARD_INCOMPATIBLE_ROTATION_KEYS_REJECTED')
# Refuse a setup where the hair is itself a collider for the cloak cloth.
hair=bpy.data.objects['Hair'];cloth=next(mod for mod in bpy.data.objects['Cloak'].modifiers if mod.type=='CLOTH');coll=cloth.collision_settings.collection
coll.objects.link(hair)
try:m.bake_guarded(r,s,1,3)
except ValueError as exc:assert 'may depend on hair' in str(exc)
else:raise AssertionError('Hair-dependent cloak should be rejected')
print('GUARD_HAIR_DEPENDENT_CLOAK_REJECTED')

# A collider skinned to a hair-tip bone is another unsupported dependency.
coll.objects.unlink(hair)
cloak=bpy.data.objects['Cloak'];extra=cloak.vertex_groups.new(name='HairTip.R');extra.add([0],.1,'REPLACE')
try:m.bake_guarded(r,s,1,3)
except ValueError as exc:assert 'weighted to a hair tip' in str(exc)
else:raise AssertionError('Hair-weighted collider should be rejected')
print('GUARD_HAIR_WEIGHTED_COLLIDER_REJECTED')
