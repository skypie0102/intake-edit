"""Build a symmetric standing T-pose from the preserved physics study."""
import bpy,bmesh
from pathlib import Path
root=Path(__file__).resolve().parents[1]
from mathutils import Vector,Matrix
bpy.ops.wm.open_mainfile(filepath=str(root / 'Draconia_physics_working.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['Draconia Body Rig - experimental']
for name in ('UpperArm.R','Forearm.R','Hand.R'):
 p=r.pose.bones[name]; q=(p.tail-p.head).normalized().rotation_difference(Vector((1,0,0)))
 p.matrix=Matrix.Translation(p.head)@q.to_matrix().to_4x4()@Matrix.Translation(-p.head)@p.matrix
 bpy.context.view_layer.update()
# Bake skin deformation into meshes affected by arm pose.
for o in bpy.data.objects:
 if o.type!='MESH' or not any(g.name.endswith('.R') and ('Arm' in g.name or 'Hand' in g.name) for g in o.vertex_groups): continue
 assert not o.data.shape_keys, o.name
 disabled=[]
 for m in o.modifiers:
  if m.type!='ARMATURE': disabled.append((m,m.show_viewport));m.show_viewport=False
 bpy.context.view_layer.update(); eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); em=eo.to_mesh()
 assert len(em.vertices)==len(o.data.vertices)
 for v,ev in zip(o.data.vertices,em.vertices): v.co=ev.co
 eo.to_mesh_clear()
 for m,enabled in disabled: m.show_viewport=enabled
 print('BAKED',o.name)
# apply arm pose to rest bones
bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode!='OBJECT' else None
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);bpy.context.view_layer.objects.active=r
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='EDIT')
for base in ('UpperArm','Forearm','Hand'):
 right=r.data.edit_bones[base+'.R'];left=r.data.edit_bones[base+'.L']
 left.head=Vector((-right.head.x,right.head.y,right.head.z));left.tail=Vector((-right.tail.x,right.tail.y,right.tail.z))
 axis=right.matrix.to_3x3()@Vector((0,0,1));axis.x=-axis.x
 left.align_roll(axis)
bpy.ops.object.mode_set(mode='OBJECT')
# Mirror the unposed right side to the left, including UV data and skin groups.
for name in ('Arms','Cloak','Jacket Hands'):
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data)
 # Run symmetry in armature coordinates (rig is identity).
 for v in bm.verts: v.co=o.matrix_world@v.co
 bmesh.ops.symmetrize(bm,input=list(bm.verts)+list(bm.edges)+list(bm.faces),direction='X',dist=0.00001)
 deform=bm.verts.layers.deform.active
 swap={g.index:o.vertex_groups.get(g.name[:-2]+('.L' if g.name.endswith('.R') else '.R')).index for g in o.vertex_groups if g.name.endswith(('.L','.R')) and o.vertex_groups.get(g.name[:-2]+('.L' if g.name.endswith('.R') else '.R'))}
 for v in bm.verts:
  if v.co.x < -0.00001 and deform:
   d=v[deform]; weights=dict(d.items())
   for idx in swap:
    if idx in d: del d[idx]
   for idx,weight in weights.items():
    if idx in swap:d[swap[idx]]=weight
  v.co=o.matrix_world.inverted()@v.co
 bm.to_mesh(o.data);bm.free();o.data.update();print('MIRRORED',name)
bpy.context.view_layer.update()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Draconia_neutral_T_pose.blend'))
