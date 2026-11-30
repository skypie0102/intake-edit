"""Render cloak alone from the front and from below, leaving source unchanged."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=2:raise ValueError('Pass demo blend and output prefix')
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()),load_ui=False);s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=640;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.engine='CYCLES';s.cycles.samples=16
for o in s.objects:
 if o.type=='MESH' and o.name!='Cloak':o.hide_render=True
c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=1.6
for f in range(1,21):s.frame_set(f);bpy.context.view_layer.update()
for name,loc,target,scale in [('front',(0,-4,.95),(0,0,.95),1.8),('underside',(0,0,-4),(0,0,.9),1.4)]:
 c.data.ortho_scale=scale;c.location=loc;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=args[1]+'_'+name+'.png';bpy.ops.render.render(write_still=True)
