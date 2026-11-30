"""Create a cuff-clearance candidate from the underarm-drape scene.

Blender 4.3.2. Overwrites only the output scene; back up any edits to it first.
"""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_underarm_drape.blend'), load_ui=False)
sleeve = bpy.data.objects['Jacket Hands']
world = sleeve.matrix_world.copy()
inverse = world.inverted()
for vertex in sleeve.data.vertices:
    p = world @ vertex.co
    x = abs(p.x)
    # Retract the hidden undersleeve tip toward the shoulder on both sides.
    # The outer cloak and hand meshes remain in place; taper avoids a hard step.
    influence = max(0.0, min(1.0, (x - .53) / .13))
    p.x -= (-1.0 if p.x < 0.0 else 1.0) * .09 * influence
    vertex.co = inverse @ p
sleeve.data.update()
bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_cuff_clearance.blend'))
