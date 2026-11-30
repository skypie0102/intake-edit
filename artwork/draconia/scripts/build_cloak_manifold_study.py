"""Preserve the largest closed cloak surface as a separate study.

The source is unchanged; rebuilding overwrites only the named output. The
original overlapping center strips remain intact in the source scene.
"""
import bpy,bmesh,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_collar_relax_study.blend'),load_ui=False)
o=bpy.data.objects['Cloak'];m=o.data
if m.shape_keys:raise RuntimeError('Cloak has shape keys')
bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table()
seen=set();components=[]
for f in bm.faces:
 if f in seen:continue
 seen.add(f);stack=[f];comp=[]
 while stack:
  cur=stack.pop();comp.append(cur)
  for e in cur.edges:
   if len(e.link_faces)!=2:continue
   for adj in e.link_faces:
    if adj not in seen:seen.add(adj);stack.append(adj)
 components.append(comp)
components.sort(key=len,reverse=True);print('COMPONENTS',list(map(len,components)),flush=True)
assert list(map(len,components))==[998,54,30]
bmesh.ops.delete(bm,geom=[face for c in components[1:] for face in c],context='FACES')
assert all(len(e.link_faces)==2 for e in bm.edges),(collections.Counter(len(e.link_faces) for e in bm.edges))
print('MAIN_SHELL',len(bm.verts),len(bm.edges),len(bm.faces),flush=True)
bm.to_mesh(m);bm.free();m.update();bpy.context.scene.frame_set(1);bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_cloak_manifold_study.blend'))
