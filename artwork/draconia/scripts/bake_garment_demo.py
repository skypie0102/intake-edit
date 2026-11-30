"""Bake skirt then cloak to a new, self-contained study folder.

Run in Blender with: -- INPUT.blend OUTPUT.blend START END
Output and its automatically named blendcache directory must not already exist.
The input scene is never overwritten. Cache data is external and must travel
with the blend file, keeping both names unchanged.
"""
from pathlib import Path
import sys
import bpy

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(args) != 4:
    raise ValueError('Pass input.blend output.blend start_frame end_frame')
source, output = (Path(x).resolve() for x in args[:2])
start, end = map(int, args[2:])
cache_dir = output.parent / ('blendcache_' + output.stem)
if not source.is_file() or source == output or output.exists() or cache_dir.exists():
    raise ValueError('Input must exist, and output and its cache folder must be new')
if start >= end:
    raise ValueError('End frame must be after start frame')
output.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
s = bpy.context.scene
for name in ('Skirt', 'Cloak'):
    obj = bpy.data.objects[name]
    cloths = [m for m in obj.modifiers if m.type == 'CLOTH']
    if len(cloths) != 1:
        raise ValueError(f'{name} needs exactly one cloth modifier')
    if cloths[0].point_cache.is_baked:
        raise ValueError(f'{name} already has a baked cache; start from an unbaked copy')
# Avoid creating a .blend1 on the second save; never touch the input.
bpy.context.preferences.filepaths.save_version = 0
s.frame_set(start)
bpy.ops.wm.save_as_mainfile(filepath=str(output))
for name in ('Skirt', 'Cloak'):
    obj = bpy.data.objects[name]
    cloth = next(m for m in obj.modifiers if m.type == 'CLOTH')
    cache = cloth.point_cache
    cache.frame_start, cache.frame_end = start, end
    cache.use_disk_cache = True
    print('BAKE_START', name, flush=True)
    with bpy.context.temp_override(scene=s, object=obj, active_object=obj, point_cache=cache):
        result = bpy.ops.ptcache.bake(bake=True)
    if 'FINISHED' not in result or not cache.is_baked:
        raise RuntimeError(f'{name} bake did not complete: {result}')
    print('BAKE_COMPLETE', name, cache.info, flush=True)
s.frame_set(start)
bpy.ops.wm.save_as_mainfile(filepath=str(output))
print('SAVED_BAKED_STUDY', output, 'CACHE', cache_dir, flush=True)
