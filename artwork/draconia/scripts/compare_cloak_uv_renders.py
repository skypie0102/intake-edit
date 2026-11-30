"""Summarize pixel differences in saved seam-study renders (requires Pillow)."""
from pathlib import Path
import json
from PIL import Image,ImageChops
root=Path(__file__).resolve().parents[1];a=root/'review/cloak_manifold_mixed';b=root/'review/cloak_seam_uv_mixed';lining=root/'review/cloak_seam_uv_lining'
def compare(x,y):
    first=Image.open(x).convert('RGBA');second=Image.open(y).convert('RGBA');assert first.size==second.size
    diff=ImageChops.difference(first.convert('RGB'),second.convert('RGB'))
    count=sum(pixel!=(0,0,0) for pixel in diff.get_flattened_data())
    alpha_changed=sum(p!=q for p,q in zip(first.getchannel('A').get_flattened_data(),second.getchannel('A').get_flattened_data()))
    return {'size':first.size,'rgb_changed_pixels':count,'rgb_changed_bbox':diff.getbbox(),'alpha_changed_pixels':alpha_changed}
names=('physics_front_001.png','physics_front_020.png','physics_front_040.png','physics_angle_020.png','neutral_angle.png','neutral_back.png','rear_001.png','rear_020.png','rear_040.png')
result={'full_character':{name:compare(a/name,b/name) for name in names},'cloak_only':{name:compare(lining/f'cloak-lining-before_{name}.png',lining/f'cloak-lining-after_{name}.png') for name in ('front','underside')}}
result['rear_040_center_pixels']={str(p):{'before':Image.open(a/'rear_040.png').convert('RGBA').getpixel(p),'after':Image.open(b/'rear_040.png').convert('RGBA').getpixel(p)} for p in ((384,520),(384,550),(384,580))}
out=b/'render_comparison.json';out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
