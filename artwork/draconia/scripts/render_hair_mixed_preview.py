"""Render a rear-view WebP diagnostic from a baked hair motion demo.

Requires Blender 4.3.2 and ffmpeg. Pass demo.blend and output.webp after --.
The source is not modified; intermediate PNGs use a temporary directory.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy, subprocess, sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:raise ValueError('Pass input .blend and output .webp after --')
source,output=map(lambda x:Path(x).resolve(),args)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=320;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
s.render.engine='CYCLES';s.cycles.samples=8
cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=2.65;cam.location=(4,-6,1.5)
cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
output.parent.mkdir(parents=True,exist_ok=True)
with TemporaryDirectory(prefix='draconia-hair-preview-') as d:
    folder=Path(d)
    for frame in range(1,41):
        s.frame_set(frame);s.render.filepath=str(folder/f'{frame:03}.png');bpy.ops.render.render(write_still=True)
    fps=s.render.fps/s.render.fps_base
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i',str(folder/'%03d.png'),'-c:v','libwebp','-q:v','80','-loop','0',str(output)],check=True)
print('PREVIEW_SAVED',output)
