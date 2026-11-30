"""Validate rest hair topology, selected overlaps, rig and packed textures."""
from pathlib import Path
import bpy,json,statistics
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    bpy.context.scene.frame_set(1)
    hair=bpy.data.objects['Hair'];hair.data.update()
    return [(p.area,p.normal.copy(),tuple(p.vertices)) for p in hair.data.polygons]
a=read(root/'Draconia_hair_rest_clearance.blend');b=read(root/'Draconia_hair_motion_clearance.blend')
assert len(a)==len(b) and all(x[2]==y[2] for x,y in zip(a,b))
ratios=[y[0]/x[0] for x,y in zip(a,b) if x[0]>1e-10]
flips=[i for i,(x,y) in enumerate(zip(a,b)) if x[0]>1e-10 and y[0]>1e-10 and x[1].dot(y[1])<0]
small=[i for i,(x,y) in enumerate(zip(a,b)) if x[0]>1e-10 and y[0]/x[0]<.25]
assert not flips and not small
rig=bpy.data.objects['Draconia Body Rig - experimental'];hair=bpy.data.objects['Hair']
assert bpy.data.objects.get('Wand') is None
for base in ('UpperArm','Forearm','Hand','Thigh','Shin','Foot','HairTip'):
    l,r=(rig.data.bones[base+'.'+side] for side in ('L','R'))
    for x,y in ((l.head_local,r.head_local),(l.tail_local,r.tail_local)):
        assert (x-Vector((-y.x,y.y,y.z))).length<1e-5,base
for v in hair.data.vertices:
    total=sum(g.weight for g in v.groups if hair.vertex_groups[g.group].name in ('Head','HairTip.L','HairTip.C','HairTip.R'))
    assert abs(total-1)<1e-5,(v.index,total)
for value,key in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
    rig['Gaze_X']=value;rig.update_tag();bpy.context.view_layer.update()
    assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[key].value-1)<1e-3
for image in bpy.data.images:
    if image.source=='FILE' and image.filepath and image.name!='Render Result':assert image.packed_file,image.name

def tree(obj):
    evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
    vertices=[evaluated.matrix_world@v.co for v in mesh.vertices];polygons=[tuple(p.vertices) for p in mesh.polygons]
    result=BVHTree.FromPolygons(vertices,polygons);evaluated.to_mesh_clear();return result,polygons,vertices
h,faces,hair_vertices=tree(hair);c,_,_=tree(bpy.data.objects['Cloak']);head,_,_=tree(bpy.data.objects['Head'])
head_pairs=h.overlap(head)
contact_centers=[sum((hair_vertices[j] for j in faces[i]),Vector((0,0,0)))/len(faces[i]) for i in sorted({a for a,b in head_pairs})]
head_bounds={axis:[min(v[i] for v in contact_centers),max(v[i] for v in contact_centers)] for i,axis in enumerate('xyz')} if contact_centers else None
self_pairs={(i,j) for i,j in h.overlap(h) if i<j and not set(faces[i]).intersection(faces[j])}
report={'hair_polygons':len(a),'min_face_area_ratio':min(ratios),'median_face_area_ratio':statistics.median(ratios),'max_face_area_ratio':max(ratios),'flipped_faces':flips,'faces_below_quarter_area':small,'hair_cloak_pairs':len(h.overlap(c)),'hair_head_pairs':len(head_pairs),'hair_head_contact_centroid_bounds':head_bounds,'hair_self_pairs':len(self_pairs)}
assert report['hair_cloak_pairs']==0 and report['hair_self_pairs']==0,report
(root/'review'/'hair_motion_clearance_report.json').write_text(json.dumps(report,indent=2)+'\n')
print('HAIR_MOTION_CLEARANCE_OK',json.dumps(report))
