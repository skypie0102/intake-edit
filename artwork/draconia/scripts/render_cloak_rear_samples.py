"""Render rear views of a 40-frame cloth demo at frames 1, 20 and 40.

Usage after --: DEMO.blend OUTPUT_PREFIX. The source is not saved.
"""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:raise ValueError('Pass demo.blend and output prefix')
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()),load_ui=False);s=bpy.context.scene
s.render.resolution_x=s.render.resolution_y=768;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.engine='CYCLES';s.cycles.samples=16
c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=2.25;c.location=(0,6,1.25);c.rotation_euler=(Vector((0,0,1.17))-c.location).to_track_quat('-Z','Y').to_euler()
for f in range(1,41):
 s.frame_set(f);bpy.context.view_layer.update()
 if f in (1,20,40):
  s.render.filepath=f'{args[1]}_{f:03}.png';bpy.ops.render.render(write_still=True)
