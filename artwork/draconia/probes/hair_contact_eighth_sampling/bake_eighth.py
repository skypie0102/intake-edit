"""Bake a sampled, collision-checked shoulder-hair correction into a copy.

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
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=4:raise ValueError('Pass baked input blend, new output directory, start, end')
source=Path(args[0]).resolve();destination=Path(args[1]).resolve();start,end=map(int,args[2:])
cache_dir=source.parent/('blendcache_'+source.stem)
if not source.is_file() or not cache_dir.is_dir():raise ValueError('Input blend and adjacent disk cache directory must exist')
if destination.exists() or start>=end:raise ValueError('Output directory must be new; end must follow start')
if destination==source.parent or destination in source.parents:raise ValueError('Output directory must differ from the input folder')
source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False);scene=bpy.context.scene
hair=bpy.data.objects['Hair'];keys=hair.data.shape_keys
if not keys or not keys.use_relative:raise ValueError('Expected relative hair shape keys')
basis=keys.key_blocks['Basis'];reference=keys.key_blocks['ShoulderClearance.R']
if reference.relative_key!=basis or 'CollisionClearance.R' in keys.key_blocks:
    raise ValueError('Expected the original shoulder shape and no existing CollisionClearance.R key')
if not keys.animation_data or not any(c.data_path.endswith('key_blocks["ShoulderClearance.R"].value') for c in keys.animation_data.drivers):
    raise ValueError('Expected the original driven shoulder corrective')
for name in ('Skirt','Cloak'):
    obj=bpy.data.objects[name];cloths=[m for m in obj.modifiers if m.type=='CLOTH']
    if len(cloths)!=1:raise ValueError(f'{name} requires one cloth modifier')
    cloth=cloths[0];cache=cloth.point_cache
    if not cache.is_baked or not cache.use_disk_cache or cache.use_external or cache.frame_start>start or cache.frame_end<end:
        raise ValueError(f'{name} requires an adjacent, non-external baked disk cache covering the requested interval')
    colliders=cloth.collision_settings.collection
    if colliders is None or hair.name in colliders.all_objects:
        raise ValueError(f'{name} collision collection must be explicit and must not contain Hair')
# This check rejects the obvious feedback case. Custom drivers/dependencies can
# still create feedback; use this only on a reviewed scene and validate output.
scene.frame_set(start);bpy.context.view_layer.update()
extra=hair.shape_key_add(name='CollisionClearance.R',from_mix=False);extra.relative_key=basis
for point,source_point in zip(extra.data,reference.data):point.co=source_point.co
levels=[i*.02 for i in range(11)];fine_levels=[i*.01 for i in range(21)]
checks=('Cloak','Head','Jacket Hands','Arms','Jacket','Skirt','Neck','self')
rows=[];times=[];steps=(end-start)*8
for index in range(steps+1):
    frame=start+index//8;sub=(index%8)/8;time=frame+sub
    scene.frame_set(frame,subframe=sub);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();trees={}
    for name in checks[:-1]:
        obj=bpy.data.objects[name].evaluated_get(dg);mesh=obj.to_mesh()
        vertices=[obj.matrix_world@v.co for v in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons]
        trees[name]=BVHTree.FromPolygons(vertices,faces);obj.to_mesh_clear()
    scored=[]
    for value in fine_levels:
        extra.value=value;keys.update_tag();hair.update_tag();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        obj=hair.evaluated_get(dg);mesh=obj.to_mesh();vertices=[obj.matrix_world@v.co for v in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons]
        if not all(math.isfinite(c) and abs(c)<100 for v in vertices for c in v):raise ValueError(f'Invalid hair coordinates at {time}')
        tree=BVHTree.FromPolygons(vertices,faces);counts={n:len(tree.overlap(t)) for n,t in trees.items()}
        counts['self']=sum(1 for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j]))
        obj.to_mesh_clear();scored.append(counts)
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
        if any(counts[n]>key_base[n] for n in checks) or (t==key_count-1 and j):continue
        for i,prior in enumerate(levels):
            if abs(value-prior)>.020001 or not math.isfinite(cost[i]):continue
            midpoint=mid_row[i+j]
            if any(midpoint[n]>mid_base[n] for n in checks):continue
            score=cost[i]+(counts['Cloak']+midpoint['Cloak'])*100+value*value*.1+(value-prior)**2*10
            if score<new[j]:new[j]=score;previous[j]=i
    cost=new;backs.append(previous)
if not math.isfinite(cost[0]):raise RuntimeError('No safe sampled path; output not saved')
indices=[0]
for back in reversed(backs):indices.append(back[indices[-1]])
indices.reverse();values=[levels[i] for i in indices]
key_times=[start+i/4 for i in range(key_count)]
for time,value in zip(key_times,values):
    extra.value=value;extra.keyframe_insert(data_path='value',frame=time,group='Collision clearance (sampled)')
act=keys.animation_data.action if keys.animation_data else None
if act:
    for curve in act.fcurves:
        if curve.data_path=='key_blocks["CollisionClearance.R"].value':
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
        'start':start,'end':end,'key_subdivisions':4,'validation_subdivisions':8,'levels':levels,
        'max_key_step_per_quarter_frame':.02,'checked_pairs':checks,
        'baseline_max_hair_cloak_pairs':max(r[0]['Cloak'] for r in rows),
        'after_max_hair_cloak_pairs':max(r[i]['Cloak'] for r,i in zip(rows,sample_indices)),
        'samples_improved':sum(r[i]['Cloak']<r[0]['Cloak'] for r,i in zip(rows,sample_indices)),
        'samples_equal':sum(r[i]['Cloak']==r[0]['Cloak'] for r,i in zip(rows,sample_indices)),
        'max_correction_value':max(values),'max_adjacent_key_change':max(abs(x-y) for x,y in zip(values,values[1:])),
        'keyframes':[{'time':time,'value':value} for time,value in zip(key_times,values)],
        'samples':[{'time':time,'value':value,'before':r[0],'after':r[i]} for time,value,r,i in zip(times,sample_values,rows,sample_indices)],
        'limitations':'Discrete BVH face pairs; no penetration depth, continuous collision guarantee, general physics or unseen-object validation.'}
(destination/'contact_bake_report.json').write_text(json.dumps(report,indent=2)+'\n')
print('HAIR_CONTACT_BAKE',json.dumps({k:v for k,v in report.items() if k not in ('samples','keyframes')}),flush=True)
