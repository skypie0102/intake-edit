"""Validate head-aware driver after reopening and out-of-order frame changes.

Usage after --: DEMO.blend REPORT.json END_FRAME. Checks hair only; cloth is
not validated here. Does not establish collision-free or seamless animation.
"""
import bpy,json,math,random,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=3:raise ValueError('Pass demo, report, end frame')
source,out=map(lambda x:Path(x).resolve(),args[:2]);end=int(args[2])
if end<2:raise ValueError('End frame must be at least 2')
def open_scene():
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    return bpy.context.scene,bpy.data.objects['Hair'],bpy.data.objects['Hair shoulder corrective driver inputs']
def collect(s,hair,helper,f):
    s.frame_set(f);bpy.context.view_layer.update();key=hair.data.shape_keys.key_blocks['ShoulderClearance.R']
    values=[float(helper[n]) for n in ('Old','New','Head gate','Arm gate')]
    expected=values[0]+(values[1]-values[0])*values[2]*values[3]
    assert abs(key.value-expected)<1e-5,(f,key.value,expected,values)
    dg=bpy.context.evaluated_depsgraph_get();obj=hair.evaluated_get(dg);mesh=obj.to_mesh()
    vertices=[tuple(obj.matrix_world@v.co) for v in mesh.vertices];obj.to_mesh_clear()
    assert all(math.isfinite(c) for v in vertices for c in v)
    return {'key':key.value,'vertices':vertices}
s,h,helper=open_scene();sequential={f:collect(s,h,helper,f) for f in range(1,end+1)}
s,h,helper=open_scene();order=list(range(1,end+1));random.Random(19).shuffle(order);random_access={f:collect(s,h,helper,f) for f in order}
max_key=max(abs(sequential[f]['key']-random_access[f]['key']) for f in order)
max_vertex=max(math.dist(a,b) for f in order for a,b in zip(sequential[f]['vertices'],random_access[f]['vertices']))
assert max_key<1e-6 and max_vertex<1e-6,(max_key,max_vertex)
report={'frames':end,'max_key_random_access_error':max_key,'max_hair_vertex_random_access_error':max_vertex,'driver_key_values':{str(f):sequential[f]['key'] for f in range(1,end+1)}}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n');print('HEAD_AWARE_ACTION',json.dumps({k:v for k,v in report.items() if k!='driver_key_values'}),flush=True)
