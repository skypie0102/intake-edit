"""Build a non-destructive experimental spring-baked hair rig.

Input and older studies are preserved. Output is overwritten on rebuild.
The tip bones only move after an animation is baked with bake_hair_springs.py.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_clearance.blend'),load_ui=False)
rig=bpy.data.objects['Draconia Body Rig - experimental'];hair=bpy.data.objects['Hair']
# The original cloth destroys this closed volume; retain its settings in the
# input file and test an articulated, explicitly baked alternative separately.
for mod in list(hair.modifiers):
    if mod.type=='CLOTH':hair.modifiers.remove(mod)
if hair.vertex_groups.get('Physics pin'):hair.vertex_groups.remove(hair.vertex_groups['Physics pin'])
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for name,x in (('HairTip.L',-.18),('HairTip.C',0),('HairTip.R',.18)):
    bone=rig.data.edit_bones.new(name);bone.head=(x,.12,1.43);bone.tail=(x,.16,.95);bone.parent=rig.data.edit_bones['Head'];bone.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT')
for name in ('Head','HairTip.L','HairTip.C','HairTip.R'):
    old=hair.vertex_groups.get(name)
    if old:hair.vertex_groups.remove(old)
head=hair.vertex_groups.new(name='Head');groups={k:hair.vertex_groups.new(name='HairTip.'+k) for k in ('L','C','R')}
for v in hair.data.vertices:
    p=hair.matrix_world@v.co
    # Keep the scalp and upper hair rigid with the head, and blend the lower
    # hair into three broad controls. The cap limits stylized mesh distortion.
    influence=.65*max(0,min(1,(1.42-p.z)/.45))
    side=max(-1.,min(1.,p.x/.24));wl=max(0.,-side);wr=max(0.,side);wc=1-abs(side)
    head.add([v.index],1-influence,'REPLACE')
    for key,weight in (('L',wl),('C',wc),('R',wr)):
        if influence*weight>0:groups[key].add([v.index],influence*weight,'REPLACE')
bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_spring_rig.blend'))
