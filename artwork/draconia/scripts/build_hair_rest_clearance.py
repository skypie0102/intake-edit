"""Build a rest-clearance hair study from the spring-rig scene.

The previous scene is preserved; this overwrites only the named output. The
spring bake remains experimental and has no collision response.
"""
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'Draconia_hair_spring_rig.blend'),load_ui=False)
hair=bpy.data.objects['Hair'];world=hair.matrix_world.copy();inverse=world.inverted()
for vertex in hair.data.vertices:
    p=world@vertex.co
    x,y,z=p
    # Make a tapered adjustment only around the back-neck and left fringe,
    # where the sculpted hair intersects the cloak at rest.
    vertical=max(0.,min(1.,(z-1.15)/.12))*max(0.,min(1.,(1.65-z)/.15))
    back=max(0.,min(1.,(y-.05)/.12))
    fringe=max(0.,min(1.,(-x-.22)/.10))*max(0.,min(1.,(.02-y)/.08))
    p.y+=.08*back*vertical-.08*fringe*vertical
    vertex.co=inverse@p
hair.data.update();bpy.context.scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Draconia_hair_rest_clearance.blend'))
