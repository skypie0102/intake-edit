"""Build a localized rear-hair clearance study from the prior spring rig.

The previous scene is preserved; rebuilding overwrites only this output.
This rest-shape change does not add collision response to the spring bake.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_rest_clearance.blend'),load_ui=False)
hair=bpy.data.objects['Hair'];world=hair.matrix_world.copy();inverse=world.inverted()
for vertex in hair.data.vertices:
    p=world@vertex.co;x,y,z=p
    # Move a smoothly blended portion of the lower left rear hair back from
    # the shoulder. The scalp, fringe, other side and lower tips taper out.
    left=max(0.,min(1.,(-x-.10)/.22))
    back=max(0.,min(1.,(y+.12)/.16))
    vertical=max(0.,min(1.,(z-.95)/.20))*max(0.,min(1.,(1.70-z)/.25))
    p.y+=.09*left*back*vertical
    vertex.co=inverse@p
hair.data.update();bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_motion_clearance.blend'))
