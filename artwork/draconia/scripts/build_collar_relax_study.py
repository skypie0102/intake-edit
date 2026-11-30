"""Build an experimental symmetric collar relaxation from the preserved scene.

The input stays intact; rebuilding overwrites only the named output. Review
all garment layers and poses because surface-pair counts can regress.
"""
import bpy
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_shoulder_vector.blend'),load_ui=False)
o=bpy.data.objects['Cloak'];m=o.data;neighbors=[set() for v in m.vertices]
for edge in m.edges:
 a,b=edge.vertices;neighbors[a].add(b);neighbors[b].add(a)
coords=[v.co.copy() for v in m.vertices];world=o.matrix_world.copy()
for v in m.vertices:
 p=world@coords[v.index];mask=max(0,min(1,(p.z-1.0)/.2))*max(0,min(1,(1.55-p.z)/.1))*max(0,min(1,(.38-abs(p.x))/.12))
 if neighbors[v.index]:
  avg=sum((coords[k] for k in neighbors[v.index]),Vector())/len(neighbors[v.index]);v.co=coords[v.index].lerp(avg,.10*mask)
m.update();bpy.context.scene.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_collar_relax_study.blend'))
