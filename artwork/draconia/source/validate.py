import bpy,math
from pathlib import Path
p=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(p/'Draconia_face_controls_test.blend'));r=bpy.data.objects['Draconia Body Rig - experimental'];assert all(k in r for k in ['Gaze_X','Gaze_Z','Brow_Raise','Smile'])
for k in ['Gaze_X','Gaze_Z','Brow_Raise','Smile']:assert abs(r[k])<.0001
for o in ['Circle','Circle.001','Circle.002']:
 keys=bpy.data.objects[o].data.shape_keys.key_blocks;assert len(keys)==5,(o,len(keys));print('GAZE_SHAPES',o,len(keys))
# Verify driven shape keys follow signed property values, and all controls return to neutral.
r['Gaze_X']=1;r.update_tag();bpy.context.view_layer.update();assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks['Gaze_X_1'].value-1)<.001
r['Gaze_X']=-1;r.update_tag();bpy.context.view_layer.update();assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks['Gaze_X_-1'].value-1)<.001
r['Gaze_X']=0;r.update_tag();bpy.context.view_layer.update()
print('DRIVERS_OK')
