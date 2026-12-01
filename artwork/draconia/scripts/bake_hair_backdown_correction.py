"""Bake an experimental sampled back/down hair correction into a copy.

Usage after --: BAKED_INPUT.blend NEW_OUTPUT_DIRECTORY START END
Requires the project's head-aware rig, the original driven shoulder shape key,
and baked disk caches for cloak/skirt covering the range. The input and its
cache are never overwritten. A new directory is required; the output blend
keeps the input basename and a copy of its adjacent blendcache directory.

This is an offline sampled morph search, not a physics solver, penetration
measurement, continuous collision detection, or a guarantee of clearance.
Review the output against the actual animation and at additional subframes.
"""
from pathlib import Path
import bpy, hashlib, json, math, shutil, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=4:raise ValueError('Pass baked input blend, new output directory, start, end')
source=Path(args[0]).resolve();destination=Path(args[1]).resolve();start,end=map(int,args[2:])
cache_dir=source.parent/('blendcache_'+source.stem)
if not source.is_file() or not cache_dir.is_dir():raise ValueError('Input blend and adjacent disk cache directory must exist')
if destination.exists() or start<1 or start>=end:raise ValueError('Output directory must be new; use positive start and a later end')
if destination==source.parent or destination in source.parents or destination==cache_dir or cache_dir in destination.parents:
    raise ValueError('Output directory must not contain the input or be inside its cache')
source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False);scene=bpy.context.scene
hair=bpy.data.objects['Hair'];keys=hair.data.shape_keys
if not keys or not keys.use_relative:raise ValueError('Expected relative hair shape keys')
basis=keys.key_blocks['Basis'];reference=keys.key_blocks['ShoulderClearance.R']
if reference.relative_key!=basis or 'BackDownClearance.R' in keys.key_blocks:
    raise ValueError('Expected the original shoulder shape and no existing BackDownClearance.R key')
if not keys.animation_data or not any(c.data_path.endswith('key_blocks["ShoulderClearance.R"].value') for c in keys.animation_data.drivers):
    raise ValueError('Expected the original driven shoulder corrective')
if keys.animation_data.nla_tracks:
    raise ValueError('Shape-key NLA tracks are not supported; bake or review them in a copy first')
new_path='key_blocks["BackDownClearance.R"].value'
if any(c.data_path==new_path for c in keys.animation_data.drivers):
    raise ValueError('Existing driver for the new key path is not supported')
action=keys.animation_data.action
if action and any(c.data_path==new_path for c in action.fcurves):
    raise ValueError('Existing action curve for the new key path is not supported')
for name in ('Skirt','Cloak'):
    obj=bpy.data.objects[name];cloths=[m for m in obj.modifiers if m.type=='CLOTH']
    if len(cloths)!=1:raise ValueError(f'{name} requires one cloth modifier')
    cloth=cloths[0];cache=cloth.point_cache
    if not cache.is_baked or not cache.use_disk_cache or cache.use_external or cache.frame_start>start or cache.frame_end<end:
        raise ValueError(f'{name} requires an adjacent, non-external baked disk cache covering the requested interval')
    if cache.name:
        raise ValueError(f'{name} uses a named cache; only default adjacent caches are supported')
    prefix=name.encode('utf-8').hex().upper()
    missing=[f for f in range(start,end+1) if not (cache_dir/f'{prefix}_{f:06d}_00.bphys').is_file()]
    if missing:raise ValueError(f'{name} cache is missing frame files, starting at {missing[0]}')
    colliders=cloth.collision_settings.collection
    if colliders is None or hair.name in colliders.all_objects:
        raise ValueError(f'{name} collision collection must be explicit and must not contain Hair')
# This check rejects the obvious feedback case. Custom drivers/dependencies can
# still create feedback; use this only on a reviewed scene and validate output.
scene.frame_set(start);bpy.context.view_layer.update()
extra=hair.shape_key_add(name='BackDownClearance.R',from_mix=False);extra.relative_key=basis
# Experimental displacement in the input scene world coordinates at start.
# The tapered mask targets the back/right shoulder region, without changing
# the source shape or its original pose driver.
clamp=lambda x:max(0.,min(1.,x))
world=hair.matrix_world.copy();inverse=world.inverted()
for point,base in zip(extra.data,basis.data):
    pos=world@base.co
    x,y,z=pos
    mask=clamp((x+.15)/.2)*clamp((y+.2)/.2)*clamp((z-.75)/.3)*clamp((1.65-z)/.20)
    point.co=inverse@(pos+Vector((0.,.08,-.08))*mask)
levels=[i*.1 for i in range(11)];fine_levels=[i*.05 for i in range(21)]
checks=('Cloak','Head','Jacket Hands','Arms','Jacket','Skirt','Neck','self')
def collider_trees():
    dg=bpy.context.evaluated_depsgraph_get();trees={}
    for name in checks[:-1]:
        obj=bpy.data.objects[name].evaluated_get(dg);mesh=obj.to_mesh()
        vertices=[obj.matrix_world@v.co for v in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons]
        trees[name]=BVHTree.FromPolygons(vertices,faces);obj.to_mesh_clear()
    return trees

def hair_sample(value,trees,baseline_surface=None):
    extra.value=value;keys.update_tag();hair.update_tag();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    obj=hair.evaluated_get(dg);mesh=obj.to_mesh();vertices=[obj.matrix_world@v.co for v in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons]
    if not all(math.isfinite(c) and abs(c)<100 for v in vertices for c in v):raise ValueError('Invalid evaluated hair coordinates')
    surface=[(p.area,p.normal.copy()) for p in mesh.polygons]
    safe=True
    if baseline_surface is not None:
        if len(surface)!=len(baseline_surface):raise ValueError('Hair topology changed during scan')
        safe=all(a0<=1e-10 or (a1>=a0*.25 and n0.dot(n1)>=0) for (a0,n0),(a1,n1) in zip(baseline_surface,surface))
    tree=BVHTree.FromPolygons(vertices,faces);counts={n:len(tree.overlap(t)) for n,t in trees.items()}
    counts['self']=sum(1 for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j]))
    counts['_surface_safe']=safe
    obj.to_mesh_clear();return counts,surface

rows=[];times=[];steps=(end-start)*8
for index in range(steps+1):
    frame=start+index//8;sub=(index%8)/8;time=frame+sub
    scene.frame_set(frame,subframe=sub);bpy.context.view_layer.update();trees=collider_trees();scored=[]
    baseline,surface=hair_sample(0.,trees);scored.append(baseline)
    for value in fine_levels[1:]:
        counts,_=hair_sample(value,trees,surface);scored.append(counts)
    rows.append(scored);times.append(time)
    if index%24==0:print('HAIR_CONTACT_SCAN',index,steps+1,flush=True)
# Choose quarter-frame keys, evaluating their linear midpoints at eighth
# frames too. Every checked pair must be no worse than baseline at both times.
# The zero path is always available. This is still only discrete sampling.
inf=float('inf');cost=[inf]*len(levels);cost[0]=rows[0][0]['Cloak']*100;backs=[]
key_count=(end-start)*4+1
for t in range(1,key_count):
    key_row=rows[2*t];mid_row=rows[2*t-1]
    key_base=key_row[0];mid_base=mid_row[0];new=[inf]*len(levels);previous=[None]*len(levels)
    for j,value in enumerate(levels):
        counts=key_row[2*j]
        if not counts['_surface_safe'] or any(counts[n]>key_base[n] for n in checks) or (t==key_count-1 and j):continue
        for i,prior in enumerate(levels):
            if abs(value-prior)>.100001 or not math.isfinite(cost[i]):continue
            midpoint=mid_row[i+j]
            if not midpoint['_surface_safe'] or any(midpoint[n]>mid_base[n] for n in checks):continue
            score=cost[i]+(counts['Cloak']+midpoint['Cloak'])*100+value*value*.1+(value-prior)**2*10
            if score<new[j]:new[j]=score;previous[j]=i
    cost=new;backs.append(previous)
if not math.isfinite(cost[0]):raise RuntimeError('No safe sampled path; output not saved')
indices=[0]
for back in reversed(backs):indices.append(back[indices[-1]])
indices.reverse();values=[levels[i] for i in indices]
# Independently check the linearly interpolated path at sixteenth frames.
# If it worsens any checked pair or hair surface against baseline, zero the
# adjacent key interval, limit neighboring slopes, and retry. A zero path is
# the final safe fallback. This remains a sampled, not continuous, guarantee.
def validate_interpolated(path_values,subdivisions):
    if subdivisions%4:raise ValueError('Subdivisions must be divisible by four')
    per_key=subdivisions//4
    failures=[];checked=0
    for index in range((end-start)*subdivisions+1):
        q=index//per_key;frac=(index%per_key)/per_key
        value=path_values[q] if not frac else path_values[q]*(1-frac)+path_values[q+1]*frac
        if value<1e-12:continue # Identical to baseline at zero.
        frame=start+index//subdivisions;sub=(index%subdivisions)/subdivisions
        scene.frame_set(frame,subframe=sub);bpy.context.view_layer.update();trees=collider_trees()
        base,surface=hair_sample(0.,trees);candidate,_=hair_sample(value,trees,surface);checked+=1
        worsened=[n for n in checks if candidate[n]>base[n]]
        if worsened or not candidate['_surface_safe']:
            failures.append({'time':frame+sub,'worsened_pairs':worsened,'surface_safe':candidate['_surface_safe']})
    return failures,checked
refinement=[];fallback=False
for attempt in range(6):
    print('HAIR_CONTACT_VALIDATE_SIXTEENTHS',attempt,flush=True)
    failures,checked=validate_interpolated(values,16)
    print('HAIR_CONTACT_VALIDATION_RESULT',attempt,'active_samples',checked,'failures',len(failures),flush=True)
    refinement.append({'attempt':attempt,'active_samples_checked':checked,'failures':failures})
    if not failures:break
    if attempt==5:
        values=[0.]*len(values);fallback=True
        break
    for failure in failures:
        q=int(math.floor((failure['time']-start)*4+1e-8))
        values[q]=0.
        if q+1<len(values):values[q+1]=0.
    for i in range(1,len(values)):values[i]=min(values[i],values[i-1]+.1)
    for i in range(len(values)-2,-1,-1):values[i]=min(values[i],values[i+1]+.1)
else:raise RuntimeError('Refinement did not terminate')
# Check still finer 1/32-frame samples. Local backoff can change neighboring
# intervals, so revalidate the whole active path each time. Zero correction is
# a conservative final fallback, not evidence that baseline is collision-free.
fine_refinement=[]
for attempt in range(6):
    print('HAIR_CONTACT_VALIDATE_THIRTYSECONDS',attempt,flush=True)
    failures,checked=validate_interpolated(values,32)
    print('HAIR_CONTACT_FINE_RESULT',attempt,'active_samples',checked,'failures',len(failures),flush=True)
    fine_refinement.append({'attempt':attempt,'active_samples_checked':checked,'failures':failures})
    if not failures:break
    if attempt==5:
        values=[0.]*len(values);fallback=True
        break
    for failure in failures:
        q=int(math.floor((failure['time']-start)*4+1e-8))
        values[q]=0.
        if q+1<len(values):values[q+1]=0.
    for i in range(1,len(values)):values[i]=min(values[i],values[i-1]+.1)
    for i in range(len(values)-2,-1,-1):values[i]=min(values[i],values[i+1]+.1)
else:raise RuntimeError('Fine refinement did not terminate')
indices=[int(round(v/.1)) for v in values]
assert all(abs(levels[i]-v)<1e-7 for i,v in zip(indices,values))
key_times=[start+i/4 for i in range(key_count)]
for time,value in zip(key_times,values):
    extra.value=value;extra.keyframe_insert(data_path='value',frame=time,group='Back/down clearance (sampled)')
act=keys.animation_data.action if keys.animation_data else None
if act:
    for curve in act.fcurves:
        if curve.data_path=='key_blocks["BackDownClearance.R"].value':
            for k in curve.keyframe_points:k.interpolation='LINEAR'
# Record the actually interpolated candidate at each eighth-frame sample.
sample_indices=[]
for t in range(len(times)):
    q=t//2
    sample_indices.append(2*indices[q] if t%2==0 else indices[q]+indices[q+1])
sample_values=[fine_levels[i] for i in sample_indices]
scene.frame_set(start);bpy.context.view_layer.update()
# Copy cache before saving under the same basename. Never mutate the input.
destination.mkdir(parents=True,exist_ok=False);shutil.copytree(cache_dir,destination/cache_dir.name)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all();output=destination/source.name;bpy.ops.wm.save_as_mainfile(filepath=str(output))
if hashlib.sha256(source.read_bytes()).hexdigest()!=source_hash:raise RuntimeError('Input blend changed during bake')
report={'source_blend_name':source.name,'source_sha256':source_hash,'output_blend_name':output.name,'cache_directory':cache_dir.name,
        'start':start,'end':end,'key_subdivisions':4,'validation_subdivisions':32,'levels':levels,
        'actuator':'Experimental tapered start-pose world back/down displacement, up to (0, 0.08, -0.08)',
        'surface_guard':'No tested normal reversal or face area below 25% of same-pose baseline',
        'refinement':refinement,'fine_refinement':fine_refinement,'fallback_to_zero':fallback,
        'max_key_step_per_quarter_frame':.1,'checked_pairs':checks,
        'baseline_max_hair_cloak_pairs':max(r[0]['Cloak'] for r in rows),
        'after_max_hair_cloak_pairs':max(r[i]['Cloak'] for r,i in zip(rows,sample_indices)),
        'samples_improved':sum(r[i]['Cloak']<r[0]['Cloak'] for r,i in zip(rows,sample_indices)),
        'samples_equal':sum(r[i]['Cloak']==r[0]['Cloak'] for r,i in zip(rows,sample_indices)),
        'max_correction_value':max(values),'max_adjacent_key_change':max(abs(x-y) for x,y in zip(values,values[1:])),
        'keyframes':[{'time':time,'value':value} for time,value in zip(key_times,values)],
        'samples':[{'time':time,'value':value,'before':r[0],'after':r[i]} for time,value,r,i in zip(times,sample_values,rows,sample_indices)],
        'limitations':'Discrete BVH face pairs; no penetration depth, continuous collision guarantee, general physics or unseen-object validation.'}
(destination/'backdown_bake_report.json').write_text(json.dumps(report,indent=2)+'\n')
print('HAIR_CONTACT_BAKE',json.dumps({k:v for k,v in report.items() if k not in ('samples','keyframes','refinement','fine_refinement')}),flush=True)
