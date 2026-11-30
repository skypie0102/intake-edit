"""Build a slimmer sleeve study from the preserved cuff-clearance scene.

Requires Blender 4.3.2. Overwrites the output file, not the input.
"""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_cuff_clearance.blend'), load_ui=False)

# Narrow the two sleeve surfaces around the neutral arm axis. Smooth masks
# preserve the collar, torso, and underarm drape. Apply equally to both sides.
for name in ('Cloak', 'Jacket Hands'):
    obj = bpy.data.objects[name]
    world = obj.matrix_world.copy()
    inverse = world.inverted()
    for vertex in obj.data.vertices:
        p = world @ vertex.co
        x = abs(p.x)
        influence = max(0.0, min(1.0, (x - .32) / .18))
        influence *= max(0.0, min(1.0, (p.z - 1.10) / .17))
        influence *= max(0.0, min(1.0, (1.52 - p.z) / .10))
        scale = 1.0 - .40 * influence
        p.y = -.02 + (p.y + .02) * scale
        p.z = 1.34 + (p.z - 1.34) * scale
        vertex.co = inverse @ p
    obj.data.update()

# Gently taper the part of the arm inside the slimmer sleeve, fading the
# adjustment toward the visible hand so the fingers/end remain untouched.
obj = bpy.data.objects['Arms']
world = obj.matrix_world.copy()
inverse = world.inverted()
for vertex in obj.data.vertices:
    p = world @ vertex.co
    influence = max(0.0, min(1.0, (.76 - abs(p.x)) / .08))
    scale = 1.0 - .40 * influence
    p.y = -.02 + (p.y + .02) * scale
    p.z = 1.34 + (p.z - 1.34) * scale
    vertex.co = inverse @ p
obj.data.update()

# The source has some torso/hips/upper-arm influence at the cuffs. Transfer it
# gradually to the corresponding forearm to keep layers moving together.
for name in ('Cloak', 'Jacket Hands'):
    obj = bpy.data.objects[name]
    for vertex in obj.data.vertices:
        p = obj.matrix_world @ vertex.co
        alpha = max(0., min(1., (abs(p.x) - .55) / .12))
        alpha *= max(0., min(1., (p.z - 1.14) / .10))
        if not alpha:
            continue
        side = 'R' if p.x > 0 else 'L'
        target = obj.vertex_groups['Forearm.' + side]
        weights = {obj.vertex_groups[g.group].name: g.weight for g in vertex.groups}
        moved = 0.0
        for group_name in ('Hips', 'Torso', 'UpperArm.' + side):
            weight = weights.get(group_name, 0.0) * alpha
            if weight > 0:
                obj.vertex_groups[group_name].add([vertex.index], max(weights[group_name] - weight, 0.0), 'REPLACE')
                moved += weight
        if moved:
            target.add([vertex.index], weights.get(target.name, 0.0) + moved, 'REPLACE')

bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_slimmer_cloak.blend'))
