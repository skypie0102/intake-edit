import bpy,math
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(p/'Draconia_face_controls_test.blend'));s=bpy.context.scene;r=bpy.data.objects['Draconia Body Rig - experimental'];s.render.resolution_x=320;s.render.resolution_y=320;s.cycles.samples=12;cam=s.camera
keypoints=[(0,0,0,0),(5,-1,0,0),(10,-1,0,0),(15,1,0,0),(19,1,0,0),(24,0,-1,.6),(28,0,-1,.6),(32,0,0,0)]
def sample(t):
 for j in range(len(keypoints)-1):
  a,b=keypoints[j],keypoints[j+1]
  if a[0]<=t<=b[0]:
   x=(t-a[0])/(b[0]-a[0]);x=x*x*(3-2*x);return tuple(a[k]*(1-x)+b[k]*x for k in range(1,4))
 return (0,0,0)
for clip,scale,loc,target in [('face',1.2,(0,-6,1.72),(0,-.1,1.72)),('widget',2.65,(0,-6,1.25),(0,0,1.17))]:
 cam.data.ortho_scale=scale;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();d=p/clip;d.mkdir(exist_ok=True)
 for i in range(32):
  x,z,smile=sample(i);r['Gaze_X']=x;r['Gaze_Z']=z;r['Smile']=smile;r['Brow_Raise']=.25*smile;r.update_tag();bpy.context.view_layer.update()
  s.render.filepath=str(d/f'{i:02}.png');bpy.ops.render.render(write_still=True)
for k in ['Gaze_X','Gaze_Z','Brow_Raise','Smile']:r[k]=0
r.update_tag();cam.location=(0,-6,1.25);cam.data.ortho_scale=2.65;cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler();bpy.ops.wm.save_as_mainfile(filepath=str(p/'Draconia_face_controls_test.blend'))
