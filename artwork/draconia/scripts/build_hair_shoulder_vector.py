"""Build an experimental pose-driven hair/shoulder clearance study.

The input remains intact. The output is overwritten on rebuild. This is a
pose corrective, not a dynamic collision solver; it needs per-animation review.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_pose_clearance.blend'),load_ui=False)
hair=bpy.data.objects['Hair'];rig=bpy.data.objects['Draconia Body Rig - experimental']
if hair.data.shape_keys:raise ValueError('Input hair already has shape keys; merge manually')
hair.shape_key_add(name='Basis');key=hair.shape_key_add(name='ShoulderClearance.R')
world=hair.matrix_world.copy();inverse=world.inverted()
for vertex,point in zip(hair.data.vertices,key.data):
    p=world@vertex.co;x,y,z=p
    right=max(0.,min(1.,(x+.15)/.20))
    back=max(0.,min(1.,(y+.20)/.20))
    vertical=max(0.,min(1.,(z-.75)/.30))*max(0.,min(1.,(1.85-z)/.35))
    p.y+=.12*right*back*vertical;p.x-=.08*right*back*vertical
    point.co=inverse@p
curve=key.driver_add('value');driver=curve.driver;driver.type='SCRIPTED'
var=driver.variables.new();var.name='arm_x';var.type='TRANSFORMS';target=var.targets[0]
target.id=rig;target.bone_target='UpperArm.R';target.transform_type='ROT_X';target.transform_space='LOCAL_SPACE'
t='min(max((arm_x-0.35)/0.15,0.0),1.0)'
driver.expression=f'({t})*({t})*(3.0-2.0*({t}))'
bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
assert abs(key.value)<1e-6,('Corrective should be neutral in rest pose',key.value)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_shoulder_vector.blend'))
