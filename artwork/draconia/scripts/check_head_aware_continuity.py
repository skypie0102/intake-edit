"""Check the corrective's driver curve and pose-update continuity.

Tests independent arm/head sweeps in the neutral Blender scene; this is not a
collision or arbitrary-animation proof. The source is opened but never saved.
"""
from pathlib import Path
import bpy,json,math
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_head_aware.blend'),load_ui=False)
rig=bpy.data.objects['Draconia Body Rig - experimental'];arm=rig.pose.bones['UpperArm.R'];head=rig.pose.bones['Head'];arm.rotation_mode=head.rotation_mode='XYZ'
helper=bpy.data.objects['Hair shoulder corrective driver inputs'];key=bpy.data.objects['Hair'].data.shape_keys.key_blocks['ShoulderClearance.R']
def smooth(x):
    x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def expected(ax,hy):
    old=smooth((ax-.35)/.15)/1.2;new=smooth((ax-.25)/.25)
    hg=smooth((hy+.2)/.08);ag=1.-smooth((ax-.55)/.25)
    return old+(new-old)*hg*ag
def sample(ax,hy):
    arm.rotation_euler=(ax,0,0);head.rotation_euler=(0,hy,0);rig.update_tag();bpy.context.view_layer.update()
    value=float(key.value);pred=expected(ax,hy);assert math.isfinite(value) and abs(value-pred)<1e-4,(ax,hy,value,pred)
    assert all(c.driver.is_valid for c in helper.animation_data.drivers)
    return value
sweeps={}
for name,poses in [('arm',[(i*.005,0.) for i in range(201)]),('head',[(.5,-.30+i*.0025) for i in range(121)])]:
    vals=[sample(ax,hy) for ax,hy in poses];steps=[abs(b-a) for a,b in zip(vals,vals[1:])]
    sweeps[name]={'samples':len(vals),'max_adjacent_key_change':max(steps),'min':min(vals),'max':max(vals)}
    assert max(steps)<.05,(name,max(steps))
# Verify drivers update correctly when an animator jumps between unrelated poses.
for ax,hy in ((.5,0.),(.8,-.3),(.375,-.16),(0.,0.),(.5,0.)):
    sample(ax,hy)
report={'sweeps':sweeps,'expected_formula_checked':True,'note':'Smooth driver values do not establish collision-free motion.'}
out=root/'review/hair_head_aware_continuity.json';out.write_text(json.dumps(report,indent=2)+'\n');print('HEAD_AWARE_CONTINUITY',json.dumps(report),flush=True)
