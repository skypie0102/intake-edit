"""Build a hair pose-clearance candidate from the tip-clearance checkpoint.

Previous scenes are preserved. Rebuilding overwrites only the named output.
The spring remains a baked, non-collision-responsive approximation.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_tip_clearance.blend'),load_ui=False)
hair=bpy.data.objects['Hair'];world=hair.matrix_world.copy();inverse=world.inverted()
for vertex in hair.data.vertices:
    p=world@vertex.co;x,y,z=p
    # Move the broad right-rear shoulder section as a coherent surface.
    right=max(0.,min(1.,(x-.03)/.15))
    back=max(0.,min(1.,(y+.08)/.16))
    vertical=max(0.,min(1.,(z-.85)/.25))*max(0.,min(1.,(1.75-z)/.25))
    p.y+=.03*right*back*vertical
    # Then ease the left fringe away from the sleeve. Recompute y because the
    # two smooth masks can overlap; this matches the reviewed trial exactly.
    x,y,z=p
    left=max(0.,min(1.,(-x-.15)/.12))
    front=max(0.,min(1.,(.04-y)/.12))
    vertical=max(0.,min(1.,(z-1.15)/.15))*max(0.,min(1.,(1.68-z)/.15))
    p.y-=.06*left*front*vertical
    vertex.co=inverse@p
hair.data.update();bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_pose_clearance.blend'))
