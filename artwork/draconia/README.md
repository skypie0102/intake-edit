# Draconia editable physics study

This is a work in progress, not a finished collision-free rig or production widget asset. The accompanying source archive is the user's supplied gaze and smile study; it retains its original README, scripts and previews. `source/Draconia_face_controls_original.blend` is an unchanged copy of its packed Blender scene. `Draconia_physics_working.blend` is a separate editable scene, made in Blender 4.3.2. Its textures are packed. The `Wand` object was removed from the working scene; the original remains intact in `source/`. The original hand retains its gripping pose and does not have finger controls.

## Physics

The working scene retains the body armature, sleeve corrective smoothing and experimental gaze, brow and smile controls. Cloth modifiers were added after skinning to Hair, Cloak and Skirt, with painted pin groups and object/self collision enabled. Body colliders are Head, Neck, Jacket, Jacket Hands, Arms and Legs. Collision is arranged in one direction: body, then skirt, then cloak, then hair. Thus the cloak can respond to the simulated skirt and the hair to the simulated cloak. Collision is not a guarantee of clearance, especially where meshes already overlap. The simulation has not been baked. Start at frame 1 and play sequentially or bake a cache before evaluating another frame; cache range is 1–120 and must be adjusted for longer animations.

To recreate the working scene (overwrites that file; make a backup of any edits first):

```sh
blender -b --disable-autoexec --python artwork/draconia/scripts/build_physics.py
```

To run the 40-frame diagnostic and render three front views (overwrites `review` output; it does not save its temporary animation in the working scene):

```sh
blender -b --disable-autoexec --threads 4 --python artwork/draconia/scripts/check_physics.py
```

`review/intersection_report.json` records intersecting evaluated polygon pairs, not a direct count of visible defects or an exhaustive collision certification. At frames 1, 20 and 40 respectively, cloak/skirt reports 51, 0 and 32 pairs, cloak/undersleeves 229, 219 and 229, and hair/head 21 throughout. Some overlaps can be intentional attachment geometry, but they require visual and geometric review. The cloak/skirt pair has no garment collision at frame 1 to resolve its pre-existing overlap; a later sample still overlaps. The checks cover only one small artificial motion and a limited set of object pairs, and the front renders do not prove other angles are clean. The collision problem is **not resolved**. Test and correct intersections and sleeve weighting/topology over the intended animation poses; consider adjusting resting geometry, separating intentional attachment regions, and adding appropriate collision proxies. Validate warm-up, natural motion, self-intersections and side/rear views before making any production animation.

No changes were made to the app or preview deployment. The existing project design and preservation requirements remain in `docs/DRACONIA_COMPANION.md` and `ROADMAP.md`. The source archive's `build.py` requires an older scene that was not included; the packed original and the new build script are sufficient to rebuild this particular study. Confirm the source model's attribution and applicable rights before redistribution as documented in the original notes.

## Symmetric neutral T-pose — 2026-11-29

`Draconia_neutral_T_pose.blend` is the new working candidate. It removes the old asymmetry by straightening the right arm, baking the deformed arm, cloak and undersleeve meshes into the armature rest pose, and mirroring the right-side arm, sleeve and cloak geometry and skin groups onto the left. The corresponding left arm bones are mirrored from the right. The legs were already mirrored in the source. This changes the previous arm and cloak appearance on the left; `Draconia_physics_working.blend` and the original remain untouched. Hands are the original low-detail mitten geometry and have no finger controls. No new animation is included.

Build this candidate from the previous working scene (this overwrites the candidate; back up edits first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_neutral_pose.py
```

Test from repository root:

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 4 --python artwork/draconia/scripts/check_neutral_pose.py
```

The test verifies arm and leg rest-bone symmetry, mirrored vertex positions for arms, sleeves, cloak and legs, the gaze drivers, presence of cloth and collision settings, and finite coordinates through a small 40-frame motion. It writes front, angled and back renders and a limited intersection report in `review/neutral_t_pose/`. In this motion, cloak/skirt surface-pair counts are 9, 0 and 0 at frames 1, 20 and 40; cloak/undersleeve counts are 334, 346 and 334. Counts include intended layered and attachment overlaps and cannot establish whether every visible collision is fixed. The cape also stretches into broad triangular shapes beneath the raised arms, and cuff/undersleeve intersections remain. These need manual topology and weight work, animation-specific motion tests and visual review from all angles. Self-collisions and all possible body/garment combinations were not exhaustively tested. Simulation cache is not baked; evaluate sequentially or bake from frame 1. This is a rest-pose and physics study, not a finished collision-free production rig.
