"""Build a disposable split-seam experiment, preserving the original scene.

Usage after --: SOURCE.blend OUTPUT.blend MODE
MODE is split, pin, pin_weld, or sew. Refuses to overwrite output. These
variants are research probes, not approved model repairs.
"""
from pathlib import Path
import sys, collections
import bpy, bmesh
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=3 or args[2] not in ('split','pin','pin_weld','sew'):
    raise ValueError('Pass SOURCE OUTPUT and split, pin, pin_weld, or sew')
source,output=map(lambda p:Path(p).resolve(),args[:2]);mode=args[2]
if not source.is_file() or output.exists() or source==output:raise ValueError('Source must exist and output must be new')
output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
o=bpy.data.objects['Cloak'];mesh=o.data
if mesh.shape_keys:raise ValueError('Do not split a mesh with existing shape keys')
oldfaces=[tuple(p.vertices) for p in mesh.polygons]
bm=bmesh.new();bm.from_mesh(mesh);targets=[e for e in bm.edges if len(e.link_faces)>2]
print('SPLIT_EDGES',len(targets),flush=True);bmesh.ops.split_edges(bm,edges=targets);bm.to_mesh(mesh);bm.free();mesh.update()
lookup=collections.defaultdict(set)
for old,new in zip(oldfaces,mesh.polygons):
    if len(old)!=len(new.vertices):raise ValueError('Face order changed unexpectedly')
    for i,j in zip(old,new.vertices):lookup[i].add(j)
cloth=next(m for m in o.modifiers if m.type=='CLOTH')
seam={j for ids in lookup.values() if len(ids)>1 for j in ids}
if mode in ('pin','pin_weld'):
    o.vertex_groups[cloth.settings.vertex_group_mass].add(list(seam),1.0,'REPLACE')
if mode=='pin_weld':
    collision=next(m for m in o.modifiers if m.type=='COLLISION')
    for source_id,ids in sorted(lookup.items()):
        if len(ids)<2:continue
        group=o.vertex_groups.new(name=f'Seam weld {source_id:04d}');group.add(list(ids),1.,'REPLACE')
        mod=o.modifiers.new(name=f'Seam weld {source_id:04d}',type='WELD');mod.vertex_group=group.name;mod.merge_threshold=.012
        while list(o.modifiers).index(mod)>list(o.modifiers).index(collision):
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_move_up(modifier=mod.name)
if mode=='sew':
    bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table()
    for ids in lookup.values():
        ids=sorted(ids)
        for i in ids[1:]:
            a,b=bm.verts[ids[0]],bm.verts[i]
            if bm.edges.get((a,b)) is None:bm.edges.new((a,b))
    bm.to_mesh(mesh);bm.free();mesh.update();cloth.settings.use_sewing_springs=True;cloth.settings.sewing_force_max=100.
print('SEAM_VERTICES',len(seam),'MODE',mode,flush=True)
bpy.context.scene.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(output))
