"""Build a separate extreme shoulder/head diagnostic action.

Usage after --: NEW_OUTPUT.blend. The source neutral scene stays unchanged.
"""
import bpy,importlib.util,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=1:raise ValueError('Pass a new output blend path')
out=Path(args[0]).resolve()
if out.exists():raise ValueError('Output already exists')
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_head_aware.blend'),load_ui=False)
s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental']
for bone,axis,angle in (('UpperArm.R',0,1.0),('Head',1,-.45)):
    p=rig.pose.bones[bone];p.rotation_mode='XYZ'
    for frame,value in ((1,0.),(20,angle),(40,0.)):
        p.rotation_euler[axis]=value;p.keyframe_insert(data_path='rotation_euler',frame=frame)
spec=importlib.util.spec_from_file_location('hair_springs',root/'scripts/bake_hair_springs.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.bake(rig,s,1,40)
s.frame_end=40;s.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('STRESS_ACTION_SAVED',out,flush=True)
