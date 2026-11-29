"""Create a sequential motion diagnostic and report mesh intersections.
Does not save the temporary pose into the working Blender file.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_physics_working.blend'), load_ui=False)
s = bpy.context.scene
rig = bpy.data.objects['Draconia Body Rig - experimental']
assert bpy.data.objects.get('Wand') is None
assert all(k in rig for k in ('Gaze_X', 'Gaze_Z', 'Brow_Raise', 'Smile'))
for name in ('Cloak', 'Skirt', 'Hair'):
    m = next(m for m in bpy.data.objects[name].modifiers if m.type == 'CLOTH')
    assert m.collision_settings.use_collision and m.collision_settings.use_self_collision
for bone, angle in [('Torso', 0.12), ('Head', -0.10), ('UpperArm.R', 0.22), ('Forearm.R', 0.25), ('Thigh.L', 0.12)]:
    p = rig.pose.bones[bone]
    p.rotation_mode = 'XYZ'
    for frame, value in [(1, 0), (20, angle), (40, 0)]:
        p.rotation_euler[1 if bone in ('Torso', 'Head') else 0] = value
        p.keyframe_insert(data_path='rotation_euler', frame=frame)

def meshdata(obj, dg):
    evaluated = obj.evaluated_get(dg)
    mesh = evaluated.to_mesh()
    coords = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    polys = [tuple(p.vertices) for p in mesh.polygons]
    evaluated.to_mesh_clear()
    return coords, polys

def inspect(frame):
    dg = bpy.context.evaluated_depsgraph_get()
    objs = {n: meshdata(bpy.data.objects[n], dg) for n in ('Cloak','Skirt','Hair','Head','Jacket','Jacket Hands','Arms','Legs')}
    trees = {n: BVHTree.FromPolygons(v, p, all_triangles=False) for n,(v,p) in objs.items()}
    pairs = [('Cloak','Skirt'),('Cloak','Jacket'),('Cloak','Jacket Hands'),('Cloak','Arms'),('Cloak','Legs'),('Skirt','Legs'),('Hair','Head')]
    hits = {a+' / '+b:len(trees[a].overlap(trees[b])) for a,b in pairs}
    print('INTERSECTIONS',frame,json.dumps(hits,sort_keys=True),flush=True)
    for name in ('Cloak', 'Skirt', 'Hair'):
        coords,_=objs[name]
        assert all(math.isfinite(c) and abs(c)<100 for v in coords for c in v), name
    return hits

s.render.resolution_x = s.render.resolution_y = 512
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.film_transparent = True
cam = s.camera
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 2.65
cam.location = (0,-6,1.25)
cam.rotation_euler = (Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.engine = 'CYCLES'
s.cycles.samples = 12
results={}
for frame in range(1,41):
    s.frame_set(frame)
    bpy.context.view_layer.update()
    if frame in (1,20,40):
        results[frame]=inspect(frame)
        s.render.filepath=str(root / 'review' / f'physics_front_{frame:03}.png')
        bpy.ops.render.render(write_still=True)
(root / 'review' / 'intersection_report.json').write_text(json.dumps(results, indent=2)+'\n')
print('CHECK_COMPLETE')
