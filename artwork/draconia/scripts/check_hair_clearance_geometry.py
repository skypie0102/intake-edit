"""Check edited hair topology, face areas, and normals against stability scene."""
from pathlib import Path
import bpy, json, statistics
root=Path(__file__).resolve().parents[1]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    mesh=bpy.data.objects['Hair'].data;mesh.update()
    return [(p.area,p.normal.copy(),tuple(p.vertices)) for p in mesh.polygons]
a=read(root/'Draconia_hair_stability.blend');b=read(root/'Draconia_hair_clearance.blend')
assert len(a)==len(b) and all(x[2]==y[2] for x,y in zip(a,b))
rat=[y[0]/x[0] for x,y in zip(a,b) if x[0]>1e-10]
flipped=[i for i,(x,y) in enumerate(zip(a,b)) if x[0]>1e-10 and y[0]>1e-10 and x[1].dot(y[1])<0]
small=[i for i,(x,y) in enumerate(zip(a,b)) if x[0]>1e-10 and y[0]/x[0]<.25]
assert not flipped and not small
report={'polygons':len(a),'min_area_ratio':min(rat),'median_area_ratio':statistics.median(rat),'max_area_ratio':max(rat),'flipped_faces':flipped,'faces_below_quarter_area':small}
(root/'review'/'hair_clearance_geometry_report.json').write_text(json.dumps(report,indent=2)+'\n')
print('HAIR_CLEARANCE_GEOMETRY_OK',json.dumps(report))
