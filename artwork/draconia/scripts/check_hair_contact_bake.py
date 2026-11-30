"""Check that a sampled contact bake preserved its source and animation.

Usage after --: SOURCE.blend BAKED.blend BAKE_REPORT.json VALIDATION.json
This checks stored data and cache bytes, not visual or continuous clearance.
"""
import bpy,hashlib,json,math,random,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=4:raise ValueError('Pass source, baked blend, bake report and output report')
source,baked,bake_report,out=map(lambda p:Path(p).resolve(),args)
report=json.loads(bake_report.read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest()==report['source_sha256']
def driver_fingerprint(keys):
    result=[]
    for curve in (keys.animation_data.drivers if keys.animation_data else []):
        d=curve.driver;variables=[]
        for var in d.variables:
            targets=[]
            for t in var.targets:
                targets.append((t.id.name if t.id else None,t.data_path,t.bone_target,t.transform_type,t.transform_space))
            variables.append((var.name,var.type,targets))
        result.append((curve.data_path,curve.array_index,d.type,d.expression,variables))
    return sorted(result,key=lambda x:(x[0],x[1]))
def action_fingerprint(keys):
    a=keys.animation_data.action if keys.animation_data else None
    if not a:return []
    curves=[]
    for c in a.fcurves:
        if c.data_path=='key_blocks["CollisionClearance.R"].value':continue
        curves.append((c.data_path,c.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation) for k in c.keyframe_points]))
    return sorted(curves,key=lambda x:(x[0],x[1]))
def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);hair=bpy.data.objects['Hair'];keys=hair.data.shape_keys
    return {'order':[k.name for k in keys.key_blocks],
        'data':{k.name:{'relative':k.relative_key.name,'coords':[tuple(p.co) for p in k.data],
                        'slider_min':k.slider_min,'slider_max':k.slider_max} for k in keys.key_blocks},
        'drivers':driver_fingerprint(keys),'action':action_fingerprint(keys)}
original=snapshot(source);new=snapshot(baked)
assert new['order']==original['order']+['CollisionClearance.R']
for name in original['order']:assert original['data'][name]==new['data'][name],name
assert original['drivers']==new['drivers'] and original['action']==new['action']
assert new['data']['CollisionClearance.R']['coords']==original['data']['ShoulderClearance.R']['coords']
assert new['data']['CollisionClearance.R']['relative']=='Basis'
keys=bpy.data.objects['Hair'].data.shape_keys;extra=keys.key_blocks['CollisionClearance.R']
assert not any(c.data_path=='key_blocks["CollisionClearance.R"].value' for c in keys.animation_data.drivers)
curves=[c for c in keys.animation_data.action.fcurves if c.data_path=='key_blocks["CollisionClearance.R"].value']
assert len(curves)==1 and len(curves[0].keyframe_points)==len(report['keyframes'])
assert all(k.interpolation=='LINEAR' for k in curves[0].keyframe_points)
for frame,entry in zip(curves[0].keyframe_points,report['keyframes']):
    assert abs(frame.co.x-entry['time'])<1e-6 and abs(frame.co.y-entry['value'])<1e-6
# Jumping around must recover the keyed value; no source or output is saved.
order=list(report['samples']);random.Random(71).shuffle(order);max_error=0.
for item in order:
    time=item['time'];frame=math.floor(time);bpy.context.scene.frame_set(frame,subframe=time-frame);bpy.context.view_layer.update()
    max_error=max(max_error,abs(extra.value-item['value']))
assert max_error<1e-6
source_cache=source.parent/('blendcache_'+source.stem);new_cache=baked.parent/('blendcache_'+baked.stem)
a=sorted(p.name for p in source_cache.iterdir() if p.is_file());b=sorted(p.name for p in new_cache.iterdir() if p.is_file())
assert a and a==b
for name in a:
    assert hashlib.sha256((source_cache/name).read_bytes()).digest()==hashlib.sha256((new_cache/name).read_bytes()).digest(),name
result={'source_sha256_matches':True,'existing_shapes_and_drivers_preserved':True,'existing_shape_action_curves_preserved':True,
        'added_key_matches_original_shape':True,'keyframes':len(report['keyframes']),'sampled_values':len(report['samples']),'max_shuffled_key_error':max_error,'identical_cache_files':len(a)}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+'\n');print('CONTACT_BAKE_CHECK',json.dumps(result),flush=True)
