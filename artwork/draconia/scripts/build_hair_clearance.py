"""Create an experimental back-hair clearance scene from the stability study.

Requires Blender 4.3.2; overwrites only the output file. Back up edits first.
"""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_hair_stability.blend'), load_ui=False)
hair = bpy.data.objects['Hair']
world = hair.matrix_world.copy()
inverse = world.inverted()
for vertex in hair.data.vertices:
    p = world @ vertex.co
    # Shift the lower, rear-facing section back to reduce initial interpenetration.
    # The upper head and forward fringe fade to zero influence.
    influence = max(0., min(1., (1.48 - p.z) / .28))
    influence *= max(0., min(1., (p.y + .06) / .14))
    p.y += .12 * influence
    vertex.co = inverse @ p
hair.data.update()
bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_hair_clearance.blend'))
