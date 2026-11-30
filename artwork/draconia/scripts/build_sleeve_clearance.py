"""Build an experimental undersleeve-clearance candidate from the T-pose scene.

Run from any directory with Blender 4.3.2. This overwrites only the output scene;
back up any edits to it first. The T-pose input is never modified.
"""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_neutral_T_pose.blend'), load_ui=False)
obj = bpy.data.objects['Jacket Hands']
world = obj.matrix_world.copy()
inverse = world.inverted()
for vertex in obj.data.vertices:
    p = world @ vertex.co
    x = abs(p.x)
    # Reduce the hidden sleeve's cross-section away from its attachment and
    # cuff, retaining the original cuff and hand clearance. Mirrored by x.
    shoulder = max(0.0, min(1.0, (x - 0.22) / 0.16))
    cuff = max(0.0, min(1.0, (0.68 - x) / 0.12))
    scale = 1.0 - 0.30 * shoulder * cuff
    p.y = -0.02 + (p.y + 0.02) * scale
    p.z = 1.34 + (p.z - 1.34) * scale
    vertex.co = inverse @ p
obj.data.update()
bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_sleeve_clearance.blend'))
