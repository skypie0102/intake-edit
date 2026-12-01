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

## Undersleeve clearance study — 2026-11-30

`Draconia_sleeve_clearance.blend` is a further experimental working scene built from `Draconia_neutral_T_pose.blend`; both source scenes remain intact. It keeps the symmetric standing T-pose, removes no further objects, and moves the hidden undersleeve surface inward near the middle of each arm, tapering the change near the shoulder and cuff. The rest of the rig, collision objects, and experimental unbaked cloth setup remain present. This is a geometric clearance experiment; it is not a completed fix for all intersections or garment physics.

Rebuild the candidate (overwrites only the candidate; back up any edits to it first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_sleeve_clearance.py
```

The following comparable tests generate a 40-frame keyed movement with both arms and a leg moving, simulate sequentially, check symmetry and gaze controls, and record evaluated polygon overlaps every five frames. They overwrite their output folders and do not save the diagnostic animation into the .blend:

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 4 --python artwork/draconia/scripts/check_sleeve_clearance.py -- artwork/draconia/Draconia_neutral_T_pose.blend /tmp/draconia-sleeve-baseline
blender -b --disable-autoexec --python-exit-code 1 --threads 4 --python artwork/draconia/scripts/check_sleeve_clearance.py -- artwork/draconia/Draconia_sleeve_clearance.blend /tmp/draconia-sleeve-candidate
```

The saved [baseline](review/sleeve_baseline/intersection_report.json) and [candidate](review/sleeve_clearance/intersection_report.json) reports show cloak/undersleeve polygon-pair counts decreasing from 334–355 to 128–142 over the nine sampled frames. Undersleeve/hand counts range from 32–42 in both; at two samples the candidate count is two or fewer pairs higher. The posed cloak/hand count still reaches 12 pairs, cloak/jacket up to 118, and cloak/skirt up to 8. Some intersecting surfaces are intentional layers or attachment geometry; pair counts are a coarse diagnostic, not a measure of visible defects, penetration depth, or absence of collisions. The sample images show the cloak still stretches into broad underarm panels. Further manual topology and skinning work, clearance analysis, additional poses and visual review are needed, including animation-specific tests and final cache bakes. No production animation or device test was performed.

## Underarm drape study — 2026-11-30

`Draconia_underarm_drape.blend` is a further experimental candidate; `Draconia_sleeve_clearance.blend` and earlier scenes remain intact. Its cloak underarm panels were drawn inward symmetrically, and the hidden undersleeves narrowed further in the mid-arm region. This reduces the broad stretched-panel silhouette in the front and back views. It preserves the existing standing T-pose and experimental, unbaked cloth settings; the change does not create a finished production rig.

Rebuild from the preceding study (overwrites only this output scene, so back up edits first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_underarm_drape.py
```

The existing `check_sleeve_clearance.py` was run with this scene to repeat the nine-sample, 40-frame mixed-motion comparison. `check_arm_lowering.py` adds a second diagnostic in which both arms lower and the elbows bend before returning to the T-pose. Each simulates sequentially, checks rest symmetry and gaze drivers, and emits rendered views and polygon-intersection reports. Reproduce the lowering comparison with:

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 4 --python artwork/draconia/scripts/check_arm_lowering.py -- artwork/draconia/Draconia_sleeve_clearance.blend /tmp/draconia-lowering-baseline
blender -b --disable-autoexec --python-exit-code 1 --threads 4 --python artwork/draconia/scripts/check_arm_lowering.py -- artwork/draconia/Draconia_underarm_drape.blend /tmp/draconia-lowering-underarm
```

Results and views are preserved in `review/underarm_drape`, `review/lowering_baseline`, and `review/lowering_underarm`. Across the mixed-motion samples, cloak/undersleeve intersection counts change from 128–142 to 109–122, while undersleeve/hand counts change from 32–42 to 32–45. In the arm-lowering samples, cloak/skirt changes from 0–43 to 0–9 and cloak/undersleeve from 128–188 to 96–122, while undersleeve/hand changes from 28–60 to 36–68. These are polygon-pair counts, not visible defect counts, and the individual samples may move in either direction. Some overlaps are intentional garment layers; the sampled range is not a guarantee for all poses. Remaining sleeve/hand and cloak/jacket intersections, underarm deformation, appearance of the green lining, other untested collisions, and natural cloth movement require further inspection and correction. The cache remains unbaked and no app or device validation was performed.

## Cuff clearance study — 2026-11-30

`Draconia_cuff_clearance.blend` is the latest experimental candidate. Its hidden undersleeves are retracted toward the shoulders, with a smooth transition on both sides; the outer cloak and hand meshes are unchanged. The T-pose, rig and experimental unbaked cloth settings remain. The prior `Draconia_underarm_drape.blend` and all earlier files are preserved. The visible cloak-to-hand transition should be reviewed at the intended animation angles and widget scale.

To rebuild this candidate (overwrites only the candidate; back up edits first) and check the edited mesh for severe area loss and flipped polygon normals:

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_cuff_clearance.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_cuff_geometry.py
```

Three separately keyed 40-frame comparisons were run with sequential cloth playback and intersections sampled every five frames: mixed motion, both arms lowering, and forearms/wrists bending. Test scripts accept the scene and an output folder after `--`. For example:

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 2 --python artwork/draconia/scripts/check_wrist_bending.py -- artwork/draconia/Draconia_cuff_clearance.blend /tmp/draconia-cuff-wrist
```

Use `check_sleeve_clearance.py` for mixed motion and `check_arm_lowering.py` for lowering. The saved comparison data are `review/underarm_drape` versus `review/cuff_mixed`, `review/lowering_underarm` versus `review/cuff_lowering`, and `review/wrist_baseline` versus `review/cuff_wrist`. Symmetry and gaze drivers are checked by each test. The edit changed no polygon topology; among the 120 undersleeve polygons, none flipped or fell below one quarter of its previous area. This is a narrow geometric check, not a certification of topology or deformation.

In the tested poses, sampled undersleeve/hand polygon-pair intersections decrease to zero for these three motions, and cloak/undersleeve counts also decrease. This does not prove that all poses are collision-free: mixed-motion sampling still detects cloak/hand intersections, and cloak/jacket, cloak/skirt, and hair/head overlaps remain. Some overlaps are intentional attachment or layered geometry, and polygon-pair counts do not tell how much is visible. This remains an experimental study: review all angles and animation-specific poses, particularly the shortened hidden cuffs, jacket and cloak, then evaluate and bake the cloth for each final animation. No production app integration or device validation was performed.

The cloak/jacket overlaps in the neutral frame are concentrated around the collar and shoulders (centroid bounds in `review/cuff_collar_intersections.json`, generated by `scripts/inspect_collar_intersections.py`). A trial that pushed the collar outward was rejected because it visibly opened the neckline and increased cloak/hair intersections; it is not included in the working scene. The current motion scripts also report hair/cloak and hair/jacket intersections; earlier baseline reports do not include those pairs and should not be treated as comparable for them. Collar, hair and garment overlaps still need careful visual and topology review.

The expanded checks also found hair/cloak intersections increasing during sequential simulation: in the wrist test the working scene reports 179–503 intersecting polygon pairs across the nine sampled frames. Two exploratory pinning variants are preserved in `probes/hair_pin_085` and `probes/hair_pin_095`, with their sampled wrist-test reports and views; `scripts/build_hair_pin_probes.py` reproduces their scenes from the cuff candidate. They lower some measured hair/cloak counts, but both still have hundreds of pairs, and the test does not establish natural hair motion during head movement. They are **not** promoted as fixes or replacements for the working scene. Hair simulation, rest intersections, and head-motion behavior remain to be addressed.

## Slimmer cloak sleeve study — 2026-11-30

In response to the cloak looking bulky, `Draconia_slimmer_cloak.blend` is a separate experimental candidate based on `Draconia_cuff_clearance.blend`. It reduces the sleeve cross-section, adjusts the hidden arm and inner-sleeve shapes to fit, and shifts distal cuff weights toward the forearm so the layers follow the arm more closely. The standing T-pose and earlier scenes are preserved. The body of the cloak is not redesigned. Compare the prior and new front and angled renders in `review/cuff_mixed` and `review/slimmer_mixed` (and the lowering/wrist folders) before choosing a look.

To rebuild the candidate (overwrites only this output; back up edits first) and run the limited topology, face-area, and normal check:

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_slimmer_cloak.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_slimmer_geometry.py
```

The same mixed, arm-lowering, and wrist-bending 40-frame diagnostics were run sequentially on the new scene and saved in `review/slimmer_mixed`, `review/slimmer_lowering`, and `review/slimmer_wrist`. Symmetry, gaze drivers, collision settings, and finite positions were checked. Each script samples nine frames and creates views, not a complete animation validation; use `check_sleeve_clearance.py`, `check_arm_lowering.py`, and `check_wrist_bending.py` with the scene and output folder after `--`. The mesh check detects no flipped faces or faces below a quarter of their prior area in the edited objects; it is not a full topology or deformation audit.

**Physics are not finished.** Cloth remains experimental and unbaked; hair/cloak and collar overlaps remain and the slimmer geometry can change their measured counts. The sample reports count polygon pairs, not visible defects or penetration depths, and cannot establish collision-free motion. The shape is an unapproved study rather than a finished character, and no production animation, app integration, or device test has been completed.

## Hair stability and clearance studies — 2026-11-30

The user asked to continue addressing unfinished physics. A 45-frame head-motion diagnostic exposed severe rear-view hair breakup in the preceding `Draconia_slimmer_cloak.blend`: see `review/hair_turn_baseline/back_030.png` and `review/hair_nod_baseline/back_030.png`. Inspection found that the hair is one closed 274-vertex mesh, while the cloak has non-manifold seams. The prior cloth modifier started with hair and cloak surfaces intersecting. Merely adding collision settings does not fix that geometry.

Two additional **experimental** packed scenes preserve the work:

- `Draconia_hair_stability.blend` increases hair attachment and cloth stiffness, improving some rear views but still showing deformation and intersection during a nod.
- `Draconia_hair_clearance.blend` builds on that scene and shifts the lower back hair away from the cloak. The sampled rear renders retain the silhouette better and show fewer detected overlaps, but the hair follows the head almost rigidly in the turn test. It does **not** establish convincing secondary motion or collision-free physics. The looser simulated variant at `probes/hair_clearance_loose/scene.blend` moves more but visibly folds and develops self-intersections; it is not the recommended working scene.

Rebuild in order (each command overwrites only its named output scene; back up any edits first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_stability.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_clearance.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_clearance_geometry.py
```

For reproducible head-turn and head-nod diagnostics:

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 2 --python artwork/draconia/scripts/check_hair_motion.py -- artwork/draconia/Draconia_hair_clearance.blend /tmp/draconia-hair-turn turn
blender -b --disable-autoexec --python-exit-code 1 --threads 2 --python artwork/draconia/scripts/check_hair_motion.py -- artwork/draconia/Draconia_hair_clearance.blend /tmp/draconia-hair-nod nod
```

The test runs a small head/torso action sequentially and records seven frames across 45 frames. A hidden armature-only hair duplicate provides a reference for simulated vertex displacement. It counts hair/cloak and hair/head polygon pairs and non-adjacent hair self-overlap pairs; the orientation/area checks use the first triangle of each polygon relative to that reference. Displacements are in Blender scene units; physical scale has not been established. Counts are diagnostic and can include intentional layering; they do not measure visibility, penetration depth, or all possible poses. The geometry check found no topology changes, flipped face normals or faces under one-quarter prior area at rest; it is not a complete mesh audit.

In the sampled turn, maximum hair/cloak pair counts were 507 for the previous scene and 78 for clearance; in the nod, 516 and 87. The clearance scene still reports 21 hair/head pairs in these frames and up to two non-adjacent hair self-overlap pairs during the nod. In the turn test its maximum simulated displacement from the armature-only reference is approximately 0.0005 scene units, indicating almost rigid hair. A mixed body-motion check is in `review/hair_clearance_mixed`. Reports and rear/angled renders for each baseline, stability and clearance test are preserved in the `review/hair_turn_*` and `review/hair_nod_*` folders. They do not establish natural follow-through, an exhaustive collision-free range, or a usable final cloth bake.

`probes/hair_clearance_loose` records a less-pinned trial and its head-turn report; `scripts/build_hair_loose_probe.py` rebuilds it. Its visible deformation and self-overlaps make it a rejected experiment. A more suitable approach may require separating the sculpted hair into animatable sections or creating a well-fitted simulation proxy, followed by manual visual and collision review across real animations. **Hair, cloak and skirt physics are not finished**, no final animation cache is baked, and app/device validation remains outstanding.

## Spring-baked hair motion study — 2026-11-30

`Draconia_hair_spring_rig.blend` is an **experimental alternative** to the closed-mesh hair cloth. It starts from the preserved hair-clearance scene, removes cloth from the hair in this copy, and adds three weighted lower-hair bones under the head. A damped angular spring tracks head rotation and bakes the resulting lag into those bones. The cloak and skirt keep their existing experimental cloth modifiers. The rig source is neutral and has no baked motion by itself; the turn and nod demo scenes under `review/hair_spring_turn` and `review/hair_spring_nod` contain the diagnostic actions and baked hair keys. The [rear-view turn preview](review/hair_spring_turn/hair_turn_preview.webp) is a 45-frame diagnostic, not a seamless production loop.

To rebuild the neutral rig (overwrites its named output; back up edits first) and verify the neutral hair, limb symmetry, face drivers, and packed textures:

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_spring_rig.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_spring_rig.py
```

To rebake the turn demo into a **separate** file:

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 2 --python artwork/draconia/scripts/bake_hair_springs.py -- artwork/draconia/review/hair_spring_turn/hair_motion_demo.blend /tmp/draconia-hair-rebaked.blend 1 45
```

For a real animation, use a copy of a scene containing the spring rig and existing head/torso animation, specify its frame range and a different output file, and include a suitable pre-roll so the spring can settle. The bake replaces hair-tip **quaternion rotation keys inside that range**. It preserves quaternion keys outside the range and unrelated animation; it refuses hair-tip Euler or axis-angle rotation keys rather than silently replacing them. A re-bake comparison and a check with extra outside-range and location keys passed. The spring samples head rotation, not translational inertia; it is not real-time and must be baked again after animation changes. It does not solve collisions or guarantee a smooth cyclic loop.

`check_hair_springs.py` generated the turn and nod demo files and seven sampled reports per 45-frame motion; `check_spring_mixed.py` tested a separate 40-frame body/arm action. These checks include the same non-adjacent self-overlap and approximate first-triangle orientation/area diagnostics as the hair-clearance study. In the sampled turn, the spring study had a maximum simulated hair displacement of about 0.025 Blender units from its armature-only reference, compared with about 0.0005 units in the near-rigid clearance study. The sampled turn and nod reported no non-adjacent hair self-overlaps or first-triangle flips, while hair/cloak and hair/head intersections remained. Scene units are not calibrated to physical measurements; sampled pair counts do not prove visible or collision-free motion. The original demo preview used ffmpeg; it was later regenerated with `render_hair_spring_preview.py` and frame-verified Pillow encoding after a transparency ghosting issue was found. All results and comparison views remain in `review/hair_spring_*`.

This is a candidate for visual and animation review, **not finished physics**. The spring has no collision response, the sculpted hair and cloak still overlap, and the test range is limited. The spring should not be treated as a substitute for resolving those intersections, evaluating real animation poses, baking/validating cloak and skirt cloth, or testing the eventual app and device integration. Earlier cloth studies and source files remain intact.

## Hair rest-clearance study — 2026-11-30

`Draconia_hair_rest_clearance.blend` is a separate experimental scene based on the spring rig. It makes a tapered geometric adjustment to the lower rear hair and left fringe where they intersect the cloak at rest. The spring controls and prior scene are preserved; the scene itself is neutral and its spring keys must still be baked for each animation. In the evaluated T-pose, the rest check finds zero hair/cloak polygon pairs and zero non-adjacent hair self-overlap pairs. It still finds 21 hair/head pairs. The 315-face hair mesh keeps its topology; no face normals flipped and none dropped below a quarter of its prior area in the rest check. These are limited diagnostics, not proof of watertightness, visibility, or all-pose clearance.

To rebuild and validate the separate scene (the build overwrites that scene; back up edits first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_rest_clearance.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_rest_clearance.py
```

A head-turn and a nod were generated with the existing spring baker, alongside a separate mixed body-motion check. `review/hair_rest_turn` and `review/hair_rest_nod` include editable baked demos, rear views, and seven-sample shape/self-overlap reports; the turn folder also includes an animated WebP diagnostic. `review/hair_rest_mixed` contains the body-motion results. `compare_hair_motion_frames.py` additionally compared each of the 45 integer frames of each head-motion demo against the previous spring demo and verified matching head transforms. Hair/cloak polygon-pair counts decreased at every tested integer frame: the turn maximum changed from 72 to 48, and the nod maximum from 85 to 33. Counts measure polygon pairs, not penetration depth or visual defects. They remain nonzero in motion, hair/head intersections remain, and untested poses or subframes can behave differently. The spring does not respond to collision; cloak and skirt cloth remain experimental and unbaked. Physics and device/app validation are not finished.

The 21 remaining rest hair/head polygon pairs are concentrated around the forehead and temple; centroid bounds are recorded in `review/hair_rest_clearance_report.json`. Those contacts need visual/topology review: the count alone does not say whether they are a visible problem or an intentional hairline attachment. A sampled collision-guard bake was also investigated and retained in `probes/hair_collision_guard`. The stricter versions suppressed and abruptly changed the motion; a smoother version reduced contact counts in only one of 45 turn-test frames. It remains a rejected research probe, not collision response or a recommended working scene.

## Moving-hair clearance checkpoints — 2026-11-30

Two further editable, experimental scenes are preserved while the moving-pose collision work continues:

- `Draconia_hair_motion_clearance.blend` builds on the rest-clearance spring rig and adjusts a tapered region of lower left rear hair. Its rest check preserves the zero detected hair/cloak and hair self-overlap pairs, rig symmetry and packed textures. Across 45 integer frames against the preceding rest-clearance demos, the detected hair/cloak maximum fell from 48 to 33 in the turn and from 33 to 11 in the nod; each had 18 frames lower, 27 equal and none higher.
- `Draconia_hair_tip_clearance.blend` makes a further small adjustment to the right rear tips. Against the moving-hair scene, the nod comparison improved five frames, matched 40 and worsened none, with the same maximum of 11. The turn improved seven frames, matched 36 and worsened two; its maximum rose from 33 to 35. The mixed-motion sample still has substantial hair/cloak overlap. This checkpoint is **not** a finished or universally better solution.

The scenes are reproducible from their predecessors with `scripts/build_hair_motion_clearance.py` and `scripts/build_hair_tip_clearance.py`; those scripts overwrite only their respective outputs. Their rest checks are `check_hair_motion_clearance.py` and `check_hair_tip_clearance.py`. Baked head-motion demos, sample reports, and integer-frame comparisons are under `review/hair_motion_*` and `review/hair_tip_*`; mixed-motion reports are sampled rather than full-frame comparisons. The scripts do not prove continuous clearance, penetration depth or visual acceptability. Hair/head pairs and moving cloak contacts remain, the spring still has no collision response, and hair, cloak and skirt physics are unfinished. Keep earlier versions when testing further edits.

## Hair pose-clearance checkpoint — 2026-11-30

`Draconia_hair_pose_clearance.blend` is a separate experimental candidate based on the tip-clearance checkpoint. It adjusts a broad right-rear shoulder section and the left fringe with smooth, localized offsets while retaining the spring rig and neutral T-pose. Rest checks report unchanged hair topology, no flipped faces or severe face-area reduction, zero detected hair/cloak and non-adjacent hair self-overlap pairs, and 21 hair/head pairs. Bone symmetry, weights, face drivers and packed textures were also checked.

Rebuild and validate (the build overwrites only its named output; back up edits first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_pose_clearance.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_pose_clearance.py
```

Baked turn and nod demos, a rear-view turn preview, and a mixed-motion demo are in `review/hair_pose_turn`, `review/hair_pose_nod`, and `review/hair_pose_mixed`. Against the tip-clearance demos with matching head motion, the integer-frame comparison found no hair/cloak pairs at any of 45 tested turn frames or 45 tested nod frames; the preceding tip scene peaked at 35 and 11 pairs respectively. A separate sequential half-frame comparison also found no pairs in those turn and nod samples. In the 40-frame combined body/arm test, the peak hair/cloak count fell from 103 to 77 and 23 integer frames improved while 17 were unchanged; the sampled half-frame peak was also 77. The other checked hair/object pair counts did not increase in those comparisons. The earlier mixed demo is retained in `review/hair_tip_mixed/mixed_motion_demo.blend`; `check_spring_mixed.py` now saves future mixed actions as separate demos.

`compare_hair_motion_frames.py` checks every integer frame (optionally accepting an end frame); `compare_hair_subframes.py` checks half-frame samples. Both compare evaluated polygon-pair counts with matching head transforms, not penetration depth or visible quality. Only these motions and sampled times were checked. Hair/head pairs at the hairline and mixed-motion hair/cloak and hair/undersleeve overlaps remain. The spring has no collision response, and cloak/skirt cloth remain experimental and unbaked. This is a reproducible improvement for review, **not finished physics or proof of clearance for all animations**.

## Hair shoulder-corrective checkpoint — 2026-11-30

`Draconia_hair_shoulder_vector.blend` is a separate editable experimental scene based on the pose-clearance checkpoint. A shape key moves a tapered right-rear hair region as the right upper arm rotates forward; a smooth pose driver activates between 0.35 and 0.5 radians of the bone's local X rotation. It leaves the neutral hair coordinates unchanged. The check covers Euler and quaternion rotations, neutral coordinates, packed textures, gaze drivers, and the full corrective's face areas, normals and non-adjacent self-overlaps. The smallest face-area ratio is 0.653, with no detected flipped faces or non-adjacent self-intersections in that check.

Rebuild and validate (the build overwrites its named output; back up edits first):

```sh
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_shoulder_vector.py
blender -b --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_shoulder_vector.py
```

Editable baked demos, renders and whole/half-frame comparisons against the previous pose-clearance scene are in `review/hair_vector_turn`, `review/hair_vector_nod` and `review/hair_vector_mixed`. In the mixed action, hair/cloak polygon-pair peak changed from 77 to 55 in both whole- and half-frame samples; hair/undersleeve peak changed from 36 to zero. No sampled frame worsened for the other checked hair/object pair counts. The turn and nod remain clear of detected hair/cloak pairs in these sampled tests. These are polygon-pair counts, not penetration depth or proof that animation looks correct. A diagnostic mixed-motion WebP can be rebuilt with `scripts/render_hair_mixed_preview.py` from the mixed demo; it is not guaranteed to loop seamlessly.

This corrective is specific to one arm rotation and must be reviewed against real animation. It does not provide collision response. Mixed-motion hair/cloak intersections remain; hair/head contacts still require inspection; cloak and skirt cloth remain experimental and unbaked. Hair spring motion must be rebaked for each animation. Physics and production integration are not finished. The earlier Y-only corrective and its tests are retained under `probes/hair_shoulder_y_only` as a rejected study because it increased contacts in some frames.

## Baked garment motion study — 2026-11-30

`review/garment_baked_mixed/mixed_cloth.blend` is a separate 40-frame diagnostic based on `review/hair_vector_mixed/mixed_motion_demo.blend`. Skirt and then cloak are baked with Blender 4.3.2. The `.blend` and the adjacent `blendcache_mixed_cloth/` directory must be kept together with their names unchanged: the cloth cache is external, not embedded in the `.blend`. The neutral source scene and earlier demos remain unchanged. This diagnostic contains an artificial motion, not a final animation.

To reproduce it in a **new, empty destination** (the script refuses to overwrite an existing output or cache directory):

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/bake_garment_demo.py -- artwork/draconia/review/hair_vector_mixed/mixed_motion_demo.blend /tmp/my-draconia-garment-study/mixed_cloth.blend 1 40
```

`check_garment_bake.py` reopened the stored scene, checked that both 1–40 disk caches are baked, and compared all 40 frames in sequential and shuffled order. It found zero maximum vertex difference for both garments between access orders and between the baked and original sequential playback. A copy of the folder was also checked from a different path. `cache_validation.json` preserves frame-by-frame counts and errors; `inspect_garment_bake.py` produced `geometry_inspection.json`, including sample displacement and self-contact locations. The 40-frame [preview](review/garment_baked_mixed/mixed_cloth_preview.webp) shows the baked diagnostic, not a seamless animation loop. The sample comparison shows motion from the garment simulation, but does not establish that the motion is visually or physically acceptable.

This bake **does not resolve existing collisions**. Across the 40 integer frames, the cloak has 319–352 detected non-adjacent self-overlap pairs, including 330 at the initial frame; sampled locations cluster near sleeves and shoulders. Some may represent intended layers or seams, and pair counts do not establish visible penetration. The mixed test also retains hair/cloak and garment overlaps. Hair remains a separately baked angular spring with no collision response. Further cloak topology and collision review, tests with intended animations, and app/device integration are required before physics can be considered finished.

## Collar relaxation study — 2026-11-30

`Draconia_collar_relax_study.blend` is a separate symmetric experimental scene built from `Draconia_hair_shoulder_vector.blend`. It makes one small, tapered smoothing pass on the center collar/upper cloak, without changing topology, the neutral pose or the earlier scenes. Rest geometry checks report a 330-to-316 decrease in non-adjacent cloak self-overlap pairs, cloak/jacket 90-to-86, and unchanged counts for the other checked garment/body pairs. The minimum face-area ratio is 0.539, no face normals flipped in the check, and mirrored cloak positions agree within 0.000001 scene units. See `review/collar_relax_geometry.json`.

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_collar_relax_study.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_collar_relax_study.py
```

The builder overwrites its named output; back up edits first. A separate mixed-motion demo, renders, 40-frame WebP, and whole/half-frame comparisons with matching torso, head and upper-arm transforms are under `review/collar_relax_mixed`. Compared with the previous scene, cloak self-pair counts decrease at all 40 integer and 39 half frames; the integer-frame peak decreases 352 to 340. Cloak/jacket peak decreases 120 to 105 at integer frames; one integer frame has a higher count. One integer frame also has a higher cloak/skirt count. Other compared pair counts do not increase. The 9-sample lowering and wrist reports are under `review/collar_relax_lowering_*` and `review/collar_relax_wrist_*`: the lowering test has one worse cloak/jacket and one worse cloak/skirt sample, and no checked pair worsens in the wrist samples. These counts are not a measure of visual severity, and other poses can behave differently. `check_arm_lowering.py` and `check_wrist_bending.py` now accept both the original hair-cloth scene and later hair-spring scenes; the latter tests do not bake hair springs.

The separate `review/collar_relax_baked/mixed_cloth.blend` and its adjacent `blendcache_mixed_cloth` folder contain a skirt/cloak bake of that mixed action, not of arbitrary animation. Its 40-frame cache validation reports zero vertex difference against sequential playback and random frame access after reopening. Always move the `.blend` and cache folder together without renaming. The neutral candidate's garment cloth is still unbaked and must be baked anew for each action. A 0.05-strength trial is preserved in `probes/collar_relax_005`; it has some worse tested contact counts. Correction: an earlier note incorrectly said its tie disappeared. Pixel checks of the saved frame-20 renders confirm the tie is present in both.

**Physics and collision cleanup remain incomplete.** Hundreds of non-adjacent cloak self-overlap pairs remain and need topology/visual review; hair/cloak intersections and some cloak/jacket and cloak/skirt overlaps remain. The hair spring has no collision response. The 0.10 candidate retains the tie in the sampled mixed preview, but has not been approved or verified over all motions. Review inside/outside surfaces, the tie, seams and actual animations before production or device integration. For a concise continuation guide, see [the project handoff](../../docs/DRACONIA_HANDOFF.md).

## Center-seam topology investigation — 2026-11-30

The current cloak has 28 edges with four incident faces near its center seam. Four separately preserved [seam topology probes](probes/cloak_seam_topology/README.md) tested splitting those junctions, pinning, post-cloth welding and sewing springs. Splitting without constraints visibly opens the seam; pinning leaves a smaller but visible lining streak; the weld approach constrains the seam and worsens some cloak/skirt contacts; the tested sewing settings still opened the seam and worsened cloak/skirt contacts. Topology changes alter the usual adjacency-based self-overlap count, so those counts are not directly comparable. None of the four probes replaces the current collar study. Their scenes, mixed demos, rear renders, reports and reproducible scripts are preserved for further work. This investigation identifies a likely obstacle to cloth behavior but does not finish collision or physics work.

## Cloak manifold-surface study — 2026-11-30

`Draconia_cloak_manifold_study.blend` is a **separate, unapproved experiment** based on the collar study. The 28 four-face edges join two narrow center strips (54 and 30 faces) to the larger 998-face cloak surface. Removing those strips from this copy leaves a single closed surface: all 1,985 remaining edges have two incident faces, all vertices pass Blender's manifold test, and no two-face edge has inconsistent winding. The original strips and all prior scenes remain in `Draconia_collar_relax_study.blend` and earlier files. This is a topology improvement, not a claim that the remaining surface has no intersections or is suitable for production.

Surviving cloak faces were checked against the source for geometry, per-corner UVs, material indices, winding, smoothing and vertex-group weights. The neutral bone and cloak symmetry, no-wand condition, packed textures, gaze drivers and experimental cloth settings were checked. The rest comparison reports 316 to 296 cloak self-polygon pairs and the same checked cross-object pair counts; removing faces naturally removes their associated pairs, so the count reduction alone does not establish better clearance. See `review/cloak_manifold_geometry.json`.

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_cloak_manifold_study.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_cloak_manifold_study.py
```

The builder overwrites its named output; back up edits first. In the 40-frame mixed-motion whole/half-frame comparisons against the collar study, the cloak/jacket maximum is lower, while cloak/skirt counts are worse at two integer and two half-frame samples. Nine-sample lowering and wrist reports are preserved in `review/cloak_manifold_lowering` and `review/cloak_manifold_wrist`; the lowering comparison has one worse cloak/skirt sample. Refer to `review/cloak_manifold_mixed` for the editable demo, comparison reports and [preview](review/cloak_manifold_mixed/mixed_preview.webp). In separate 45-frame head-turn and nod tests, hair/cloak counts were zero at every tested whole and half frame in the new study; the collar reference peaked at 0 in the turn and 8 at whole frames / 5 at half frames in the nod. Reports and editable demos are in `review/cloak_manifold_{turn,nod}_{before,after}`. The comparison counts include a different number of cloak faces and are not a like-for-like visual severity measure. The user-facing silhouette and all untested motions still need review.

**Known visual regression:** removing the strips exposes a narrow green line along the center back in the saved rear renders, particularly `review/cloak_manifold_mixed/rear_020.png` and `rear_040.png`. Compare the `baseline_rear_*` images in that folder. A separate [surface-deformed facing probe](probes/cloak_manifold_seam_facing/README.md) reduces the line in some views but has problematic deformation and is not adopted. The earlier collar scene remains the working reference until the seam appearance is resolved.

A separate skirt/cloak cache for the 40-frame mixed demo is in `review/cloak_manifold_baked`: move `mixed_cloth.blend` and `blendcache_mixed_cloth/` together without renaming. The recorded check matches both sequential and random frame access to the unbaked sequential action. The neutral scene's cloth remains unbaked; the cache does not establish correct physics for other motions. Hair collision response, cloak/skirt/other garment intersections, visual finishing and app/device integration remain unfinished.

Correction to the earlier 0.05-collar notes: the tie did **not** disappear in the saved frame-20 comparison. The green tie mask in the checked image region contains 595 pixels in both renders, with no green-mask difference; see `probes/collar_relax_005/tie_visibility_correction.json`. The earlier visual conclusion was wrong. This single check does not establish full visual equivalence across all frames.

## Cloak back-seam UV study — 2026-11-30

`Draconia_cloak_seam_uv_study.blend` is a **separate experimental candidate** based on the manifold cloak study. The 16 narrow center-back faces exposed by removal of the previous seam strips sampled green lining texture, causing the line visible from behind. Their UV coordinates now sample a dark portion of the same packed cloak texture; the inner seam also changes from green to dark on those faces. UV islands are scaled to preserve nonzero area and winding. This changes appearance, not geometry or physics. The source manifold and collar scenes, including their original UVs and removed strips, remain intact.

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_cloak_seam_uv_study.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_cloak_seam_uv_study.py
```

The builder overwrites its named output; back up edits first. The neutral validator checks that exactly the intended 16 cloak-face UVs changed, their signed UV areas remain nonzero with preserved winding, and all mesh coordinates, topology, vertex weights, shape-key coordinates, materials, other UVs and bone rest coordinates match the preceding manifold scene. It also checks the closed consistent cloak topology, packed textures, no wand, face drivers and cloth collision settings. See `review/cloak_seam_uv_geometry.json`.

In the saved [rear view](review/cloak_seam_uv_mixed/rear_040.png), the green line visible in the [previous render](review/cloak_manifold_mixed/rear_040.png) is darkened to match the cloak. The saved full-character front frames 1, 20 and 40 and the angled frame 20 are pixel-identical to the manifold study; the rear changes occupy a narrow central strip. The isolated front/underside lining comparison is in `review/cloak_seam_uv_lining`; it confirms that small portions of the inner seam also darken, a visual tradeoff requiring review. Exact sampled image differences are in `review/cloak_seam_uv_mixed/render_comparison.json`; `scripts/compare_cloak_uv_renders.py` regenerates that report with Pillow. These samples do not approve the appearance from every angle or pose.

`review/cloak_seam_uv_mixed` contains an editable 40-frame mixed demo and [preview](review/cloak_seam_uv_mixed/mixed_preview.webp). `scripts/compare_cloak_uv_motion.py` compared evaluated world-space vertices for the cloak, skirt, hair, arms, jacket, undersleeves, legs and tie at all 40 integer frames against the preceding manifold demo; the maximum difference was zero for each mesh. In separate 45-frame turn and nod diagnostics, the hair/cloak pair count also matched the manifold study at every tested whole and half frame, with zero detected pairs; the other checked hair/object pairs did not worsen. Editable demos and comparison reports are in `review/cloak_seam_uv_turn` and `review/cloak_seam_uv_nod`. These checks cover only the sampled actions, not all animation or collisions. A separate skirt/cloak cache is in `review/cloak_seam_uv_baked`; keep its `mixed_cloth.blend` and adjacent `blendcache_mixed_cloth/` directory together without renaming. It matched unbaked sequential playback and random frame access in a 40-frame check. The neutral source remains unbaked and must be baked for each action.

This is an appearance adjustment to an experimental topology study. Some cloak/skirt contacts are worse than in the earlier collar reference; many cloak self-intersections and moving hair/cloak intersections remain. The hair spring still has no collision response, and final physics, visual approval, real-animation tests and Android/device integration remain unfinished.

## Head-aware hair shoulder corrective — 2026-11-30

`Draconia_hair_head_aware.blend` is a separate experimental scene based on the UV/seam candidate. It improves the existing right-shoulder hair corrective for the tested combined arm/head motion. The neutral hair coordinates and the wand-free symmetric rest pose remain unchanged. `Draconia_hair_shoulder_timing.blend` is a retained intermediate: its earlier, stronger correction helped the mixed test but increased some hair/cloak or hair/undersleeve contacts in a wider static-pose grid.

The head-aware version scales the existing `ShoulderClearance.R` shape-key offset by 1.2 and uses the hidden `Hair shoulder corrective driver inputs` helper to blend smoothly between the earlier and stronger corrections. It uses the right upper arm's local X rotation and the head's local Y rotation. The stronger behavior activates over approximately 0.25–0.5 radians of arm X; a head gate blends it back to the previous corrective for head Y at or below -0.2 radians, and an arm gate blends back for arm X at or above 0.8 radians. The four helper custom-property drivers and the shape-key driver are required by this Blender scene. They are pose-specific correctives, **not** dynamic collision response. Driver/shape-key behavior must be explicitly evaluated and baked or supported by any export/runtime pipeline; Android integration is not verified.

Rebuild and validate both scenes (each builder overwrites its named output; back up edits first):

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_shoulder_timing.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_head_aware.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_head_aware.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_head_aware_continuity.py
```

The neutral test checks inactive shape, Euler and quaternion inputs, packed textures, gaze drivers, no wand, and full-corrective hair shape diagnostics: no tested face normal reversals or non-adjacent self-overlaps, with minimum face area 0.601 of neutral. The continuity test samples the driver in arm and head sweeps and when jumping between poses. The action test `check_head_aware_action.py` validates driver dependencies and hair vertex positions after reopening and out-of-order frame changes. These are limited checks, not visual approval or proof of physics.

Against `Draconia_cloak_seam_uv_study.blend`, the separate mixed demo in `review/hair_head_aware_mixed` reduced the maximum detected hair/cloak polygon-pair count from 55 to 4 at both 40 whole frames and 39 half frames. Whole frames: 17 improved and 23 matched; half frames: 16 improved and 23 matched. None worsened for the other checked hair/object pairs. The independent garment comparison checks matching head, torso and upper-arm transforms and found no worsening among its checked garment pairs. Turn and nod demos (`review/hair_head_aware_turn`, `review/hair_head_aware_nod`) retain zero detected hair/cloak pairs in their sampled whole and half frames. Pair counts are not penetration depth or a guarantee of visible clearance. A [mixed-motion preview](review/hair_head_aware_mixed/mixed_preview.webp) and front/rear samples are included for visual review.

A 504-pose **static** arm/head grid with cloak and skirt cloth disabled found 51 poses with fewer hair/cloak pairs and 453 unchanged, and five with fewer hair/undersleeve pairs with 499 unchanged; none of the listed checked hair/object pairs increased. The grid still peaks at **180 hair/cloak pairs**, so the remaining extreme-pose intersections are substantial. Its report and reproducible `compare_shoulder_pose_grid.py` script are saved. For contrast, the simpler timing intermediate increased hair/cloak counts in 6 grid poses and hair/undersleeve counts in 24. These results do not cover arbitrary rotations, translations, simultaneous limb motions, subframe physics or eventual gameplay animations.

A separate 40-frame skirt/cloak bake is in `review/hair_head_aware_baked`. Keep `mixed_cloth.blend` together with the adjacent `blendcache_mixed_cloth/` directory and retain both names. Its cache and hair driver passed sequential, shuffled-frame, reopen and relocated-folder checks. The neutral scene itself remains unbaked, and hair spring motion must be rebaked for each animation. **Physics and collision cleanup remain unfinished:** the head-aware corrective has no collision response, hair/cloak contacts remain even in the mixed test, the static grid still contains large overlaps, the 21 hair/head attachment-area pairs need review, and cloak/skirt intersections and visual/device validation remain outstanding.

## Sampled hair-contact bake and corrected previews — 2026-11-30

`review/hair_contact_checked_mixed/mixed_cloth.blend` is a **separate animation-specific study**, not a replacement neutral model. It adds a keyed `CollisionClearance.R` shape key to the 40-frame head-aware mixed-motion demo while preserving the existing shoulder driver, rig animation and baked garment cache. It selects small values for an additional offset in the existing right-shoulder corrective direction, evaluating the actual hair and garment meshes. This is an offline, sampled corrective search, **not** continuous collision detection, physical collision response, or real-time hair physics. The unbaked neutral scene remains `Draconia_hair_head_aware.blend`.

For the saved mixed action, the new key peaks at 0.02. An independent comparison of 1,249 samples at 1/32-frame intervals found the hair/cloak polygon-pair maximum changed from 4 to zero, with no increased counts for the checked hair/head, undersleeve, arms, jacket, skirt, neck or non-adjacent hair-self pairs. The existing bone matrices and original shoulder-driver values matched; maximum observed hair vertex displacement was about 0.00347 Blender units. Same-pose hair face-normal and area checks found no tested reversals or faces below one quarter of their baseline area. The 21 hair/head attachment-area pairs remain. These are polygon-pair and sampled surface diagnostics, not penetration depth or proof of continuous clearance. See `review/hair_contact_checked_mixed/thirtysecond_comparison.json`.

A much more extreme arm/head test in `probes/hair_contact_stress` shows the limitation: even after the guarded bake, the independent 1/32-frame hair/cloak maximum remains **183 pairs**. Some samples improve, but this single right-shoulder offset cannot resolve the extreme pose. Earlier quarter-, eighth- and sixteenth-frame research versions are preserved under `probes/hair_contact_*_sampling`; each finer test exposed possible regressions between the previous version's samples. A clean 45-frame turn no-op test is retained in `probes/hair_contact_clean_turn`. Do not infer arbitrary-pose clearance or complete physics from the mixed demo.

To reproduce the saved mixed bake, use a **new, non-existing output directory**:

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/bake_hair_contact_correction.py -- artwork/draconia/review/hair_head_aware_baked/mixed_cloth.blend /tmp/new-hair-contact-study 1 40
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_contact_bake.py -- artwork/draconia/review/hair_head_aware_baked/mixed_cloth.blend /tmp/new-hair-contact-study/mixed_cloth.blend /tmp/new-hair-contact-study/contact_bake_report.json /tmp/new-hair-contact-study/data_validation.json
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/compare_hair_contact_samples.py -- artwork/draconia/review/hair_head_aware_baked/mixed_cloth.blend /tmp/new-hair-contact-study/mixed_cloth.blend /tmp/new-hair-contact-study/compare.json 1 40 32
```

For another action, first create the action in a separate copy, bake the hair spring and then bake the cloak/skirt disk caches for its entire range. The contact script requires default adjacent, non-external `blendcache_<blend-name>` files for every frame, rejects shape-key NLA tracks or a preexisting `CollisionClearance.R` path, checks that Hair is not directly in the garment collision collections, and refuses to overwrite an existing output directory. It keeps the input basename, copies the adjacent cache directory into the new output folder, and adds quarter-frame linear keys. Candidate paths are checked at quarter/eighth frames, then backed off when sampled 1/16- or 1/32-frame contacts or same-pose surface diagnostics worsen; a zero-correction fallback is possible. Custom indirect dependencies are not fully detected. Re-bake after changing the animation, geometry or garment caches; keep each output `.blend` with its same-named adjacent cache directory. Reopen and validate it. The saved mixed output passed source hash, existing shape/driver/action, cache-byte, shuffled-frame, reopen and relocation checks.

**Preview correction:** earlier ffmpeg-generated transparent WebPs could retain ghost images from previous frames and show a pose that Blender had already left. The prior nine review previews were regenerated from their saved Blender scenes using a lossless encoder that decodes and checks every frame against the rendered PNG (exact alpha and visible RGB). Their old versions and an example comparison are preserved in `probes/legacy_webp_ghosting`. The current [mixed preview](review/hair_contact_checked_mixed/mixed_preview.webp) is verified; `.webp.validation.json` sidecars contain hashes, and `scripts/verify_webp_frames.py` checks them with Python 3 plus Pillow/libwebp. Use the corrected preview and stills, not old downloaded copies, when reviewing. This corrects presentation only; the underlying hair/garment physics and intersections remain unfinished.

## Experimental stress-action back/down corrective

See [`probes/hair_backdown_stress/README.md`](probes/hair_backdown_stress/README.md) for the separate editable stress scene, cache, preview, reproducible script and independent sampled results. It reduces but does not resolve the extreme hair/cloak collisions and is not runtime physics. The neutral master remains unchanged.
