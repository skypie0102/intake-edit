"""Compare all integer frames of two baked demos with matching head motion.

Usage: blender -b --python-exit-code 1 --python compare_hair_motion_frames.py --
  BEFORE.blend AFTER.blend OUTPUT.json [END_FRAME]
BVH polygon-pair counts are diagnostics, not penetration or visibility metrics.
"""
import bpy,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args) in (3,4)
before,after,out=map(lambda p:Path(p).resolve(),args[:3])
end=int(args[3]) if len(args)==4 else 45
assert end>=1
def collect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental']
    rows=[]
    for frame in range(1,end+1):
        scene.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        def read(obj):
            ev=obj.evaluated_get(dg);mesh=ev.to_mesh();v=[ev.matrix_world@p.co for p in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons];tree=BVHTree.FromPolygons(v,faces);ev.to_mesh_clear();return tree,faces
        h,hp=read(bpy.data.objects['Hair']);c,_=read(bpy.data.objects['Cloak']);head,_=read(bpy.data.objects['Head'])
        self_pairs={(i,j) for i,j in h.overlap(h) if i<j and not set(hp[i]).intersection(hp[j])}
        others={}
        for label,name in (('hair_arms','Arms'),('hair_sleeves','Jacket Hands'),('hair_jacket','Jacket'),('hair_neck','Neck'),('hair_skirt','Skirt')):
            obj,_=read(bpy.data.objects[name]);others[label]=len(h.overlap(obj))
        matrix=rig.evaluated_get(dg).pose.bones['Head'].matrix
        rows.append({'frame':frame,'hair_cloak':len(h.overlap(c)),'hair_head':len(h.overlap(head)),'hair_self':len(self_pairs),**others,'head_matrix':[[matrix[i][j] for j in range(4)] for i in range(4)]})
    return rows
old,new=collect(before),collect(after)
for x,y in zip(old,new):
    assert x['frame']==y['frame']
    assert max(abs(x['head_matrix'][i][j]-y['head_matrix'][i][j]) for i in range(4) for j in range(4))<1e-5,'Head actions differ'
    del x['head_matrix'];del y['head_matrix']
changes=[n['hair_cloak']-o['hair_cloak'] for o,n in zip(old,new)]
report={'frames':len(old),'hair_cloak_before_max':max(x['hair_cloak'] for x in old),'hair_cloak_after_max':max(x['hair_cloak'] for x in new),'hair_cloak_frames_improved':sum(x<0 for x in changes),'hair_cloak_frames_equal':sum(x==0 for x in changes),'hair_cloak_frames_worse':sum(x>0 for x in changes),'before':old,'after':new}
report['other_pair_summary']={key:{'before_max':max(v[key] for v in old),'after_max':max(v[key] for v in new),'frames_worse':sum(y[key]>x[key] for x,y in zip(old,new))} for key in ('hair_head','hair_self','hair_arms','hair_sleeves','hair_jacket','hair_neck','hair_skirt')}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
print('ALL_FRAME_COMPARISON',json.dumps({k:v for k,v in report.items() if k not in ('before','after')}),flush=True)
