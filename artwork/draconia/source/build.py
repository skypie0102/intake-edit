import bpy,math
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(p.parent/'draconia_rig_fix/Draconia_corrected_sleeves.blend'));rig=bpy.data.objects['Draconia Body Rig - experimental']
for key in ['Gaze_X','Gaze_Z','Brow_Raise','Smile']:
 rig[key]=0.0;rig.id_properties_ui(key).update(min=-1.0 if key in ('Gaze_X','Gaze_Z') else 0.0,max=1.0)
def add_key(obj,name,prop,transform,driver):
 if not obj.data.shape_keys:obj.shape_key_add(name='Basis')
 key=obj.shape_key_add(name=name);inv=obj.matrix_world.inverted();orig=obj.data.shape_keys.key_blocks['Basis']
 for v in obj.data.vertices:
  q=obj.matrix_world@orig.data[v.index].co;key.data[v.index].co=inv@transform(q)
 f=key.driver_add('value').driver;v=f.variables.new();v.name='v';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]';f.expression=driver
for n in ['Circle','Circle.001','Circle.002']:
 o=bpy.data.objects[n]
 for prop,axis,sign in [('Gaze_X',0,1),('Gaze_X',0,-1),('Gaze_Z',2,1),('Gaze_Z',2,-1)]:
  def shift(q,axis=axis,sign=sign):q=q.copy();q[axis]+=(.020 if axis==0 else .012)*sign;return q
  add_key(o,f'{prop}_{sign}',prop,shift,'max(0,v)' if sign==1 else 'max(0,-v)')
brow=bpy.data.objects['Plane.002'];add_key(brow,'Raise','Brow_Raise',lambda q:q+Vector((0,0,.018)),'max(0,v)')
mouth=bpy.data.objects['Plane.005'];qs=[mouth.matrix_world@v.co for v in mouth.data.vertices];mx=(min(q.x for q in qs)+max(q.x for q in qs))*.5;half=(max(q.x for q in qs)-min(q.x for q in qs))*.5
def smile(q):
 q=q.copy();t=min(1,abs(q.x-mx)/half);q.z+=.018*(t*t)-.002;return q
add_key(mouth,'Smile','Smile',smile,'max(0,v)')
s=bpy.context.scene;cam=s.camera;cam.data.ortho_scale=1.2;cam.location=(0,-6,1.72);cam.rotation_euler=(Vector((0,-.1,1.72))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=512;s.render.resolution_y=512;s.cycles.samples=16
poses=[('neutral',{}),('left',{'Gaze_X':-1}),('right',{'Gaze_X':1}),('up',{'Gaze_Z':1}),('down',{'Gaze_Z':-1}),('smile',{'Smile':1}),('surprised_brows',{'Brow_Raise':1}),('combination',{'Gaze_X':1,'Smile':1,'Brow_Raise':.5})]
for n,props in poses:
 for k in ['Gaze_X','Gaze_Z','Brow_Raise','Smile']:rig[k]=0.0
 for k,v in props.items():rig[k]=v
 rig.update_tag();bpy.context.view_layer.update();s.render.filepath=str(p/(n+'.png'));bpy.ops.render.render(write_still=True)
for k in ['Gaze_X','Gaze_Z','Brow_Raise','Smile']:rig[k]=0.0
cam.location=(0,-6,1.25);cam.rotation_euler=(Vector((0,0,1.17))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=2.65
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Draconia_face_controls_test.blend'))
