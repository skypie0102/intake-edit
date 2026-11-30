"""Validate unchanged topology and neutral symmetry in the collar study."""
from pathlib import Path
import bpy, json, statistics
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
    ob=bpy.data.objects['Cloak'];mesh=ob.data;mesh.update()
    verts=[v.co.copy() for v in mesh.vertices]
    faces=[(tuple(p.vertices),p.area,p.normal.copy()) for p in mesh.polygons]
    trees={};polys={};dg=bpy.context.evaluated_depsgraph_get()
    for name in ('Cloak','Skirt','Jacket','Jacket Hands','Hair','Arms','Legs'):
        o=bpy.data.objects[name].evaluated_get(dg);m=o.to_mesh()
        v=[o.matrix_world@v.co for v in m.vertices];f=[tuple(p.vertices) for p in m.polygons]
        trees[name]=BVHTree.FromPolygons(v,f);polys[name]=f;o.to_mesh_clear()
    hits={name:len(trees['Cloak'].overlap(trees[name])) for name in trees if name!='Cloak'}
    hits['self']=sum(1 for i,j in trees['Cloak'].overlap(trees['Cloak']) if i<j and not set(polys['Cloak'][i]).intersection(polys['Cloak'][j]))
    return verts,faces,hits
base,faces0,hits0=read(root/'Draconia_hair_shoulder_vector.blend')
new,faces1,hits1=read(root/'Draconia_collar_relax_study.blend')
assert len(base)==len(new) and len(faces0)==len(faces1)
assert all(a[0]==b[0] for a,b in zip(faces0,faces1))
ratios=[b[1]/a[1] for a,b in zip(faces0,faces1) if a[1]>1e-10]
flips=[i for i,(a,b) in enumerate(zip(faces0,faces1)) if a[1]>1e-10 and b[1]>1e-10 and a[2].dot(b[2])<0]
assert not flips and min(ratios)>.25
obj=bpy.data.objects['Cloak'];coords=[obj.matrix_world@v for v in new];tree=KDTree(len(coords))
for i,v in enumerate(coords): tree.insert(v,i)
tree.balance();mirror=max(tree.find(Vector((-v.x,v.y,v.z)))[2] for v in coords)
assert mirror<1e-4
rig=bpy.data.objects['Draconia Body Rig - experimental']
for name in ('UpperArm','Forearm','Hand','Thigh','Shin','Foot'):
    a,b=(rig.data.bones[name+'.'+side] for side in ('L','R'))
    for v,w in ((a.head_local,b.head_local),(a.tail_local,b.tail_local)):
        assert (v-Vector((-w.x,w.y,w.z))).length<1e-5
assert bpy.data.objects.get('Wand') is None
for name in ('Cloak','Skirt'):
    c=next(m for m in bpy.data.objects[name].modifiers if m.type=='CLOTH')
    assert c.collision_settings.use_collision and c.collision_settings.use_self_collision
for image in bpy.data.images:
    if image.source=='FILE' and image.filepath and image.name!='Render Result':assert image.packed_file
for value,key in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
    rig['Gaze_X']=value;rig.update_tag();bpy.context.view_layer.update()
    assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[key].value-1)<1e-3
report={'vertices':len(new),'faces':len(faces1),'min_area_ratio':min(ratios),'median_area_ratio':statistics.median(ratios),'flipped_faces':flips,'mirror_error':mirror,'max_vertex_displacement':max((a-b).length for a,b in zip(base,new)), 'rest_contacts_before':hits0,'rest_contacts_after':hits1}
out=root/'review/collar_relax_geometry.json';out.write_text(json.dumps(report,indent=2)+'\n')
print('COLLAR_CHECK',json.dumps(report),flush=True)
