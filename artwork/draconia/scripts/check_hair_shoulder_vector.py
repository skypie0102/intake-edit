"""Check neutral shape, corrective driver, hair surface and rest contacts."""
from pathlib import Path
import bpy,json,statistics
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False);bpy.context.scene.frame_set(1)
    obj=bpy.data.objects['Hair'];mesh=obj.data;mesh.update()
    return [(v.co.copy()) for v in mesh.vertices],[(p.area,p.normal.copy(),tuple(p.vertices)) for p in mesh.polygons]
base_coords,base_faces=read(root/'Draconia_hair_pose_clearance.blend')
new_coords,new_faces=read(root/'Draconia_hair_shoulder_vector.blend')
assert len(base_coords)==len(new_coords) and len(base_faces)==len(new_faces)
error=max((a-b).length for a,b in zip(base_coords,new_coords));assert error<1e-6
assert all(a[2]==b[2] for a,b in zip(base_faces,new_faces))
rig=bpy.data.objects['Draconia Body Rig - experimental'];hair=bpy.data.objects['Hair'];keys=hair.data.shape_keys;key=keys.key_blocks['ShoulderClearance.R']
curve=next(c for c in keys.animation_data.drivers if c.data_path.endswith('key_blocks["ShoulderClearance.R"].value'))
arm=rig.pose.bones['UpperArm.R'];arm.rotation_mode='XYZ';driver_samples={}
for angle,expected in ((0.,0.),(.25,0.),(.425,.5),(.5,1.),(-.5,0.)):
    arm.rotation_euler.x=angle;rig.update_tag();bpy.context.view_layer.update();driver_samples[str(angle)]=key.value
    assert abs(key.value-expected)<1e-4,(angle,key.value)
arm.rotation_euler.x=0;arm.rotation_mode='QUATERNION'
from mathutils import Quaternion
arm.rotation_quaternion=Quaternion((1,0,0),.425);rig.update_tag();bpy.context.view_layer.update()
assert abs(key.value-.5)<1e-4, ('quaternion',key.value)
driver_samples['quaternion_0.425']=key.value
arm.rotation_quaternion=Quaternion((1,0,0),0);rig.update_tag();bpy.context.view_layer.update()
assert bpy.data.objects.get('Wand') is None
for value,name in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
    rig['Gaze_X']=value;rig.update_tag();bpy.context.view_layer.update();assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[name].value-1)<1e-3
for image in bpy.data.images:
    if image.source=='FILE' and image.filepath and image.name!='Render Result':assert image.packed_file,image.name
# Test the sculpted shape at full influence in a detached mesh, without saving.
mesh=hair.data.copy()
for vertex,target in zip(mesh.vertices,key.data):vertex.co=target.co
mesh.update();shape_faces=[(p.area,p.normal.copy(),tuple(p.vertices)) for p in mesh.polygons]
ratios=[b[0]/a[0] for a,b in zip(base_faces,shape_faces) if a[0]>1e-10]
flipped=[i for i,(a,b) in enumerate(zip(base_faces,shape_faces)) if a[0]>1e-10 and b[0]>1e-10 and a[1].dot(b[1])<0]
small=[i for i,(a,b) in enumerate(zip(base_faces,shape_faces)) if a[0]>1e-10 and b[0]/a[0]<.25]
vertices=[hair.matrix_world@v.co for v in mesh.vertices];faces=[tuple(p.vertices) for p in mesh.polygons];tree=BVHTree.FromPolygons(vertices,faces)
self_pairs={(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])}
assert not flipped and not small and not self_pairs,(flipped,small,self_pairs)
report={'neutral_coordinate_error':error,'driver_samples':driver_samples,'full_corrective_min_face_area_ratio':min(ratios),'full_corrective_median_face_area_ratio':statistics.median(ratios),'full_corrective_flipped_faces':flipped,'full_corrective_small_faces':small,'full_corrective_self_pairs':len(self_pairs)}
(root/'review/hair_shoulder_vector_report.json').write_text(json.dumps(report,indent=2)+'\n')
print('HAIR_SHOULDER_CORRECTIVE_OK',json.dumps(report))
