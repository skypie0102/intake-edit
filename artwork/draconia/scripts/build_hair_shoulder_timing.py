"""Build a pose-driven hair-clearance study from the preserved UV candidate.

The previous scene remains untouched. This builder overwrites its named
output; back up edits first. The adjustment is not collision simulation.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_cloak_seam_uv_study.blend'),load_ui=False)
hair=bpy.data.objects['Hair'];keys=hair.data.shape_keys;basis=keys.key_blocks['Basis'];key=keys.key_blocks['ShoulderClearance.R']
for point,base in zip(key.data,basis.data):point.co=base.co+(point.co-base.co)*1.2
curve=next(c for c in keys.animation_data.drivers if c.data_path.endswith('key_blocks["ShoulderClearance.R"].value'))
t='min(max((arm_x-0.25)/0.25,0.0),1.0)';curve.driver.expression=f'({t})*({t})*(3.0-2.0*({t}))'
keys.update_tag();hair.data.update();bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
assert abs(key.value)<1e-6,'The new corrective must remain inactive in the neutral pose'
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_shoulder_timing.blend'))
