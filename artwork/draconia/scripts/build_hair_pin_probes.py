"""Rebuild two exploratory hair pinning scenes from the cuff candidate.

Overwrites the probe scenes, not the primary working file. Blender 4.3.2.
"""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parents[1]
for low, high, folder in ((.85, 1.20, 'hair_pin_085'), (.95, 1.25, 'hair_pin_095')):
    bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_cuff_clearance.blend'), load_ui=False)
    hair = bpy.data.objects['Hair']
    pin = hair.vertex_groups['Physics pin']
    pin.remove(list(range(len(hair.data.vertices))))
    for vertex in hair.data.vertices:
        z = (hair.matrix_world @ vertex.co).z
        value = max(0., min(1., (z - low) / (high - low)))
        if value:
            pin.add([vertex.index], value, 'REPLACE')
    out = root / 'probes' / folder / 'scene.blend'
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
