"""Check changed mesh topology, face areas and normals against cuff study."""
from pathlib import Path
import bpy, json, statistics
root = Path(__file__).resolve().parents[1]
names = ('Cloak', 'Jacket Hands', 'Arms')
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    result = {}
    for name in names:
        mesh = bpy.data.objects[name].data
        mesh.update()
        result[name] = [(p.area, p.normal.copy(), tuple(p.vertices)) for p in mesh.polygons]
    return result
before, after = read(root / 'Draconia_cuff_clearance.blend'), read(root / 'Draconia_slimmer_cloak.blend')
report = {}
for name in names:
    a, b = before[name], after[name]
    assert len(a) == len(b) and all(x[2] == y[2] for x, y in zip(a, b)), name
    ratios = [y[0]/x[0] for x,y in zip(a,b) if x[0] > 1e-10]
    flipped = [i for i,(x,y) in enumerate(zip(a,b)) if x[0] > 1e-10 and y[0] > 1e-10 and x[1].dot(y[1]) < 0]
    small = [i for i,(x,y) in enumerate(zip(a,b)) if x[0] > 1e-10 and y[0]/x[0] < .25]
    assert not flipped and not small, (name,flipped,small)
    report[name] = {'polygons':len(a), 'min_area_ratio':min(ratios), 'median_area_ratio':statistics.median(ratios), 'flipped_faces':flipped, 'faces_below_quarter_area':small}
out = root/'review'/'slimmer_geometry_report.json'
out.write_text(json.dumps(report,indent=2)+'\n')
print('SLIMMER_GEOMETRY_OK',json.dumps(report))
