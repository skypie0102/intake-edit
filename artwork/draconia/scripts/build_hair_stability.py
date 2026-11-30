"""Build an experimental hair-stability scene from the slimmer-cloak study.

This does not modify the input. It overwrites the output, so back up edits first.
Requires Blender 4.3.2. Simulation is unbaked and must be reviewed per motion.
"""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_slimmer_cloak.blend'), load_ui=False)
hair = bpy.data.objects['Hair']
pin = hair.vertex_groups['Physics pin']
pin.remove(list(range(len(hair.data.vertices))))
# Anchor the closed, low-poly hair mesh more strongly; the lowest portion can
# still respond to forces. This trades secondary motion for shape stability.
for vertex in hair.data.vertices:
    z = (hair.matrix_world @ vertex.co).z
    value = max(0.0, min(1.0, (z - .65) / (.95 - .65)))
    if value > 0:
        pin.add([vertex.index], value, 'REPLACE')
cloth = next(mod for mod in hair.modifiers if mod.type == 'CLOTH')
cloth.settings.tension_stiffness = 50
cloth.settings.compression_stiffness = 50
cloth.settings.shear_stiffness = 50
cloth.settings.bending_stiffness = 8
cloth.settings.air_damping = 5
bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_hair_stability.blend'))
