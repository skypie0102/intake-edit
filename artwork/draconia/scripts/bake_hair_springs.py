"""Bake damped rotational springs onto the experimental hair-tip bones.

In Blender: blender -b --python-exit-code 1 --python bake_hair_springs.py --
  INPUT_WITH_ANIMATION.blend OUTPUT.blend START END
An animation with head/torso motion must already exist. The input is never
saved. This is an experimental angular spring, not collision-aware physics.
"""
from pathlib import Path
import math, sys
import bpy
from mathutils import Quaternion, Vector

NAMES=('HairTip.L','HairTip.C','HairTip.R')
def bake(rig,scene,start,end,frequency=9.0,damping=.8,strength=.75,max_angle=.20):
    assert start <= end and all(name in rig.pose.bones for name in NAMES)
    # Re-bake only keys inside the requested range; preserve quaternion keys
    # outside it and unrelated animation. Refuse incompatible rotation modes.
    action=rig.animation_data.action if rig.animation_data else None
    if action:
        quat_paths={f'pose.bones["{name}"].rotation_quaternion' for name in NAMES}
        incompatible={f'pose.bones["{name}"].{rotation}' for name in NAMES for rotation in ('rotation_euler','rotation_axis_angle')}
        if any(curve.data_path in incompatible and len(curve.keyframe_points) for curve in action.fcurves):
            raise ValueError('Hair-tip Euler/axis-angle keys exist; use a copy and convert them before baking')
        for curve in action.fcurves:
            if curve.data_path in quat_paths:
                for index in range(len(curve.keyframe_points)-1, -1, -1):
                    key = curve.keyframe_points[index]
                    if start <= key.co.x <= end: curve.keyframe_points.remove(key, fast=True)
                curve.update()
    fps=scene.render.fps/scene.render.fps_base
    targets=[];previous_euler=None
    for frame in range(start,end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        p=rig.pose.bones['Head']
        q=p.matrix.to_quaternion() @ p.bone.matrix_local.to_quaternion().inverted()
        euler=q.to_euler('XYZ',previous_euler) if previous_euler is not None else q.to_euler('XYZ')
        targets.append(Vector(euler));previous_euler=euler.copy()
    pos=targets[0].copy();velocity=Vector((0,0,0));max_lag=0.0
    for offset,target in enumerate(targets):
        for _ in range(6):
            dt=1/(fps*6)
            acceleration=(target-pos)*(frequency*frequency)-velocity*(2*damping*frequency)
            velocity+=acceleration*dt;pos+=velocity*dt
        lag=(pos-target)*strength
        if lag.length>max_angle:lag.length=max_angle
        max_lag=max(max_lag,lag.length)
        frame=start+offset
        for name in NAMES:
            p=rig.pose.bones[name];p.rotation_mode='QUATERNION'
            local=p.bone.matrix_local.to_3x3().inverted() @ lag
            p.rotation_quaternion=Quaternion(local.normalized(),local.length) if local.length>1e-10 else Quaternion()
            p.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
    if rig.animation_data and rig.animation_data.action:
        paths={f'pose.bones["{name}"].rotation_quaternion' for name in NAMES}
        for curve in rig.animation_data.action.fcurves:
            if curve.data_path in paths:
                for key in curve.keyframe_points:
                    if start <= key.co.x <= end: key.interpolation='LINEAR'
    scene.frame_set(start)
    print('HAIR_SPRING_BAKED',start,end,'max_lag_radians',max_lag,flush=True)
    return max_lag

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args)!=4:raise ValueError('Pass input, output, start frame and end frame after --')
    source,output=map(Path,args[:2]);start,end=map(int,args[2:])
    if source.resolve()==output.resolve():raise ValueError('Output must differ from input')
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False)
    bake(bpy.data.objects['Draconia Body Rig - experimental'],bpy.context.scene,start,end)
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
