"""Validate face/UV/skin preservation and measure a split seam in motion.

Usage after --: ORIGINAL.blend SPLIT.blend REPORT.json [DEMO.blend]
The demo must use split topology directly (no post-cloth Weld modifiers).
Distances are in scene units, and a small sampled gap is not general proof.
"""
import bpy, math, json, sys, collections
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args) not in (3,4):raise ValueError('Pass original split report and optional un-welded demo')
base,split,out=map(lambda x:Path(x).resolve(),args[:3])
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);o=bpy.data.objects['Cloak'];m=o.data
    incidence=collections.Counter()
    for p in m.polygons:
        for i in range(len(p.vertices)):
            incidence[tuple(sorted((p.vertices[i],p.vertices[(i+1)%len(p.vertices)])))]+=1
    used_edges={tuple(sorted(e.vertices)) for e in m.edges}
    return {'verts':[v.co.copy() for v in m.vertices],
      'weights':[{o.vertex_groups[g.group].name:g.weight for g in v.groups} for v in m.vertices],
      'polys':[(tuple(p.vertices),p.material_index,p.use_smooth) for p in m.polygons],
      'uv':[tuple(uv.uv) for uv in m.uv_layers.active.data],
      'incidence':dict(collections.Counter(incidence.values())),
      'loose_edges':len(used_edges-set(incidence))}
a,b=read(base),read(split)
assert len(a['polys'])==len(b['polys']) and len(a['uv'])==len(b['uv'])
lookup=collections.defaultdict(set);maxerr=max_skin_error=max_pin_error=0
for (v0,mat0,s0),(v1,mat1,s1) in zip(a['polys'],b['polys']):
    assert len(v0)==len(v1) and mat0==mat1 and s0==s1
    for i,j in zip(v0,v1):
        lookup[i].add(j);maxerr=max(maxerr,(a['verts'][i]-b['verts'][j]).length)
        w1,w2=a['weights'][i],b['weights'][j]
        for k in w1.keys()|w2.keys():
            if k.startswith('Seam weld '):continue
            delta=abs(w1.get(k,0)-w2.get(k,0))
            if k=='Physics pin':max_pin_error=max(max_pin_error,delta)
            else:max_skin_error=max(max_skin_error,delta)
maxuv=max(math.dist(x,y) for x,y in zip(a['uv'],b['uv']))
assert maxerr<1e-6 and maxuv<1e-6 and max_skin_error<1e-6
report={'source_incidence':a['incidence'],'split_incidence':b['incidence'],
        'source_loose_edges':a['loose_edges'],'split_loose_edges':b['loose_edges'],
        'coordinate_error':maxerr,'uv_error':maxuv,'non_pin_weight_error':max_skin_error,'pin_weight_max_change':max_pin_error,
        'split_original_vertices':sum(len(v)>1 for v in lookup.values()),
        'duplicate_copies':sum(len(v)-1 for v in lookup.values())}
if len(args)==4:
    bpy.ops.wm.open_mainfile(filepath=str(Path(args[3]).resolve()),load_ui=False);scene=bpy.context.scene;frames={}
    for frame in range(1,41):
        scene.frame_set(frame);bpy.context.view_layer.update()
        o=bpy.data.objects['Cloak'].evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh()
        vs=[o.matrix_world@v.co for v in m.vertices]
        assert len(vs)==len(b['verts']),'Demo must retain split indices; omit post-cloth welding'
        spans=[]
        for ids in lookup.values():
            if len(ids)>1:
                spans.append(max((vs[i]-vs[j]).length for i in ids for j in ids))
        frames[str(frame)]={'max_separation':max(spans),'over_0_001':sum(x>.001 for x in spans),'over_0_01':sum(x>.01 for x in spans)}
        o.to_mesh_clear()
    report['frames']=frames;report['max_separation']=max(x['max_separation'] for x in frames.values())
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
print('SEAM_INSPECTION',json.dumps({k:v for k,v in report.items() if k!='frames'}),flush=True)
