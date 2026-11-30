"""Validate spring-rig rest pose, weights, packed images, and face drivers."""
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
def read_neutral_hair(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    bpy.context.scene.frame_set(1)
    o=bpy.data.objects['Hair'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=o.to_mesh();result=[o.matrix_world@v.co for v in mesh.vertices];o.to_mesh_clear()
    return result
before=read_neutral_hair(root/'Draconia_hair_clearance.blend')
after=read_neutral_hair(root/'Draconia_hair_spring_rig.blend')
assert len(before)==len(after)
error=max((a-b).length for a,b in zip(before,after))
assert error<1e-5,('neutral hair changed',error)
rig=bpy.data.objects['Draconia Body Rig - experimental'];hair=bpy.data.objects['Hair']
assert bpy.data.objects.get('Wand') is None
assert all(n in rig.pose.bones for n in ('HairTip.L','HairTip.C','HairTip.R'))
assert not any(m.type=='CLOTH' for m in hair.modifiers)
for v in hair.data.vertices:
    total=sum(g.weight for g in v.groups if hair.vertex_groups[g.group].name in ('Head','HairTip.L','HairTip.C','HairTip.R'))
    assert abs(total-1)<1e-5,(v.index,total)
for base in ('UpperArm','Forearm','Hand','Thigh','Shin','Foot','HairTip'):
    a,b=(rig.data.bones[base+'.'+side] for side in ('L','R'))
    for x,y in ((a.head_local,b.head_local),(a.tail_local,b.tail_local)):
        assert (x-Vector((-y.x,y.y,y.z))).length<1e-5,base
for value,key in ((1,'Gaze_X_1'),(-1,'Gaze_X_-1')):
    rig['Gaze_X']=value;rig.update_tag();bpy.context.view_layer.update()
    assert abs(bpy.data.objects['Circle'].data.shape_keys.key_blocks[key].value-1)<1e-3
for image in bpy.data.images:
    if image.source=='FILE' and image.filepath and image.name!='Render Result':
        assert image.packed_file,('texture not packed',image.name)
print('SPRING_REST_VALIDATED','max_hair_position_error',error)
