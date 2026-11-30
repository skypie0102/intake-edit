"""Build a head-aware shoulder-corrective study from the timing checkpoint.

Preserves previous scenes. Rebuilding overwrites the named output. The helper
object stores driver inputs; it is not collision response or runtime physics.
"""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_shoulder_timing.blend'),load_ui=False)
s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental'];keys=bpy.data.objects['Hair'].data.shape_keys
helper=bpy.data.objects.new('Hair shoulder corrective driver inputs',None);s.collection.objects.link(helper);helper.hide_render=True;helper.hide_set(True)
def transform_driver(prop,bone,axis,expression):
 helper[prop]=0.;fc=helper.driver_add('["'+prop+'"]');d=fc.driver;d.type='SCRIPTED';var=d.variables.new();var.name='v';var.type='TRANSFORMS';t=var.targets[0];t.id=rig;t.bone_target=bone;t.transform_type=axis;t.transform_space='LOCAL_SPACE';d.expression=expression
 return d
def smooth(t):return f'({t})*({t})*(3-2*({t}))'
old='min(max((v-.35)/.15,0),1)';new='min(max((v-.25)/.25,0),1)';gate='min(max((v+.2)/.08,0),1)'
transform_driver('Old', 'UpperArm.R','ROT_X',smooth(old)+'/1.2')
transform_driver('New', 'UpperArm.R','ROT_X',smooth(new))
transform_driver('Head gate','Head','ROT_Y',smooth(gate))
armgate='min(max((v-.55)/.25,0),1)'
transform_driver('Arm gate','UpperArm.R','ROT_X','1-'+smooth(armgate))
curve=next(c for c in keys.animation_data.drivers if c.data_path.endswith('key_blocks["ShoulderClearance.R"].value'));d=curve.driver
while d.variables:d.variables.remove(d.variables[0])
for name,prop in (('old','Old'),('new','New'),('gate','Head gate'),('armgate','Arm gate')):
 var=d.variables.new();var.name=name;var.type='SINGLE_PROP';t=var.targets[0];t.id=helper;t.data_path='["'+prop+'"]'
d.expression='old+(new-old)*gate*armgate'
s.frame_set(1);bpy.context.view_layer.update();print('DRIVERS',[(x.data_path,x.driver.is_valid) for x in helper.animation_data.drivers],d.is_valid,flush=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_head_aware.blend'))
