"""Compare evaluated world-space mesh vertices over 40 sequential frames.

Usage after --: BEFORE.blend AFTER.blend OUTPUT.json. Intended for the UV-only
study and the fixed mesh set below; this does not validate all possible poses.
"""
import bpy,math,json,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=3:raise ValueError('Pass before, after and output')
before,after,out=map(lambda x:Path(x).resolve(),args)
names=['Cloak','Skirt','Hair','Arms','Jacket','Jacket Hands','Legs','Plane.001']
def read(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);s=bpy.context.scene;frames={}
 for f in range(1,41):
  s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();row={}
  for name in names:
   o=bpy.data.objects[name].evaluated_get(dg);m=o.to_mesh();vs=[tuple(o.matrix_world@v.co) for v in m.vertices];o.to_mesh_clear();assert all(math.isfinite(c) for v in vs for c in v);row[name]=vs
  frames[f]=row
 return frames
old,new=read(before),read(after);summary={}
for n in names:
 vals=[]
 for f in old:
  a,b=old[f][n],new[f][n];assert len(a)==len(b);vals.extend(math.dist(x,y) for x,y in zip(a,b))
 summary[n]=max(vals,default=0)
assert max(summary.values())<1e-6,summary
out.parent.mkdir(parents=True,exist_ok=True)
print('DYNAMIC_MESH_MAX_ERROR',json.dumps(summary),flush=True)
out.write_text(json.dumps({'frames':40,'world_vertex_max_error':summary},indent=2)+'\n')
