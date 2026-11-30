"""Check that re-baking a demo preserves its head motion and hair results."""
import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args)==2
frames=(1,10,20,30,40,45)
def sample(path):
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),load_ui=False)
    s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental'];result=[]
    for frame in frames:
        s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        head=rig.evaluated_get(dg).pose.bones['Head'].matrix.copy()
        o=bpy.data.objects['Hair'].evaluated_get(dg);mesh=o.to_mesh();v=[o.matrix_world@p.co for p in mesh.vertices];o.to_mesh_clear()
        result.append((head,v))
    return result
before=sample(args[0]);after=sample(args[1]);maxhair=0.;maxhead=0.
for (a,va),(b,vb) in zip(before,after):
    maxhead=max(maxhead,max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4)))
    assert len(va)==len(vb)
    maxhair=max(maxhair,max((x-y).length for x,y in zip(va,vb)))
assert maxhead<1e-6 and maxhair<1e-5,(maxhead,maxhair)
print('HAIR_REBAKE_OK','head_matrix_error',maxhead,'hair_position_error',maxhair)
