"""Validate preserved face data and neutral rig for the cloak shell study."""
from pathlib import Path
import bpy,bmesh,json,collections,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[1]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
    obj=bpy.data.objects['Cloak'];mesh=obj.data;uv=mesh.uv_layers.active.data
    vertices=[tuple(v.co) for v in mesh.vertices]
    weights=[tuple(sorted((obj.vertex_groups[g.group].name,round(g.weight,7)) for g in v.groups)) for v in mesh.vertices]
    def r(v):return tuple(round(float(x),7) for x in v)
    # Polygon loops keep coordinates, per-corner UVs, material and smooth flag.
    # Canonicalize cycle start but not winding; record vertex weights too.
    faces=[]
    for p in mesh.polygons:
        corners=[(r(mesh.vertices[mesh.loops[i].vertex_index].co),r(uv[i].uv),weights[mesh.loops[i].vertex_index]) for i in p.loop_indices]
        cycles=[tuple(corners[i:]+corners[:i]) for i in range(len(corners))]
        faces.append((min(cycles),p.material_index,p.use_smooth))
    bm=bmesh.new();bm.from_mesh(mesh)
    topo={'vertices':len(bm.verts),'edges':len(bm.edges),'faces':len(bm.faces),'edges_by_face_count':dict(collections.Counter(len(e.link_faces) for e in bm.edges)), 'nonmanifold_vertices':sum(not v.is_manifold for v in bm.verts), 'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges if len(e.link_faces)==2)};bm.free()
    dg=bpy.context.evaluated_depsgraph_get();trees={};polys={}
    for name in ('Cloak','Skirt','Jacket','Jacket Hands','Hair','Arms','Legs'):
        ob=bpy.data.objects[name].evaluated_get(dg);m=ob.to_mesh();vs=[ob.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];trees[name]=BVHTree.FromPolygons(vs,fs);polys[name]=fs;ob.to_mesh_clear()
    hits={n:len(trees['Cloak'].overlap(trees[n])) for n in trees if n!='Cloak'}
    hits['self']=sum(1 for i,j in trees['Cloak'].overlap(trees['Cloak']) if i<j and not set(polys['Cloak'][i]).intersection(polys['Cloak'][j]))
    return vertices,faces,topo,hits
verts0,faces0,topo0,hits0=read(root/'Draconia_collar_relax_study.blend')
verts1,faces1,topo1,hits1=read(root/'Draconia_cloak_manifold_study.blend')
missing=collections.Counter(faces1)-collections.Counter(faces0)
assert not missing,'Remaining faces changed geometry, weights, UVs, material, winding or smoothing'
assert topo0['faces']-topo1['faces']==84
assert topo1['edges_by_face_count']=={2:topo1['edges']} and topo1['nonmanifold_vertices']==0 and topo1['inconsistent_edges']==0
obj=bpy.data.objects['Cloak'];coords=[obj.matrix_world@Vector(v) for v in verts1];tree=KDTree(len(coords))
for i,v in enumerate(coords):tree.insert(v,i)
tree.balance();symmetry=max(tree.find(Vector((-v.x,v.y,v.z)))[2] for v in coords);assert symmetry<1e-4
rig=bpy.data.objects['Draconia Body Rig - experimental'];assert bpy.data.objects.get('Wand') is None
for name in ('UpperArm','Forearm','Hand','Thigh','Shin','Foot'):
 a,b=(rig.data.bones[name+'.'+side] for side in ('L','R'))
 for x,y in ((a.head_local,b.head_local),(a.tail_local,b.tail_local)):
  assert (x-Vector((-y.x,y.y,y.z))).length<1e-5
for name in ('Cloak','Skirt'):
 c=next(m for m in bpy.data.objects[name].modifiers if m.type=='CLOTH');assert c.collision_settings.use_collision and c.collision_settings.use_self_collision
for image in bpy.data.images:
 if image.source=='FILE' and image.filepath and image.name!='Render Result':assert image.packed_file
for value,key in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
 rig['Gaze_X']=value;rig.update_tag();bpy.context.view_layer.update();assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[key].value-1)<1e-3
report={'before_topology':topo0,'after_topology':topo1,'removed_faces':len(faces0)-len(faces1),'surviving_face_attribute_mismatches':sum(missing.values()),'mirror_error':symmetry,'rest_pair_counts_before':hits0,'rest_pair_counts_after':hits1}
out=root/'review/cloak_manifold_geometry.json';out.write_text(json.dumps(report,indent=2)+'\n');print('CLOAK_MANIFOLD_CHECK',json.dumps(report),flush=True)
