"""Locate intersecting cloak/jacket polygons at rest; does not modify scene."""
from pathlib import Path
import bpy, json
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_cuff_clearance.blend'), load_ui=False)
bpy.context.scene.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
def data(name):
    obj = bpy.data.objects[name].evaluated_get(dg)
    mesh = obj.to_mesh()
    vertices = [obj.matrix_world @ v.co for v in mesh.vertices]
    polygons = [tuple(p.vertices) for p in mesh.polygons]
    tree = BVHTree.FromPolygons(vertices, polygons)
    return obj, vertices, polygons, tree

a, av, af, at = data('Cloak')
b, bv, bf, bt = data('Jacket')
pairs = at.overlap(bt)
def bounds(vertices, polygons, indices):
    centers = [sum((vertices[j] for j in polygons[i]), vertices[0] * 0) / len(polygons[i]) for i in sorted(indices)]
    if not centers:
        return {'unique_polygons': 0, 'centroid_bounds': None}
    return {'unique_polygons': len(centers), 'centroid_bounds': {axis: [min(v[i] for v in centers), max(v[i] for v in centers)] for i, axis in enumerate('xyz')}}
report = {'frame': 1, 'intersecting_polygon_pairs': len(pairs), 'cloak': bounds(av, af, {i for i, _ in pairs}), 'jacket': bounds(bv, bf, {j for _, j in pairs}), 'interpretation': 'Polygon centroid bounds do not establish whether intersections are visible or intentional.'}
a.to_mesh_clear(); b.to_mesh_clear()
(root / 'review' / 'cuff_collar_intersections.json').write_text(json.dumps(report, indent=2) + '\n')
print('COLLAR_INTERSECTIONS', json.dumps(report))
