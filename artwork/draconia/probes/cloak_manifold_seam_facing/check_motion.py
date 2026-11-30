"""Measure a bound facing through frames 1–40; pass DEMO and REPORT after --."""
import bpy,sys,json,math,statistics
from pathlib import Path
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:raise ValueError('Pass demo and output report')
p=Path(args[0]).resolve();out=Path(args[1]).resolve();out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False);s=bpy.context.scene;o=bpy.data.objects['Cloak seam visual facing'];mod=next(m for m in o.modifiers if m.type=='SURFACE_DEFORM');assert mod.is_bound and mod.target.name=='Cloak'
rows={};base=None
for f in range(1,41):
 s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];faces=[tuple(p.vertices) for p in m.polygons];norm=[p.normal.copy() for p in m.polygons];area=[p.area for p in m.polygons]
 assert all(math.isfinite(x) and abs(x)<100 for a in v for x in a)
 if base is None:base=(norm,area,v)
 ratios=[a/b for a,b in zip(area,base[1]) if b>1e-10];flips=sum(a.dot(b)<0 for a,b in zip(norm,base[0]));own=BVHTree.FromPolygons(v,faces);pairs=sum(1 for i,j in own.overlap(own) if i<j and not set(faces[i]).intersection(faces[j]));
 rows[f]={'area_min_ratio':min(ratios),'flips_vs_rest':flips,'self_pairs':pairs,'max_rest_vertex_motion':max((a-b).length for a,b in zip(v,base[2]))};e.to_mesh_clear()
print('FACING',json.dumps({'frames':len(rows),'min_area_ratio':min(x['area_min_ratio'] for x in rows.values()),'max_flips':max(x['flips_vs_rest'] for x in rows.values()),'max_self':max(x['self_pairs'] for x in rows.values()),'max_motion':max(x['max_rest_vertex_motion'] for x in rows.values())}),flush=True)
out.write_text(json.dumps(rows,indent=2)+'\n')
