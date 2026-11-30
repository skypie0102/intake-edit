"""Experimental collision-guarded hair spring bake (Blender 4.3.2).

Usage after --: INPUT.blend OUTPUT.blend REPORT.json START END
The input must have the three spring hair bones and head animation. The output
must be a separate file. This runs the angular spring bake, checks candidates at
integer frames, chooses a smooth path, independently rechecks it, then saves.
The selection cannot increase sampled pair counts relative to the unguarded
spring and cannot add pairs outside the rigid/unguarded union. Existing pairs
are allowed. This is NOT a continuous collision solver or a guarantee.
"""
from pathlib import Path
from itertools import product
import bpy, importlib.util, json, math, sys
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree

NAMES=('HairTip.L','HairTip.C','HairTip.R')
COLLIDERS=('Cloak','Head','Neck','Jacket','Jacket Hands','Arms','Legs','Skirt')
COMBINATIONS=tuple(product((0.,.5,1.),repeat=3))

def meshdata(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
    vertices=[ev.matrix_world@v.co for v in mesh.vertices]
    faces=[tuple(p.vertices) for p in mesh.polygons]
    ev.to_mesh_clear()
    return vertices,faces

def collider_trees():
    result={}
    for name in COLLIDERS:
        v,p=meshdata(bpy.data.objects[name]);result[name]=BVHTree.FromPolygons(v,p)
    return result

def contacts(hair,trees):
    v,p=meshdata(hair);tree=BVHTree.FromPolygons(v,p)
    result={name:set(tree.overlap(other)) for name,other in trees.items()}
    result['self']={(i,j) for i,j in tree.overlap(tree) if i<j and not set(p[i]).intersection(p[j])}
    return result

def apply(rig,desired,scales):
    for name,scale in zip(NAMES,scales):
        rig.pose.bones[name].rotation_quaternion=Quaternion().slerp(desired[name],scale)
    rig.update_tag();bpy.context.view_layer.update()

def rotation_vector(q):
    w,x,y,z=q
    if w<0:w,x,y,z=-w,-x,-y,-z
    length=math.sqrt(x*x+y*y+z*z)
    if length<1e-12:return (0.,0.,0.)
    a=2*math.atan2(length,w)/length
    return (x*a,y*a,z*a)

def diff(a,b):return sum((x-y)**2 for x,y in zip(a,b))/3
def acceleration(a,b,c):return sum((x-2*y+z)**2 for x,y,z in zip(a,b,c))/3

def select_smooth(rows):
    # A global discrete search avoids choosing each frame in isolation. Costs
    # favor original motion while penalizing velocity and acceleration changes.
    frames=[]
    for row in rows:
        vectors=[rotation_vector(row['desired'][n]) for n in NAMES];options={}
        for combo in row['allowed']:
            pose=tuple(x*scale for vec,scale in zip(vectors,combo) for x in vec)
            loss=sum((1-scale)**2*min(math.sqrt(sum(x*x for x in vec))/.15,1)**2 for vec,scale in zip(vectors,combo))/3
            # Contact count is only a heuristic; smoothness and motion retention
            # remain part of the objective, and existing contacts are not fixed.
            loss += .25 * sum(row['candidate_counts'][combo].values())
            options[combo]=(pose,loss)
        frames.append(options)
    states={(None,cur):(v[1],None) for cur,v in frames[0].items()};history=[states]
    for i in range(1,len(rows)):
        new={}
        for (pp,p),(cost,_) in states.items():
            prev=frames[i-1][p][0];prevprev=frames[i-2][pp][0] if i>1 else None
            for cur,(pose,loss) in frames[i].items():
                score=cost+loss+80*diff(pose,prev)+(500*acceleration(pose,prev,prevprev) if i>1 else 0)
                key=(p,cur)
                if key not in new or score<new[key][0]:new[key]=(score,(pp,p))
        assert new,'No collision-guard path found'
        states=new;history.append(states)
    state=min(states,key=lambda x:states[x][0]);path=[None]*len(rows)
    for i in range(len(rows)-1,-1,-1):path[i]=state[1];state=history[i][state][1]
    return path

def bake_guarded(rig,scene,start,end):
    if start>end:raise ValueError('Start must not exceed end')
    hair=bpy.data.objects['Hair']
    # This particular dependency order assumes moving hair cannot alter any
    # garment collider's simulation. Refuse to proceed if hair is a collider.
    for name in ('Cloak','Skirt'):
        obj=bpy.data.objects[name]
        for mod in obj.modifiers:
            if mod.type=='CLOTH':
                coll=mod.collision_settings.collection
                if coll is None or hair.name in coll.all_objects:
                    raise ValueError(name+' collision collection may depend on hair; use a separate setup')
    for name in COLLIDERS:
        obj=bpy.data.objects[name]
        if obj.parent==rig and obj.parent_type=='BONE' and obj.parent_bone in NAMES:
            raise ValueError(name+' is parented to a hair tip; unsupported dependency')
        for constraint in obj.constraints:
            if getattr(constraint,'target',None)==rig and getattr(constraint,'subtarget','') in NAMES:
                raise ValueError(name+' is constrained to a hair tip; unsupported dependency')
        if obj.type=='MESH':
            indices={group.index for group in obj.vertex_groups if group.name in NAMES}
            if any(group.group in indices and group.weight>0 for vertex in obj.data.vertices for group in vertex.groups):
                raise ValueError(name+' is weighted to a hair tip; unsupported dependency')
    spec=importlib.util.spec_from_file_location('draconia_hair_springs',Path(__file__).resolve().parents[2]/'scripts'/'bake_hair_springs.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    max_lag=module.bake(rig,scene,start,end)
    rows=[]
    for frame in range(start,end+1):
        scene.frame_set(frame);bpy.context.view_layer.update()
        desired={n:rig.pose.bones[n].rotation_quaternion.copy() for n in NAMES}
        trees=collider_trees();apply(rig,desired,(0,0,0));baseline=contacts(hair,trees)
        candidates={}
        for combo in COMBINATIONS:
            apply(rig,desired,combo);candidates[combo]=contacts(hair,trees)
        full=candidates[(1.,1.,1.)]
        # Compare to both rigid hair and the unrestricted spring. Never add a
        # contact outside their union or increase a tested object's pair count.
        allowed=[combo for combo,candidate in candidates.items()
                 if all(candidate[k].issubset(baseline[k]|full[k]) and len(candidate[k])<=len(full[k]) for k in candidate)]
        if (1.,1.,1.) not in allowed:raise RuntimeError(f'Unguarded reference changed at frame {frame}')
        rows.append({'frame':frame,'desired':desired,'allowed':allowed,
                     'base_counts':{k:len(v) for k,v in baseline.items()},
                     'unrestricted_counts':{k:len(v) for k,v in full.items()},
                     'candidate_counts':{combo:{k:len(v) for k,v in candidates[combo].items()} for combo in allowed},
                     'best_possible_reduction':sum(len(v) for v in full.values())-min(sum(len(v) for v in candidates[combo].values()) for combo in allowed),
                     'full_extra':{k:len(full[k]-baseline[k]) for k in full}})
        print('GUARD_SCAN',frame,'allowed',len(allowed),flush=True)
    selected=select_smooth(rows)
    for row,combo in zip(rows,selected):
        scene.frame_set(row['frame']);apply(rig,row['desired'],combo)
        for name in NAMES:rig.pose.bones[name].keyframe_insert(data_path='rotation_quaternion',frame=row['frame'],group=name)
    paths={f'pose.bones["{name}"].rotation_quaternion' for name in NAMES}
    for curve in rig.animation_data.action.fcurves:
        if curve.data_path in paths:
            for key in curve.keyframe_points:
                if start<=key.co.x<=end:key.interpolation='LINEAR'
    # Independently evaluate the selected keyed action against its rigid
    # reference. Do not write the output if the saved key values fail.
    for row,combo in zip(rows,selected):
        scene.frame_set(row['frame']);bpy.context.view_layer.update();trees=collider_trees()
        actual=contacts(hair,trees)
        apply(rig,row['desired'],(1,1,1));full=contacts(hair,trees)
        zero={n:Quaternion() for n in NAMES};apply(rig,zero,(0,0,0));baseline=contacts(hair,trees)
        outside={k:len(actual[k]-(baseline[k]|full[k])) for k in actual}
        excess={k:max(0,len(actual[k])-len(full[k])) for k in actual}
        if any(outside.values()) or any(excess.values()):
            raise RuntimeError(f'Guard verification failed at frame {row["frame"]}: {outside} {excess}')
        row['options']=[{'scales':list(c),'counts':counts} for c,counts in row['candidate_counts'].items()]
        del row['candidate_counts']
        row['selected']=list(combo);row['verified_outside_union']=outside;row['verified_excess_pairs']=excess
        row['selected_counts']={k:len(v) for k,v in actual.items()}
        row['desired']={n:list(q) for n,q in row['desired'].items()}
        row['allowed']=[list(c) for c in row['allowed']]
    scene.frame_set(start)
    report={'start':start,'end':end,'colliders':list(COLLIDERS),'max_unrestricted_lag_radians':max_lag,
            'mean_selected_scale':sum(sum(v) for v in selected)/(3*len(selected)),
            'fully_suppressed_bone_frames':sum(x==0 for v in selected for x in v),
            'frames_with_preexisting_reference_contacts':sum(any(row['base_counts'].values()) for row in rows),
            'frames_with_reduced_contacts':sum(sum(row['selected_counts'].values())<sum(row['unrestricted_counts'].values()) for row in rows),
            'frames_with_possible_reduction':sum(row['best_possible_reduction']>0 for row in rows),
            'frames':rows}
    print('GUARDED_HAIR_BAKE_OK','mean_scale',report['mean_selected_scale'],flush=True)
    return report

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args)!=5:raise ValueError('Pass input, output, report, start and end after --')
    source,output,report_path=map(lambda p:Path(p).resolve(),args[:3]);start,end=map(int,args[3:])
    if source in (output,report_path) or output==report_path:raise ValueError('Input, output and report paths must differ')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    report=bake_guarded(bpy.data.objects['Draconia Body Rig - experimental'],bpy.context.scene,start,end)
    output.parent.mkdir(parents=True,exist_ok=True);report_path.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    report_path.write_text(json.dumps(report,indent=2)+'\n')
