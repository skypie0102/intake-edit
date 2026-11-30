"""Check cuff topology and polygon areas against the preserved input scene."""
from pathlib import Path
import bpy, json, statistics

root = Path(__file__).resolve().parents[1]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    mesh = bpy.data.objects['Jacket Hands'].data
    mesh.update()
    return [(p.area, p.normal.copy(), tuple(p.vertices)) for p in mesh.polygons]

before = read(root / 'Draconia_underarm_drape.blend')
after = read(root / 'Draconia_cuff_clearance.blend')
assert len(before) == len(after) and all(a[2] == b[2] for a, b in zip(before, after))
ratios = [b[0] / a[0] for a, b in zip(before, after) if a[0] > 1e-10]
flipped = [i for i, (a, b) in enumerate(zip(before, after)) if a[0] > 1e-10 and b[0] > 1e-10 and a[1].dot(b[1]) < 0]
small = [i for i, (a, b) in enumerate(zip(before, after)) if a[0] > 1e-10 and b[0] / a[0] < .25]
assert not flipped and not small, (flipped, small)
report = {'polygons': len(before), 'min_area_ratio': min(ratios), 'median_area_ratio': statistics.median(ratios), 'max_area_ratio': max(ratios), 'flipped_faces': flipped, 'faces_below_quarter_area': small}
out = root / 'review' / 'cuff_geometry_report.json'
out.write_text(json.dumps(report, indent=2) + '\n')
print('CUFF_GEOMETRY_OK', json.dumps(report))
