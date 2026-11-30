"""Check saved cloth caches after reopening, including random frame access.

Usage after --: UNBAKED.blend BAKED.blend REPORT.json END_FRAME
Compares sequential playback and detects polygon-pair contacts; a contact
count is not a measurement of visual penetration or production readiness.
"""
import json, math, random, sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(args) != 4: raise ValueError('Pass unbaked blend, baked blend, report and end frame')
base, baked, report = (Path(v).resolve() for v in args[:3])
end = int(args[3])
pairs = [('Cloak','Skirt'), ('Cloak','Jacket'), ('Cloak','Jacket Hands'),
         ('Cloak','Arms'), ('Cloak','Legs'), ('Skirt','Legs'), ('Hair','Cloak')]
names = sorted({n for pair in pairs for n in pair})
def open_scene(path, expect_baked):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    for name in ('Skirt', 'Cloak'):
        cloth = next(m for m in bpy.data.objects[name].modifiers if m.type == 'CLOTH')
        if expect_baked:
            assert cloth.point_cache.is_baked and cloth.point_cache.use_disk_cache
            assert cloth.point_cache.frame_start == 1 and cloth.point_cache.frame_end == end
    return s

def sample(s, frame):
    s.frame_set(frame); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    verts, trees, faces = {}, {}, {}
    for name in names:
        obj = bpy.data.objects[name].evaluated_get(dg); mesh = obj.to_mesh()
        vs = [tuple(obj.matrix_world @ v.co) for v in mesh.vertices]
        fs = [tuple(p.vertices) for p in mesh.polygons]
        assert all(math.isfinite(c) and abs(c)<100 for v in vs for c in v), (name, frame)
        verts[name], faces[name] = vs, fs
        trees[name] = BVHTree.FromPolygons(vs, fs)
        obj.to_mesh_clear()
    hits = {a+' / '+b: len(trees[a].overlap(trees[b])) for a,b in pairs}
    for name in ('Cloak', 'Skirt'):
        hits[name+' nonadjacent self'] = sum(1 for i,j in trees[name].overlap(trees[name])
            if i < j and not set(faces[name][i]).intersection(faces[name][j]))
    return verts, hits

def difference(a,b):
    out={}
    for name in ('Cloak','Skirt'):
        assert len(a[name]) == len(b[name])
        out[name] = max(math.dist(x,y) for x,y in zip(a[name],b[name]))
    return out

s = open_scene(base, False); baseline = {}
for f in range(1,end+1): baseline[f] = sample(s,f)
s = open_scene(baked, True); sequential = {}
for f in range(1,end+1): sequential[f] = sample(s,f)
s = open_scene(baked, True); frames = list(range(1,end+1)); random.Random(73).shuffle(frames)
random_access = {f:sample(s,f) for f in frames}
errors = {str(f):difference(sequential[f][0],random_access[f][0]) for f in frames}
max_random = {name:max(v[name] for v in errors.values()) for name in ('Cloak','Skirt')}
assert max(max_random.values()) < 1e-6, ('random cache mismatch', max_random)
comparison = {str(f):difference(baseline[f][0],sequential[f][0]) for f in range(1,end+1)}
result = {'frames':end, 'random_access_max_vertex_error':max_random,
          'unbaked_sequential_vs_baked_max_vertex_error':{name:max(v[name] for v in comparison.values()) for name in ('Cloak','Skirt')},
          'sampled_frame_contacts':{str(f):sequential[f][1] for f in range(1,end+1)},
          'baseline_frame_contacts':{str(f):baseline[f][1] for f in range(1,end+1)},
          'sequential_vertex_errors':comparison}
report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(result,indent=2)+'\n')
print('BAKE_CHECK',json.dumps({k:v for k,v in result.items() if k not in ('sampled_frame_contacts','baseline_frame_contacts','sequential_vertex_errors')}),flush=True)
