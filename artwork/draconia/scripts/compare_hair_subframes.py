"""Compare two baked animations at half-frame intervals.

Usage after --: BEFORE.blend AFTER.blend OUTPUT.json END_FRAME
Both simulations are advanced sequentially through each whole and half frame.
A sampled BVH test does not establish continuous collision-free motion.
"""
import bpy,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=4:raise ValueError('Pass before, after, output, and end frame')
before,after,out=map(lambda p:Path(p).resolve(),args[:3]);end=int(args[3]);assert end>1

def collect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental'];rows=[]
    for frame in range(1,end):
        s.frame_set(frame);bpy.context.view_layer.update()
        s.frame_set(frame,subframe=.5);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        def tree(name):
            obj=bpy.data.objects[name].evaluated_get(dg);mesh=obj.to_mesh()
            vertices=[obj.matrix_world@v.co for v in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons]
            t=BVHTree.FromPolygons(vertices,faces);obj.to_mesh_clear();return t,faces
        hair,faces=tree('Hair');cloak,_=tree('Cloak');head,_=tree('Head')
        own={(i,j) for i,j in hair.overlap(hair) if i<j and not set(faces[i]).intersection(faces[j])}
        others={}
        for label,name in (('hair_arms','Arms'),('hair_sleeves','Jacket Hands'),('hair_jacket','Jacket'),('hair_neck','Neck'),('hair_skirt','Skirt')):
            obj,_=tree(name);others[label]=len(hair.overlap(obj))
        matrix=rig.evaluated_get(dg).pose.bones['Head'].matrix
        rows.append({'time':frame+.5,'hair_cloak':len(hair.overlap(cloak)),'hair_head':len(hair.overlap(head)),
                     'hair_self':len(own),**others,'head_matrix':[[matrix[i][j] for j in range(4)] for i in range(4)]})
    return rows
old,new=collect(before),collect(after)
for x,y in zip(old,new):
    assert x['time']==y['time']
    assert max(abs(x['head_matrix'][i][j]-y['head_matrix'][i][j]) for i in range(4) for j in range(4))<1e-5,'Head actions differ'
    del x['head_matrix'];del y['head_matrix']
changes=[n['hair_cloak']-o['hair_cloak'] for o,n in zip(old,new)]
keys=('hair_head','hair_self','hair_arms','hair_sleeves','hair_jacket','hair_neck','hair_skirt')
report={'half_frames':len(old),'hair_cloak_before_max':max(x['hair_cloak'] for x in old),'hair_cloak_after_max':max(x['hair_cloak'] for x in new),
        'hair_cloak_frames_improved':sum(x<0 for x in changes),'hair_cloak_frames_equal':sum(x==0 for x in changes),'hair_cloak_frames_worse':sum(x>0 for x in changes),
        'other_pair_summary':{key:{'before_max':max(v[key] for v in old),'after_max':max(v[key] for v in new),'frames_worse':sum(y[key]>x[key] for x,y in zip(old,new))} for key in keys},'before':old,'after':new}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
print('HALF_FRAME_COMPARISON',json.dumps({k:v for k,v in report.items() if k not in ('before','after')}),flush=True)
