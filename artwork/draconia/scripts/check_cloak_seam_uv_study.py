"""Check the UV-only seam edit and unchanged meshes/rig in the neutral study."""
from pathlib import Path
import bpy,bmesh,json,collections
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
changed_faces={254,374,415,904,915,918,944,945,946,948,966,983,984,985,987,996}
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();result={}
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        m=o.data
        shape=None
        if m.shape_keys:
            shape={k.name:[tuple(p.co) for p in k.data] for k in m.shape_keys.key_blocks}
        result[o.name]={'coords':[tuple(v.co) for v in m.vertices], 'edges':[tuple(e.vertices) for e in m.edges],
          'polys':[(tuple(p.vertices),p.material_index,p.use_smooth) for p in m.polygons],
          'weights':[tuple(sorted((o.vertex_groups[g.group].name,g.weight) for g in v.groups)) for v in m.vertices],
          'uvs':[[tuple(layer.data[i].uv) for i in range(len(layer.data))] for layer in m.uv_layers],
          'uv_loops':[tuple(p.loop_indices) for p in m.polygons], 'shape':shape,
          'materials':[x.name if x else None for x in m.materials]}
    rig=bpy.data.objects['Draconia Body Rig - experimental'];bones={b.name:(tuple(b.head_local),tuple(b.tail_local)) for b in rig.data.bones}
    cloak=bpy.data.objects['Cloak'];bm=bmesh.new();bm.from_mesh(cloak.data)
    topology={'vertices':len(bm.verts),'edges':len(bm.edges),'faces':len(bm.faces),'edge_face_counts':dict(collections.Counter(len(e.link_faces) for e in bm.edges)),'nonmanifold_vertices':sum(not v.is_manifold for v in bm.verts),'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges if len(e.link_faces)==2)};bm.free()
    assert bpy.data.objects.get('Wand') is None
    for name in ('Cloak','Skirt'):
        c=next(m for m in bpy.data.objects[name].modifiers if m.type=='CLOTH');assert c.collision_settings.use_collision and c.collision_settings.use_self_collision
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath and im.name!='Render Result':assert im.packed_file
    return result,bones,topology
base,b0,t0=read(root/'Draconia_cloak_manifold_study.blend')
new,b1,t1=read(root/'Draconia_cloak_seam_uv_study.blend')
assert base.keys()==new.keys() and b0==b1 and t0==t1
assert t1['edge_face_counts']=={2:t1['edges']} and t1['nonmanifold_vertices']==0 and t1['inconsistent_edges']==0
for name in base:
    for key in base[name]:
        if name=='Cloak' and key=='uvs':continue
        assert base[name][key]==new[name][key],(name,key)
a,b=base['Cloak'],new['Cloak'];assert len(a['uvs'])==len(b['uvs'])==1
u0,u1=a['uvs'][0],b['uvs'][0];changed=set()
def signed_area(points):return sum(x[0]*y[1]-y[0]*x[1] for x,y in zip(points,points[1:]+points[:1]))/2
ratios=[]
for i,loops in enumerate(a['uv_loops']):
    aa=[u0[j] for j in loops];bb=[u1[j] for j in loops]
    if aa!=bb:
        changed.add(i);area0=signed_area(aa);area1=signed_area(bb)
        assert abs(area0)>1e-10 and area0*area1>0 and abs(area1)>1e-9
        ratios.append(area1/area0)
assert changed==changed_faces,changed
rig=bpy.data.objects['Draconia Body Rig - experimental']
for name in ('UpperArm','Forearm','Hand','Thigh','Shin','Foot'):
    a,b=(rig.data.bones[name+'.'+side] for side in ('L','R'))
    for x,y in ((a.head_local,b.head_local),(a.tail_local,b.tail_local)):
        assert (x-Vector((-y.x,y.y,y.z))).length<1e-5
for value,key in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
    rig['Gaze_X']=value;rig.update_tag();bpy.context.view_layer.update();assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[key].value-1)<1e-3
report={'topology':t1,'changed_cloak_uv_faces':sorted(changed),'uv_area_ratio_min':min(ratios),'uv_area_ratio_max':max(ratios),'other_mesh_data_matches':True,'bone_rest_positions_match':True}
out=root/'review/cloak_seam_uv_geometry.json';out.write_text(json.dumps(report,indent=2)+'\n');print('SEAM_UV_CHECK',json.dumps(report),flush=True)
