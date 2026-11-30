"""Build a separate cloak seam-UV study from the manifold checkpoint.

The source stays intact. Rebuilding overwrites only the named output; back
up edits first. This changes the UVs of sixteen small inner-back faces only.
"""
import bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_cloak_manifold_study.blend'),load_ui=False)
o=bpy.data.objects['Cloak'];m=o.data;uv=m.uv_layers.active.data;selected=[]
for p in m.polygons:
 coords=[o.matrix_world@m.vertices[k].co for k in p.vertices];c=sum(coords,Vector())/len(coords)
 if max(abs(v.x) for v in coords)<.035 and .53<c.z<1.26 and c.y>.15:
  selected.append(p.index)
  loops=list(p.loop_indices);center=sum((uv[i].uv.copy() for i in loops),Vector((0.,0.)))/len(loops)
  for i in loops:
   offset=uv[i].uv.copy()-center;uv[i].uv=(.92+offset.x*.15,.64+offset.y*.15)
print('SEAM_UV_FACES',selected,flush=True);assert len(selected)==16
bpy.context.scene.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_cloak_seam_uv_study.blend'))
