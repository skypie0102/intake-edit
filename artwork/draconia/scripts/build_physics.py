"""Build an experimental secondary-motion scene; run with Blender 4.3.2.
Usage: blender -b --python artwork/draconia/scripts/build_physics.py
The input is never overwritten. Inspect and retune for each animation.
"""
import bpy
from pathlib import Path

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'source/Draconia_face_controls_original.blend'), load_ui=False)
scene = bpy.context.scene
wand = bpy.data.objects.get('Wand')
if wand:
    bpy.data.objects.remove(wand, do_unlink=True)

colliders = bpy.data.collections.new('Draconia physics body colliders')
scene.collection.children.link(colliders)
for name in ('Head', 'Neck', 'Jacket', 'Jacket Hands', 'Arms', 'Legs'):
    obj = bpy.data.objects[name]
    colliders.objects.link(obj)
    mod = obj.modifiers.new('Physics body collision', 'COLLISION')
    obj.collision.thickness_outer = 0.005
    obj.collision.thickness_inner = 0.003
    obj.collision.cloth_friction = 5

# Pin the garment attachments to the already skinned base. The cloak sleeves
# stay attached to the arm rig while the lower robe can respond to motion.
def arm_weight(vertex, obj):
    ids = {g.index for g in obj.vertex_groups if g.name.startswith(('UpperArm.', 'Forearm.'))}
    return sum(g.weight for g in vertex.groups if g.group in ids)

def setup(name, low, high, mass, bending, self_distance):
    obj = bpy.data.objects[name]
    group = obj.vertex_groups.new(name='Physics pin')
    for v in obj.data.vertices:
        z = (obj.matrix_world @ v.co).z
        pin = max(0.0, min(1.0, (z - low) / (high - low)))
        if name == 'Cloak':
            pin = max(pin, min(1.0, arm_weight(v, obj) * 2.0))
        if pin > 0:
            group.add([v.index], pin, 'REPLACE')
    cloth = obj.modifiers.new('Experimental secondary motion', 'CLOTH')
    cloth.settings.quality = 8
    cloth.settings.mass = mass
    cloth.settings.bending_stiffness = bending
    cloth.settings.vertex_group_mass = group.name
    cloth.settings.pin_stiffness = 1
    cloth.collision_settings.use_collision = True
    cloth.collision_settings.collection = colliders
    cloth.collision_settings.distance_min = 0.005
    cloth.collision_settings.collision_quality = 5
    cloth.collision_settings.use_self_collision = True
    cloth.collision_settings.self_distance_min = self_distance
    cloth.point_cache.frame_start = 1
    cloth.point_cache.frame_end = 120
    return cloth

skirt = setup('Skirt', 0.70, 0.89, 0.12, 0.7, 0.004)
# Acyclic collision order: body -> skirt -> cloak -> hair. Cloth evaluates
# before its collision modifier; each garment sees only earlier colliders.
def garment_colliders(name, extra):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    for obj in colliders.objects:
        collection.objects.link(obj)
    for obj in extra:
        obj.modifiers.new('Physics garment collision', 'COLLISION')
        obj.collision.thickness_outer = 0.005
        collection.objects.link(obj)
    return collection

cloak = setup('Cloak', 0.65, 1.05, 0.22, 1.0, 0.005)
cloak.collision_settings.collection = garment_colliders('Cloak colliders', [bpy.data.objects['Skirt']])
hair = setup('Hair', 1.00, 1.45, 0.18, 1.5, 0.004)
hair.collision_settings.collection = garment_colliders('Hair colliders', [bpy.data.objects['Cloak']])
scene.frame_set(1)
bpy.ops.file.pack_all()
out = root / 'Draconia_physics_working.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SAVED', out)
