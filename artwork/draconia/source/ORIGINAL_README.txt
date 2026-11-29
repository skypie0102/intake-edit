DRACONIA GAZE AND SMILE CONTROL STUDY

Original model: Malfoid Chibi (Draco Malfoy), by 0x00001337
https://sketchfab.com/3d-models/malfoid-chibi-draco-malfoy-25dce601e17945a89fac8381fab5f7cc
The download screen listed Creative Commons Attribution; verify the exact license and character rights before distribution.

Draconia_face_controls_test.blend is a texture-packed Blender 4.3.2 scene based on the sleeve-correction rig. Select the armature object Draconia Body Rig - experimental and use its custom properties: Gaze_X and Gaze_Z (-1 to 1), Brow_Raise (0 to 1) and Smile (0 to 1). Shape keys and drivers move both iris/pupil/highlight assemblies together, raise the existing brow geometry, and bend the existing mouth into a modest smile. The eyes follow the existing head bone. Neutral is unchanged; these controls are experimental and limited in range, not a finished expression rig.

face_preview.webp and widget_preview.webp show the same 32-frame gaze and smile test at close-up and full-body scales. facial_poses.jpg shows static poses; angles.jpg tests horizontal gaze with a small head tilt at a three-quarter angle. Control drivers and neutral values were checked. The clips are diagnostic, not finished character performances. The source face has white eye regions baked into the head texture, which complicates blinking. Two early lid-mask experiments were rejected because their edges and shapes looked visibly wrong; no blink is included in this rig. There are no proper eyelid, full mouth, sad/angry expression, or finger controls. The previous prototype cloth/hair/skirt simulation has not been ported. The elbow and cloak require more animation-specific testing and correction. The complete character rig is not finished; no physical device test has been performed.

The .blend is self-contained with packed textures. build.py and render.py document the changes but require the previous sleeve-correction scene in its original workspace. validate.py tests custom properties and shape-key drivers. Physics clip from the previous rig was removed from the remote preview pack to make space; it remains available in the earlier physics prototype package.
