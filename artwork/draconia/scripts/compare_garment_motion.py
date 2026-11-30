"""Compare mixed-motion garment intersections at integer or half frames.

Usage after --: BEFORE.blend AFTER.blend OUTPUT.json [half]
The 40-frame motions must have matching head, torso and upper-arm transforms.
These BVH pair counts are not penetration depth or visual-quality measures.
"""
import bpy,json,sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args) not in (3,4) or (len(args)==4 and args[3]!='half'):
 raise ValueError('Pass BEFORE AFTER OUTPUT [half]')
before,after,out=map(Path,args[:3]);half=len(args)==4
pairs=(('Cloak','Skirt'),('Cloak','Jacket'),('Cloak','Jacket Hands'),('Cloak','Arms'),('Cloak','Legs'),('Skirt','Legs'),('Hair','Cloak'),('Hair','Jacket Hands'),('Hair','Head'))
def collect(path):
 bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False);s=bpy.context.scene;result=[]
 for frame in range(1,41):
  s.frame_set(frame);bpy.context.view_layer.update()
  if half:
   if frame==40:break
   s.frame_set(frame,subframe=.5);bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get();trees={};faces={}
  for n in ('Cloak','Skirt','Jacket','Jacket Hands','Arms','Legs','Hair','Head'):
   ob=bpy.data.objects[n].evaluated_get(dg);mesh=ob.to_mesh();vs=[ob.matrix_world@v.co for v in mesh.vertices];fs=[tuple(p.vertices) for p in mesh.polygons];trees[n]=BVHTree.FromPolygons(vs,fs);faces[n]=fs;ob.to_mesh_clear()
  own={}
  for name in ('Cloak','Skirt','Hair'):
   own[name+' / self']=sum(1 for i,j in trees[name].overlap(trees[name]) if i<j and not set(faces[name][i]).intersection(faces[name][j]))
  r={a+' / '+b:len(trees[a].overlap(trees[b])) for a,b in pairs};r.update(own)
  rig=bpy.data.objects['Draconia Body Rig - experimental'].evaluated_get(dg)
  r['_bones']={n:[list(row) for row in rig.pose.bones[n].matrix] for n in ('Head','UpperArm.R','UpperArm.L','Torso')}
  result.append(r)
 return result
old,new=collect(before),collect(after)
for a,b in zip(old,new):
 for n in a['_bones']:
  assert max(abs(x-y) for ar,br in zip(a['_bones'][n],b['_bones'][n]) for x,y in zip(ar,br))<1e-5
 del a['_bones'];del b['_bones']
keys=old[0];summary={k:{'before_max':max(r[k] for r in old),'after_max':max(r[k] for r in new),'better':sum(b[k]<a[k] for a,b in zip(old,new)),'equal':sum(b[k]==a[k] for a,b in zip(old,new)),'worse':sum(b[k]>a[k] for a,b in zip(old,new))} for k in keys}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps({'samples':len(old),'summary':summary,'before':old,'after':new},indent=2)+'\n');print('COMPARISON',json.dumps(summary),flush=True)
