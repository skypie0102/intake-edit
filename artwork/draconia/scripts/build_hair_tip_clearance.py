"""Build a small right-tip clearance study from the moving-hair candidate.

The input is preserved. The output will be overwritten on rebuild. This is
geometry preparation, not a collision-aware spring solver.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_motion_clearance.blend'),load_ui=False)
hair=bpy.data.objects['Hair'];world=hair.matrix_world.copy();inverse=world.inverted()
for vertex in hair.data.vertices:
    p=world@vertex.co;x,y,z=p
    # A tapered adjustment to the low right rear tips, away from the cloak.
    right=max(0.,min(1.,(x-.05)/.12))
    back=max(0.,min(1.,(y-.08)/.12))
    vertical=max(0.,min(1.,(z-.75)/.13))*max(0.,min(1.,(1.20-z)/.15))
    p.y+=.03*right*back*vertical
    vertex.co=inverse@p
hair.data.update();bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_tip_clearance.blend'))
