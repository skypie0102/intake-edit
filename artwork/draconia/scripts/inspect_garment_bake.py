"""Locate cloak self-intersections and measure cached cloth displacement.

Usage after --: BAKED.blend REPORT.json. Polygon intersections and distances
are diagnostics only; contact location is an average of face centroids.
"""
from pathlib import Path
import collections, json, math, statistics, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2: raise ValueError('Pass baked blend and output report')
source, output = map(lambda x:Path(x).resolve(), args)
frames=(1,10,20,30,40)
def open_scene(disable_cloth):
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    for name in ('Cloak','Skirt'):
        cloth=next(m for m in bpy.data.objects[name].modifiers if m.type=='CLOTH')
        assert cloth.point_cache.is_baked
        if disable_cloth: cloth.show_viewport=False
    return bpy.context.scene

def get_mesh(name):
    obj=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=obj.to_mesh()
    verts=[obj.matrix_world@v.co for v in mesh.vertices]
    faces=[tuple(p.vertices) for p in mesh.polygons]
    normals=[p.normal.copy() for p in mesh.polygons]
    obj.to_mesh_clear(); return verts,faces,normals

s=open_scene(False); animated={}; findings={}
for frame in frames:
    s.frame_set(frame);bpy.context.view_layer.update()
    for name in ('Cloak','Skirt'):
        v,f,n=get_mesh(name);animated[(frame,name)]=v
        if name!='Cloak': continue
        tree=BVHTree.FromPolygons(v,f)
        pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i]).intersection(f[j])]
        zones=collections.Counter(); opposing=0
        for i,j in pairs:
            center=(sum((v[k] for k in f[i]),Vector())/len(f[i])+sum((v[k] for k in f[j]),Vector())/len(f[j]))/2
            zones[tuple(round(x,1) for x in center)]+=1
            opposing += n[i].dot(n[j])<-.5
        findings[str(frame)]={'nonadjacent_self_pairs':len(pairs),'opposing_normals':opposing,
          'top_centroid_zones':[{'position':position,'pairs':count} for position,count in zones.most_common(12)]}
s=open_scene(True);displacement={}
for frame in frames:
    s.frame_set(frame);bpy.context.view_layer.update();displacement[str(frame)]={}
    for name in ('Cloak','Skirt'):
        verts,_,_=get_mesh(name)
        distances=[(a-b).length for a,b in zip(animated[(frame,name)],verts)]
        displacement[str(frame)][name]={'max':max(distances),'mean':statistics.mean(distances),'over_0_01':sum(x>.01 for x in distances)}
report={'cloak_self_contact_locations':findings,'cloth_vs_rig_only_displacement':displacement,
        'note':'Self pairs can include intentional layers or seams. Displacement uses scene units; sample-only diagnostics do not determine visible defects.'}
output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n')
print('GARMENT_INSPECTION',json.dumps(report),flush=True)
