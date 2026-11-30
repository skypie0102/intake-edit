"""Compare static arm/head pose grid; cloth is deliberately disabled.

Usage after --: BEFORE.blend AFTER.blend REPORT.json. This diagnoses only the
listed hair-pair overlaps and is not a dynamic or continuous collision test.
"""
import bpy,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=3:raise ValueError('Pass before, after and report')
before,after,out=map(lambda x:Path(x).resolve(),args)
angles=(-.6,-.3,0,.1,.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,1.0);head_angles=(-.45,-.4,-.35,-.325,-.3,-.275,-.25,-.225,-.2,-.175,-.16,-.155,-.15,-.145,-.14,-.135,-.13,-.125,-.12,-.1,0,.15,.3,.45)
def collect(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);s=bpy.context.scene;s.frame_set(1)
 for n in ('Cloak','Skirt'):
  for mod in bpy.data.objects[n].modifiers:
   if mod.type=='CLOTH':mod.show_viewport=False
 rig=bpy.data.objects['Draconia Body Rig - experimental'];arm=rig.pose.bones['UpperArm.R'];head=rig.pose.bones['Head'];arm.rotation_mode=head.rotation_mode='XYZ';out=[]
 for x in angles:
  for y in head_angles:
   arm.rotation_euler=(x,0,0);head.rotation_euler=(0,y,0);rig.update_tag();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();trees={};face={}
   for name in ('Hair','Cloak','Head','Jacket Hands','Arms','Jacket'):
    ob=bpy.data.objects[name].evaluated_get(dg);m=ob.to_mesh();v=[ob.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices) for p in m.polygons];trees[name]=BVHTree.FromPolygons(v,f);face[name]=f;ob.to_mesh_clear()
   h=trees['Hair'];r={n:len(h.overlap(t)) for n,t in trees.items() if n!='Hair'};r['self']=sum(1 for i,j in h.overlap(h) if i<j and not set(face['Hair'][i]).intersection(face['Hair'][j]));r.update({'arm_x':x,'head_y':y});out.append(r)
 return out
a,b=collect(before),collect(after);assert all(x['arm_x']==y['arm_x'] and x['head_y']==y['head_y'] for x,y in zip(a,b));keys=('Cloak','Head','Jacket Hands','Arms','Jacket','self');summary={k:{'before_max':max(r[k] for r in a),'after_max':max(r[k] for r in b),'improved':sum(y[k]<x[k] for x,y in zip(a,b)),'equal':sum(y[k]==x[k] for x,y in zip(a,b)),'worse':sum(y[k]>x[k] for x,y in zip(a,b))} for k in keys};report={'samples':len(a),'comparison':summary,'before':a,'after':b,'note':'Static poses with cloth modifiers disabled; no dynamic collision is assessed.'};out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n');print('POSE_GRID',json.dumps(summary),flush=True)
