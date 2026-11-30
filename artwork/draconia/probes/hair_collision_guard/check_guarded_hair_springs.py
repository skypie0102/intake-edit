"""Independently verify a guarded bake at every integer frame.

After -- pass SOURCE.blend GUARDED.blend OUTPUT.json START END. The test checks
that non-hair pose bones match the source and that the guard neither increases
sampled pair counts nor adds pairs outside the rigid/unguarded union. Source
must already contain the unrestricted spring bake. Existing intersections,
subframes, penetration depth and visual quality are not tested.
"""
from pathlib import Path
import bpy, importlib.util, json, sys
from mathutils import Quaternion
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=5:raise ValueError('Pass source, guarded, report, start and end')
source,guarded,output=map(lambda p:Path(p).resolve(),args[:3]);start,end=map(int,args[3:])
if output in (source,guarded):raise ValueError('Report must differ from both scenes')
spec=importlib.util.spec_from_file_location('guarded_hair',Path(__file__).resolve().parent/'bake_guarded_hair_springs.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def pose_matrices(rig):
    ev=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return {p.name:tuple(p.matrix[i][j] for i in range(4) for j in range(4)) for p in ev.pose.bones if p.name not in m.NAMES}

bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental'];original={}
for frame in range(start,end+1):
    s.frame_set(frame);bpy.context.view_layer.update();original[frame]={'pose':pose_matrices(rig),'contacts':m.contacts(bpy.data.objects['Hair'],m.collider_trees())}
bpy.ops.wm.open_mainfile(filepath=str(guarded),load_ui=False)
s=bpy.context.scene;rig=bpy.data.objects['Draconia Body Rig - experimental'];hair=bpy.data.objects['Hair'];rows=[]
for frame in range(start,end+1):
    s.frame_set(frame);bpy.context.view_layer.update();current=pose_matrices(rig)
    assert current.keys()==original[frame]['pose'].keys(), 'Non-hair rig topology changed'
    pose_error=max((abs(a-b) for name in current for a,b in zip(current[name],original[frame]['pose'][name])),default=0.)
    if pose_error>1e-5:raise AssertionError(('body animation changed',frame,pose_error))
    trees=m.collider_trees();actual=m.contacts(hair,trees);actual_vertices,_=m.meshdata(hair)
    m.apply(rig,{name:Quaternion() for name in m.NAMES},(0,0,0));reference=m.contacts(hair,trees);reference_vertices,_=m.meshdata(hair)
    full=original[frame]['contacts']
    outside={name:len(actual[name]-(reference[name]|full[name])) for name in actual}
    excess={name:max(0,len(actual[name])-len(full[name])) for name in actual}
    if any(outside.values()) or any(excess.values()):raise AssertionError(('guard policy failed',frame,outside,excess))
    rows.append({'frame':frame,'non_hair_pose_max_error':pose_error,'outside_union':outside,'excess_pair_count':excess,
                 'hair_cloak_pairs':len(actual['Cloak']),'unguarded_cloak_pairs':len(full['Cloak']),'rigid_reference_cloak_pairs':len(reference['Cloak']),
                 'hair_head_pairs':len(actual['Head']),'hair_self_pairs':len(actual['self']),
                 'max_spring_displacement':max((a-b).length for a,b in zip(actual_vertices,reference_vertices))})
report={'frames':len(rows),'all_integer_frames_passed':True,
        'max_hair_cloak_pairs':max(row['hair_cloak_pairs'] for row in rows),
        'max_hair_head_pairs':max(row['hair_head_pairs'] for row in rows),
        'max_hair_self_pairs':max(row['hair_self_pairs'] for row in rows),
        'max_spring_displacement':max(row['max_spring_displacement'] for row in rows),'samples':rows}
output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n')
print('GUARDED_HAIR_INDEPENDENT_CHECK_OK',json.dumps({k:v for k,v in report.items() if k!='samples'}),flush=True)
