"""Compare head-driven secondary hair movement and collision at sampled frames.

Usage: blender -b --python-exit-code 1 --python check_hair_motion.py -- scene.blend output_dir [turn|nod]
The diagnostic animation and reference duplicate exist only in memory.
"""
import bpy, json, math, statistics, sys, importlib.util
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
assert len(args) in (2, 3)
path, output = map(Path, args[:2]); output.mkdir(parents=True, exist_ok=True)
mode = args[2] if len(args) == 3 else 'turn'
assert mode in ('turn', 'nod')
bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False)
s = bpy.context.scene
rig = bpy.data.objects['Draconia Body Rig - experimental']
hair = bpy.data.objects['Hair']
# Reference follows the exact same armature but has no simulation. It is never
# added to the collision collection and is excluded from renders.
reference = hair.copy(); reference.data = hair.data.copy(); reference.name='Hair diagnostic skin reference'
s.collection.objects.link(reference); reference.hide_render=True
for mod in list(reference.modifiers):
    if mod.type != 'ARMATURE': reference.modifiers.remove(mod)
for name in ('HairTip.L','HairTip.C','HairTip.R'):
    group=reference.vertex_groups.get(name)
    if group: reference.vertex_groups.remove(group)
reference.vertex_groups['Head'].add(list(range(len(reference.data.vertices))),1.0,'REPLACE')
for bone, axis, values in [('Head', 0 if mode == 'nod' else 1, [0,.25,-.20,0]), ('Torso', 1, [0,.08,-.06,0])]:
    p=rig.pose.bones[bone];p.rotation_mode='XYZ'
    for frame,value in zip((1,15,30,45),values):
        p.rotation_euler[axis]=value;p.keyframe_insert(data_path='rotation_euler',frame=frame)

spec=importlib.util.spec_from_file_location('hair_springs',Path(__file__).resolve().parent/'bake_hair_springs.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
max_lag=module.bake(rig,s,1,45)
assert max_lag > .005, 'The spring produced no meaningful angular response'

def meshdata(obj,dg):
    e=obj.evaluated_get(dg);mesh=e.to_mesh()
    vertices=[e.matrix_world@v.co for v in mesh.vertices]
    polygons=[tuple(p.vertices) for p in mesh.polygons]
    e.to_mesh_clear();return vertices,polygons
s.render.resolution_x=s.render.resolution_y=512;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.film_transparent=True;s.render.engine='CYCLES';s.cycles.samples=8
cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=2.65
cam.location=(0,6,1.25);cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
result={}
for frame in range(1,46):
    s.frame_set(frame);bpy.context.view_layer.update()
    if frame not in (1,10,15,20,30,40,45):continue
    dg=bpy.context.evaluated_depsgraph_get();h,hp=meshdata(hair,dg);r,_=meshdata(reference,dg);c,cp=meshdata(bpy.data.objects['Cloak'],dg);head,headp=meshdata(bpy.data.objects['Head'],dg)
    assert len(h)==len(r)
    delta=[(a-b).length for a,b in zip(h,r)]
    htree=BVHTree.FromPolygons(h,hp);ctree=BVHTree.FromPolygons(c,cp);headtree=BVHTree.FromPolygons(head,headp)
    # Exclude the same and topologically adjacent faces from self-overlap.
    self_pairs = [(a,b) for a,b in htree.overlap(htree) if a < b and not set(hp[a]).intersection(hp[b])]
    flipped = 0; severe_area = 0
    for face in hp:
        if len(face) < 3: continue
        i,j,k = face[:3]
        normal_ref=(r[j]-r[i]).cross(r[k]-r[i]);normal=(h[j]-h[i]).cross(h[k]-h[i])
        if normal_ref.length > 1e-9:
            if normal.length / normal_ref.length < .25: severe_area += 1
            if normal.length > 1e-9 and normal.dot(normal_ref) < 0: flipped += 1
    data={'hair_cloak_pairs':len(htree.overlap(ctree)),'hair_head_pairs':len(htree.overlap(headtree)),
          'hair_self_pairs':len(self_pairs),'first_triangle_flipped':flipped,'first_triangle_under_quarter_area':severe_area,
          'secondary_mean':statistics.mean(delta),'secondary_max':max(delta),'secondary_over_1cm':sum(x>.01 for x in delta)}
    assert all(math.isfinite(x) for v in h for x in v)
    result[frame]=data;print('HAIR_SAMPLE',frame,json.dumps(data),flush=True)
    if frame in (1,15,30,45):
        s.render.filepath=str(output/f'back_{frame:03}.png');bpy.ops.render.render(write_still=True)
    if frame == 15:
        cam.location=(4,-6,1.5);cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(output/'angle_015.png');bpy.ops.render.render(write_still=True)
        cam.location=(0,6,1.25);cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
(output/'hair_motion_report.json').write_text(json.dumps(result,indent=2)+'\n')
bpy.data.objects.remove(reference,do_unlink=True)
s.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str((output/'hair_motion_demo.blend').resolve()))
print('HAIR_SPRING_CHECK_COMPLETE')
