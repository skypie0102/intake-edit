"""Create a sequential motion diagnostic and report mesh intersections.
Does not save the temporary pose into the working Blender file.
"""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
assert len(args) == 2, 'Pass scene path and output folder after --'
scene_path, output = map(Path, args)
bpy.ops.wm.open_mainfile(filepath=str(scene_path.resolve()), load_ui=False)
s = bpy.context.scene
rig = bpy.data.objects['Draconia Body Rig - experimental']
assert bpy.data.objects.get('Wand') is None
assert all(k in rig for k in ('Gaze_X', 'Gaze_Z', 'Brow_Raise', 'Smile'))
from mathutils.kdtree import KDTree
for base in ('UpperArm','Forearm','Hand','Thigh','Shin','Foot'):
    a,b=(rig.data.bones[base+'.'+side] for side in ('L','R'))
    for x,y in ((a.head_local,b.head_local),(a.tail_local,b.tail_local)):
        assert (x-Vector((-y.x,y.y,y.z))).length<1e-5, base
for name in ('Arms','Cloak','Jacket Hands','Legs'):
    o=bpy.data.objects[name]; coords=[o.matrix_world @ v.co for v in o.data.vertices]
    tree=KDTree(len(coords))
    for i,v in enumerate(coords): tree.insert(v,i)
    tree.balance()
    error=max(tree.find(Vector((-v.x,v.y,v.z)))[2] for v in coords)
    print('MIRROR_ERROR',name,error,flush=True)
    assert error<1e-4, (name,error)
for value,key in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
    rig['Gaze_X']=value; rig.update_tag(); bpy.context.view_layer.update()
    assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[key].value-1)<1e-3
rig['Gaze_X']=0; rig.update_tag(); bpy.context.view_layer.update()
review=output.resolve();review.mkdir(parents=True, exist_ok=True)
for name in ('Cloak', 'Skirt'):
    m = next(m for m in bpy.data.objects[name].modifiers if m.type == 'CLOTH')
    assert m.collision_settings.use_collision and m.collision_settings.use_self_collision
hair_cloth = [m for m in bpy.data.objects['Hair'].modifiers if m.type == 'CLOTH']
if hair_cloth:
    assert hair_cloth[0].collision_settings.use_collision and hair_cloth[0].collision_settings.use_self_collision
else:
    # Later studies use weighted hair-tip bones, not a hair cloth modifier.
    assert all(name in rig.pose.bones for name in ('HairTip.L', 'HairTip.C', 'HairTip.R'))
# Lower both straight arms from the T-pose and bend each elbow, then return.
# Rotations are constructed around each bone head in armature coordinates.
for frame in (1, 20, 40):
    s.frame_set(frame)
    for side, sign in (('R', 1), ('L', -1)):
        for base, angle in (('UpperArm', .70), ('Forearm', .30)):
            p = rig.pose.bones[base + '.' + side]
            p.rotation_mode = 'QUATERNION'
            p.rotation_quaternion = (1, 0, 0, 0)
            bpy.context.view_layer.update()
            if frame == 20:
                p.matrix = Matrix.Translation(p.head) @ Matrix.Rotation(sign * angle, 4, 'Y') @ Matrix.Translation(-p.head) @ p.matrix
                bpy.context.view_layer.update()
            p.keyframe_insert(data_path='rotation_quaternion', frame=frame)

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
    pairs = [('Cloak','Skirt'),('Cloak','Jacket'),('Cloak','Jacket Hands'),('Cloak','Arms'),('Cloak','Legs'),('Skirt','Legs'),('Hair','Head'),('Hair','Cloak'),('Hair','Jacket'),('Jacket Hands','Arms')]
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
    if frame in (1,5,10,15,20,25,30,35,40):
        results[frame]=inspect(frame)
        if frame in (1,20,40):
            s.render.filepath=str(review / f'physics_front_{frame:03}.png')
            bpy.ops.render.render(write_still=True)
        if frame == 20:
            cam.location=(4,-6,1.5)
            cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
            s.render.filepath=str(review/'physics_angle_020.png');bpy.ops.render.render(write_still=True)
            cam.location=(0,-6,1.25)
            cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
(review / 'intersection_report.json').write_text(json.dumps(results, indent=2)+'\n')
cam.location=(4,-6,1.5)
cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
s.frame_set(1);s.render.filepath=str(review/'neutral_angle.png');bpy.ops.render.render(write_still=True)
cam.location=(0,6,1.25)
cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(review/'neutral_back.png');bpy.ops.render.render(write_still=True)
print('CHECK_COMPLETE')
