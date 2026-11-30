"""Build the rejected visual-facing probe. Pass new output blend after --."""
import bpy,bmesh,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=1:raise ValueError('Pass a new output blend path')
out=Path(args[0]).resolve()
if out.exists():raise ValueError('Output already exists')
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_collar_relax_study.blend'),load_ui=False)
s=bpy.context.scene;cloak=bpy.data.objects['Cloak'];seam=cloak.copy();seam.data=cloak.data.copy();seam.name='Cloak seam visual facing'
for coll in cloak.users_collection:coll.objects.link(seam)
for m in list(seam.modifiers):seam.modifiers.remove(m)
def components(bm):
 seen=set();comps=[]
 for f in bm.faces:
  if f in seen:continue
  seen.add(f);stack=[f];comp=[]
  while stack:
   cur=stack.pop();comp.append(cur)
   for e in cur.edges:
    if len(e.link_faces)!=2:continue
    for other in e.link_faces:
     if other not in seen:seen.add(other);stack.append(other)
  comps.append(comp)
 return sorted(comps,key=len,reverse=True)
def prune(obj,keep_main):
 bm=bmesh.new();bm.from_mesh(obj.data);cs=components(bm);assert [len(x) for x in cs]==[998,54,30]
 trash=[f for c in (cs[1:] if keep_main else cs[:1]) for f in c];bmesh.ops.delete(bm,geom=trash,context='FACES');bm.to_mesh(obj.data);bm.free();obj.data.update()
prune(cloak,True);prune(seam,False)
tri=cloak.modifiers.new('Triangulate for seam binding','TRIANGULATE')
bpy.context.view_layer.objects.active=cloak
while list(cloak.modifiers).index(tri)>next(i for i,m in enumerate(cloak.modifiers) if m.type=='COLLISION'):
 bpy.ops.object.modifier_move_up(modifier=tri.name)
modifier=seam.modifiers.new('Follow simulated cloak','SURFACE_DEFORM');modifier.target=cloak
s.frame_set(1);bpy.context.view_layer.objects.active=seam;seam.select_set(True);bpy.context.view_layer.update()
result=bpy.ops.object.surfacedeform_bind(modifier=modifier.name)
print('BIND',result,modifier.is_bound,'TARGET',cloak.name,'FACES',len(seam.data.polygons),flush=True)
assert modifier.is_bound
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out))
