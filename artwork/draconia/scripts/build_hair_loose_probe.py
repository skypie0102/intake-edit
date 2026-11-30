"""Recreate the rejected looser-hair probe. This overwrites only the probe."""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_clearance.blend'), load_ui=False)
hair = bpy.data.objects['Hair']
pin = hair.vertex_groups['Physics pin']
pin.remove(list(range(len(hair.data.vertices))))
for vertex in hair.data.vertices:
    z = (hair.matrix_world @ vertex.co).z
    value = max(0., min(1., (z-.85)/(1.20-.85)))
    if value: pin.add([vertex.index], value, 'REPLACE')
s = next(m for m in hair.modifiers if m.type == 'CLOTH').settings
s.tension_stiffness=25;s.compression_stiffness=25;s.shear_stiffness=15;s.bending_stiffness=3;s.air_damping=2.5
out=root/'probes'/'hair_clearance_loose'/'scene.blend'
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out))
