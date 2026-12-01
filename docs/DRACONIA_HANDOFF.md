# Draconia continuation handoff

This is the starting point for someone continuing the user's 3D Draconia work from the repository without the prior chat. The latest experimental work is on branch `draconia-preserve-physics-study`. Read this file, then the detailed [asset README](../artwork/draconia/README.md). The longer chronological project record is [DRACONIA_COMPANION.md](DRACONIA_COMPANION.md). The rest of this repository is also the Intake Edit Android app; do not assume that this experimental model is integrated into the app.

## User's stated goals and preservation requirements

- Remove the wand from the working model; retain the original supplied source.
- Use a neutral standing **T-pose** with symmetric arms and limbs as the rest position. The original closed wand grip is still present; finger controls have not been added.
- Resolve collisions involving clothing, cloak, skirt, body and hair, and provide appropriate physics. The user specifically said the cloak looked bulky, so preserve/review the slimmer sleeve silhouette.
- Preserve all editable Blender scenes, scripts, textures, tests, previews and notes needed to continue; use this repository and save checkpoints to the branch. Do not overwrite originals or previous studies. Avoid asking the user to reconstruct earlier conversations.
- The user has experienced prior lost work and is understandably frustrated. Report incomplete work candidly; measured improvements are not proof that all collision or physics issues are resolved.

The user-provided archive and original Blender scene are preserved at `artwork/draconia/source/Draconia_Gaze_Smile_Study_original.zip` and `artwork/draconia/source/Draconia_face_controls_original.blend`. Their wand and original pose are intentionally unchanged. Project working scenes are separate and have packed textures.

## Which files to open

- **Current head-aware candidate:** [`Draconia_hair_head_aware.blend`](../artwork/draconia/Draconia_hair_head_aware.blend). It builds on the UV/seam candidate and improves the right-shoulder hair corrective for the mixed-motion test, while preserving the symmetric neutral pose. The hidden `Hair shoulder corrective driver inputs` helper and its four custom-property drivers are required. This is an unapproved pose-specific Blender corrective, not collision-aware physics; it and the hair spring must be supported or baked for export/runtime. The larger static grid still has significant overlaps.
- **Prior UV/seam candidate:** [`Draconia_cloak_seam_uv_study.blend`](../artwork/draconia/Draconia_cloak_seam_uv_study.blend). It inherits the manifold cloak study and remaps 16 center-back UV faces to darken the exposed green line. Small sections of the inner seam also change color; review the lining and actual poses. Geometry and rig match the manifold study and sampled mixed-motion vertices are identical. This is an unapproved, unbaked neutral scene; physics and collision cleanup are unfinished.
- **Earlier collar reference:** [`Draconia_collar_relax_study.blend`](../artwork/draconia/Draconia_collar_relax_study.blend). It preserves the original seam strips, wand-free symmetrical T-pose, slimmer cloak/sleeves, face controls, hair spring rig, right-shoulder hair corrective and experimental cloth. Use it to compare the manifold candidate and a few worse cloak/skirt samples.
- **Previous neutral checkpoint:** [`Draconia_hair_shoulder_vector.blend`](../artwork/draconia/Draconia_hair_shoulder_vector.blend). Keep it for comparison, especially because the latest collar trial worsens a few tested contacts.
- **New topology study, not yet preferred:** [`Draconia_cloak_manifold_study.blend`](../artwork/draconia/Draconia_cloak_manifold_study.blend) removes two narrow center strips and leaves a closed, consistently oriented cloak with no non-manifold vertices, but exposes a green line down the center back. It also worsens some sampled cloak/skirt contacts. Its editable demo, comparisons, and separately baked 40-frame garment cache are in `review/cloak_manifold_mixed` and `review/cloak_manifold_baked`; the cache folder must accompany its `.blend`. The UV candidate above darkens this line in sampled rear views, with a small inside-color tradeoff that needs review. The removed strips remain in the collar reference.
- **Prior UV mixed-motion demo:** [`review/cloak_seam_uv_mixed/mixed_motion_demo.blend`](../artwork/draconia/review/cloak_seam_uv_mixed/mixed_motion_demo.blend). It is a diagnostic action, not the neutral rest file or a final performance. [Preview](../artwork/draconia/review/cloak_seam_uv_mixed/mixed_preview.webp); [rear](../artwork/draconia/review/cloak_seam_uv_mixed/rear_040.png); [lining comparisons](../artwork/draconia/review/cloak_seam_uv_lining/). The earlier collar comparison remains in `review/collar_relax_mixed`.
- **Animation-specific contact-checked mixed demo:** [`review/hair_contact_checked_mixed/mixed_cloth.blend`](../artwork/draconia/review/hair_contact_checked_mixed/mixed_cloth.blend), with [verified preview](../artwork/draconia/review/hair_contact_checked_mixed/mixed_preview.webp). Keep its adjacent `blendcache_mixed_cloth/` directory with it. It adds a keyed, sampled right-shoulder corrective for this 40-frame action; it is not a neutral source or real-time collision response. The 1/32-frame mixed test finds no hair/cloak pairs, but a separate extreme test still reaches 183 pairs. See `probes/hair_contact_stress/` and the asset README.
- **Head-aware mixed-motion source:** [`review/hair_head_aware_mixed/mixed_motion_demo.blend`](../artwork/draconia/review/hair_head_aware_mixed/mixed_motion_demo.blend), with [preview](../artwork/draconia/review/hair_head_aware_mixed/mixed_preview.webp) and tests.
- **Latest baked garment demo:** [`review/hair_head_aware_baked/mixed_cloth.blend`](../artwork/draconia/review/hair_head_aware_baked/mixed_cloth.blend). Its external `blendcache_mixed_cloth/` directory is essential and must remain beside it. The bake covers only this 40-frame diagnostic action.
- **Prior UV baked garment demo:** [`review/cloak_seam_uv_baked/mixed_cloth.blend`](../artwork/draconia/review/cloak_seam_uv_baked/mixed_cloth.blend). Its external `blendcache_mixed_cloth/` directory is essential: copy/download the directory and `.blend` together, keeping both names unchanged. The baked range is only frames 1–40 of this diagnostic action. The earlier `review/garment_baked_mixed/` is a separate preserved comparison.
- **Earlier trial:** `probes/collar_relax_005/` contains a weaker collar adjustment with some contact-count regressions. Correction: a prior claim that its tie disappeared was wrong; pixels in the saved frame-20 renders show the tie in both. Do not treat a lower polygon-pair count as sufficient evidence of visual improvement.
- **Center-seam research:** `probes/cloak_seam_topology/` preserves four rejected split/pin/weld/sew trials, their demos and results. `probes/cloak_manifold_seam_facing/` preserves a Surface Deform overlay that reduced the green seam but deformed poorly. The source has 28 four-face edges at the center seam. Simple splitting opened the seam, and tested constraints introduced other tradeoffs; see the probe README before trying a topology repair. The head-aware scene is the current candidate for review; keep the UV and collar scenes as intact references.

The current head-aware candidate's hair is driven by three weighted tip bones with an angular-lag bake per animation, **not** hair cloth and **not** a collision solver. The `ShoulderClearance.R` shape key uses the right arm and head rotations through the hidden helper; it is a pose-specific corrective and not general collision response. See the asset README for its ranges and dependencies. The neutral scene does not contain a final hair animation bake. For each actual animation, bake hair tip motion separately with `scripts/bake_hair_springs.py`, use a suitable pre-roll and test the result. The original history and limitations are in the asset README.

## What has and has not been checked

The work was done with Blender 4.3.2. A subsequent animation-specific contact bake samples hair/garment mesh pairs, preserves the prior drivers and cache, and backs off if checked 1/32-frame samples worsen; it is not continuous collision detection or runtime physics. The saved mixed action had zero hair/cloak pairs in 1,249 independent samples, but the extreme test still had a maximum of 183 pairs. The cached output requires its adjacent cache folder. The head-aware candidate reduced the mixed-motion hair/cloak peak from 55 to 4 sampled polygon pairs and had no increases among checked pairs in a 504-pose static grid, but that grid still reached 180 pairs and cloth was disabled. See `review/hair_head_aware_*` for full reports; this does not establish general clearance.  The latest neutral geometry check confirms symmetric rest bones and cloak positions, packed textures, the gaze drivers, the absence of the wand, and cloth/self-collision settings. The manifold study preserves those checks and surviving face geometry/UVs/weights. The newer UV candidate darkens its exposed rear seam in the sampled views while changing some inner-seam color. The collar adjustment preserves cloak topology; in that rest check, detected non-adjacent cloak self-pairs fall from 330 to 316 and cloak/jacket pairs from 90 to 86. Counts are BVH surface-polygon pairs, not penetration depth or a count of visible defects; the cloak has layers/seams that also need inspection.

The separate 40-frame mixed motion compares matching head, torso and upper-arm transforms: cloak self-pair counts are lower at all 40 integer and 39 half frames, with the integer peak 352 to 340. Cloak/jacket integer peak changes 120 to 105, but one integer sample worsens; cloak/skirt also worsens at one integer sample. Nine sampled lowering poses include one worse cloak/jacket and one worse cloak/skirt sample; the nine wrist samples have no worse checked pair counts. Hair/cloak contacts remain during mixed motion and hair/head attachment-area pairs remain. Only those diagnostic motions/times and listed object pairs were tested. Reports, screenshots, editable motion demo and comparison scripts are in `artwork/draconia/review/collar_relax_*` and `artwork/draconia/scripts/`.

The separate garment demo has skirt and cloak disk caches for frames 1–40. After reopening, sequential vs shuffled frame access and baked vs unbaked sequential playback matched exactly for the two garments in the recorded check. This validates cache reproducibility for this example, **not** quality of motion or general collision clearance. The candidate was also visually checked in selected frames of the mixed preview; all poses, back/inside surfaces and real animations require review.

**Preview warning:** older ffmpeg transparent WebPs could show ghost frames. Current review previews were regenerated and decoded against source PNG frames; sidecar hashes can be checked with `scripts/verify_webp_frames.py` (Python/Pillow). Prior files are archived in `probes/legacy_webp_ghosting`; old downloads may be misleading.

**Unfinished:** hundreds of detected cloak self-overlap pairs, collar and garment layer contacts, moving hair/cloak intersections, hair/head contact classification, realistic collision-aware hair, final cloak/skirt physics, animation-specific cache bakes and visual review, and Android integration/device testing. Existing spring motion is not real-time physics. A cache on one diagnostic action does not mean the asset has finished physics.

## Latest stress-action experiment

`artwork/draconia/probes/hair_backdown_stress/` contains a separate editable 40-frame stress scene, its adjacent cloth caches, a frame-verified preview, a reproducible sampled back/down hair corrective, and independent reports. At 1,249 sampled times its worst hair/cloak pair count is 157 versus 183 in the original stress scene, with no increases in the checked pairs. The saved caches replay identically in sequential and shuffled access. This is an action-specific keyed shape, not a general collision solver; substantial clipping remains. See that folder's README for limitations, reproduction and the unchanged neutral-master location.

## Rebuild and verify

Run from the repository root. To reproduce the animation-specific contact bake and independent 1/32-frame check, follow the commands in the asset README under “Sampled hair-contact bake and corrected previews.” It requires a new output folder, the original shoulder driver, and complete adjacent garment disk caches; it refuses shape-key NLA tracks, missing cache frames, and overwrites. Do not confuse this sampled bake with a finished runtime solver.

Rebuild the head-aware candidate in order (the builders overwrite their named outputs, so back up edits first):

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_shoulder_timing.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_hair_head_aware.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_hair_head_aware.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_head_aware_continuity.py
```

To rebuild and validate the preceding UV candidate (the build overwrites its named output, so back up edits first):

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_cloak_seam_uv_study.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_cloak_seam_uv_study.py
```

To rebuild and validate the preceding manifold experiment (the build overwrites its named output, so back up edits first):

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_cloak_manifold_study.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_cloak_manifold_study.py
```

The mixed-motion comparison and 45-frame head-turn/nod whole/half-frame reports are under `review/cloak_manifold_*`; the current UV candidate has matching whole/half-frame hair/cloak counts in `review/cloak_seam_uv_turn` and `review/cloak_seam_uv_nod`. The manifold version has no detected hair/cloak pairs at the sampled head-turn/nod times, but still has the rear green line, some worse cloak/skirt samples, and other unfinished collisions.

The following two commands **overwrite** `Draconia_collar_relax_study.blend`; back up any edits first. The validation command reads the prior and new neutral scenes and writes the report.

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/build_collar_relax_study.py
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_collar_relax_study.py
```

Generate an editable mixed-motion demo and compare 40 integer frames and 39 half frames with the preceding checkpoint:

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_spring_mixed.py -- artwork/draconia/Draconia_collar_relax_study.blend /tmp/draconia-mixed
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/compare_garment_motion.py -- artwork/draconia/review/hair_vector_mixed/mixed_motion_demo.blend /tmp/draconia-mixed/mixed_motion_demo.blend /tmp/draconia-mixed/whole.json
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/compare_garment_motion.py -- artwork/draconia/review/hair_vector_mixed/mixed_motion_demo.blend /tmp/draconia-mixed/mixed_motion_demo.blend /tmp/draconia-mixed/half.json half
```

Use a **new** output path to bake; the bake tool refuses to overwrite a scene or cache directory. It saves the skirt first, then the cloak; changing the animation or cloth settings requires a new bake.

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/bake_garment_demo.py -- /tmp/draconia-mixed/mixed_motion_demo.blend /tmp/my-new-bake/mixed_cloth.blend 1 40
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_garment_bake.py -- /tmp/draconia-mixed/mixed_motion_demo.blend /tmp/my-new-bake/mixed_cloth.blend /tmp/my-new-bake/validation.json 40
```

`check_arm_lowering.py` and `check_wrist_bending.py` accept a scene path and output directory after `--`, work with either legacy hair cloth or this spring rig, and sample nine frames with sequential garment simulation. The test animations are diagnostic, and these scripts do not bake hair springs. `compare_garment_motion.py` compares only its listed pairs and requires matching animation transforms. The more extensive context, exact older results and limitations are retained in the asset README.

## Suggested next work

1. Investigate cloak self-intersections in neutral around shoulders, sleeve interiors, collar, lining and seams, distinguishing intended connected/layered surfaces from visible clipping. Review `probes/cloak_seam_topology/README.md` before repeating the four tested center-seam approaches. Examine actual rendered frames and topology, not only pair totals. Avoid broad smoothing: stronger passes flipped or collapsed faces in probes.
2. Develop localized, symmetric geometry/weight or collision-proxy changes in a **new** scene. Compare rest geometry, full mixed motion, half frames, arm lowering and wrist bending against the prior scene; inspect the tie and front, side, rear and inside. Keep candidate and prior files intact, and report regressions.
3. Address remaining hair collisions with real collision-aware behavior or well-tested animation-specific corrective work; review the 21 hair/head attachment pairs before changing the hairline. Validate cloth simulation, cache portability, warm-up and chosen real motions. Do not describe any of this as finished until verified.
4. Keep the handoff and asset README current with the actual best candidate, how to reproduce it, tests and unresolved issues. Commit and push the editable files, external cache directories when used, scripts, reports and previews to the project branch so another person can recover the work.
