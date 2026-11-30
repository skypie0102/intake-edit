"""Independently compare baked hair/body contacts at fractional frames.

Usage after --: BEFORE.blend AFTER.blend REPORT.json START END SUBDIVISIONS
Both inputs must be evaluated with their external garment caches available.
Counts are BVH polygon pairs, not penetration depth or continuous clearance.
"""
import bpy,json,math,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=6:raise ValueError('Pass before, after, report, start, end, subdivisions')
before,after,out=map(lambda p:Path(p).resolve(),args[:3]);start,end,subdiv=map(int,args[3:])
if start>=end or subdiv<1 or subdiv>32:raise ValueError('Invalid range or subdivisions')
names=('Cloak','Head','Jacket Hands','Arms','Jacket','Skirt','Neck')
bones=('Head','Torso','UpperArm.R','UpperArm.L','Forearm.R','Forearm.L','Thigh.L','HairTip.R','HairTip.C','HairTip.L')
def collect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental'];rows=[]
    for name in ('Skirt','Cloak'):
        cloth=next(m for m in bpy.data.objects[name].modifiers if m.type=='CLOTH');cache=cloth.point_cache
        if not cache.is_baked or not cache.use_disk_cache or cache.frame_start>start or cache.frame_end<end:
            raise ValueError(f'{path}: {name} cache not baked for range')
    for i in range((end-start)*subdiv+1):
        frame=start+i//subdiv;sub=(i%subdiv)/subdiv;s.frame_set(frame,subframe=sub);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        trees={};faces={};coords={};hair_surface=None
        for name in ('Hair',)+names:
            obj=bpy.data.objects[name].evaluated_get(dg);mesh=obj.to_mesh()
            vertices=[tuple(obj.matrix_world@v.co) for v in mesh.vertices];p=[tuple(f.vertices) for f in mesh.polygons]
            if not all(math.isfinite(c) and abs(c)<100 for v in vertices for c in v):raise ValueError((name,frame,sub))
            trees[name]=BVHTree.FromPolygons(vertices,p);faces[name]=p;coords[name]=vertices
            if name=='Hair':hair_surface=[(poly.area,tuple(poly.normal)) for poly in mesh.polygons]
            obj.to_mesh_clear()
        hair=trees['Hair'];hits={n:len(hair.overlap(trees[n])) for n in names}
        hits['self']=sum(1 for a,b in hair.overlap(hair) if a<b and not set(faces['Hair'][a]).intersection(faces['Hair'][b]))
        evalrig=rig.evaluated_get(dg);matrices={n:[list(row) for row in evalrig.pose.bones[n].matrix] for n in bones}
        shape=bpy.data.objects['Hair'].data.shape_keys.key_blocks['ShoulderClearance.R'].value
        rows.append({'time':frame+sub,'hits':hits,'_matrices':matrices,'_hair':coords['Hair'],'_faces':faces['Hair'],'_surface':hair_surface,'_driver':shape})
    return rows
old,new=collect(before),collect(after);max_bone=0.;max_hair=0.;max_driver=0.;min_area_ratio=float('inf');reversed_samples=0;small_samples=0
for x,y in zip(old,new):
    assert x['time']==y['time'] and len(x['_hair'])==len(y['_hair'])
    for n in bones:
        max_bone=max(max_bone,max(abs(a-b) for rowa,rowb in zip(x['_matrices'][n],y['_matrices'][n]) for a,b in zip(rowa,rowb)))
    max_hair=max(max_hair,max(math.dist(a,b) for a,b in zip(x['_hair'],y['_hair'])))
    max_driver=max(max_driver,abs(x['_driver']-y['_driver']))
    assert x['_faces']==y['_faces'] and len(x['_surface'])==len(y['_surface'])
    small=False;reversed_face=False
    for (a0,n0),(a1,n1) in zip(x['_surface'],y['_surface']):
        if a0<=1e-10:continue
        ratio=a1/a0;min_area_ratio=min(min_area_ratio,ratio)
        small |= ratio<.25;reversed_face |= sum(a*b for a,b in zip(n0,n1))<0
    small_samples+=small;reversed_samples+=reversed_face
    for r in (x,y):
        for k in ('_matrices','_hair','_faces','_surface','_driver'):del r[k]
assert max_bone<1e-5 and max_driver<1e-5,('Original rig or driver changed',max_bone,max_driver)
summary={n:{'before_max':max(x['hits'][n] for x in old),'after_max':max(x['hits'][n] for x in new),
            'improved':sum(y['hits'][n]<x['hits'][n] for x,y in zip(old,new)),
            'equal':sum(y['hits'][n]==x['hits'][n] for x,y in zip(old,new)),
            'worse':sum(y['hits'][n]>x['hits'][n] for x,y in zip(old,new))} for n in names+('self',)}
report={'start':start,'end':end,'subdivisions':subdiv,'samples':len(old),'max_bone_matrix_difference':max_bone,
        'max_original_driver_difference':max_driver,'max_hair_vertex_displacement':max_hair,
        'min_same_pose_face_area_ratio':min_area_ratio,'samples_with_face_reversal':reversed_samples,
        'samples_with_face_below_quarter_area':small_samples,'summary':summary,'before':old,'after':new}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n');print('HAIR_CONTACT_COMPARISON',json.dumps({k:v for k,v in report.items() if k not in ('before','after')}),flush=True)
