"""Construct a symmetric underarm drape study from the sleeve-clearance scene.

Requires Blender 4.3.2. Overwrites only the output .blend; back up edits first.
"""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_sleeve_clearance.blend'), load_ui=False)
cloak = bpy.data.objects['Cloak']
world = cloak.matrix_world.copy()
inverse = world.inverted()
for vertex in cloak.data.vertices:
    p = world @ vertex.co
    side = -1 if p.x < 0 else 1
    # Draw the stretched underarm panel inward while leaving the sleeve and
    # hem in place. Adjust both sides identically in world coordinates.
    weight = max(0.0, min(1.0, (p.z - .77) / .18)) * max(0.0, min(1.0, (1.25 - p.z) / .15))
    p.x -= side * max(0.0, abs(p.x) - .34) * weight * .7
    vertex.co = inverse @ p
cloak.data.update()

# Keep the hidden lining inside the reshaped cloak. The starting sleeve study
# used a radial factor of .7; refine to .45 in the same tapered region.
sleeve = bpy.data.objects['Jacket Hands']
world = sleeve.matrix_world.copy()
inverse = world.inverted()
for vertex in sleeve.data.vertices:
    p = world @ vertex.co
    x = abs(p.x)
    influence = max(0.0, min(1.0, (x - .22) / .16)) * max(0.0, min(1.0, (.68 - x) / .12))
    scale = (1.0 - .55 * influence) / (1.0 - .30 * influence)
    p.y = -.02 + (p.y + .02) * scale
    p.z = 1.34 + (p.z - 1.34) * scale
    vertex.co = inverse @ p
sleeve.data.update()
bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_underarm_drape.blend'))
