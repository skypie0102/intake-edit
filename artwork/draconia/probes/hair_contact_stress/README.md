# Hair contact-bake extreme-motion test

This is a diagnostic stress test, not a finished or approved animation. `build_stress_action.py` builds a separate motion from the head-aware neutral scene: right upper arm local X rises to 1.0 radians and head local Y reaches -0.45 radians at frame 20, then both return. The hair spring is baked for frames 1–40. `stress_action_unbaked.blend` preserves the action before garment caching; `input_baked/` contains the same action with skirt/cloak caches.

- `eighth_output/` is an earlier bake that guarded samples through 1/8 frame. Its independent 1/16 check found some worse hair/cloak and hair/sleeve counts. It is research evidence, not the current safe workflow.
- `guarded_output/` is a later 1/16-guarded bake. Its independent 1/32 check still found four samples with worse hair/cloak counts and one with worse hair/sleeve counts. It is research evidence.
- `checked_output/` is the current workflow with local backoff and a 1/32-frame guard. An independent 1/32 comparison found no checked pair-count regressions in 1,249 samples, but its hair/cloak maximum is still **183 pairs**, unchanged from the baseline maximum. The solver improved some samples and could not solve this extreme motion. Face-area and same-pose normal diagnostics found no tested regressions, and data/cache preservation was checked. These are discrete tests; there is no guarantee between samples, no penetration-depth measurement, and no proof of acceptable visible deformation.

Each cached folder must retain its `.blend` and its adjacent `blendcache_stress/` directory together, with names unchanged. The contact bake copies rather than overwrites its source. To reproduce from the repository root, using **new paths**:

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/probes/hair_contact_stress/build_stress_action.py -- /tmp/new-stress/action.blend
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/bake_garment_demo.py -- /tmp/new-stress/action.blend /tmp/new-stress-input/stress.blend 1 40
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/bake_hair_contact_correction.py -- /tmp/new-stress-input/stress.blend /tmp/new-stress-output 1 40
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/compare_hair_contact_samples.py -- /tmp/new-stress-input/stress.blend /tmp/new-stress-output/stress.blend /tmp/new-stress-output/compare.json 1 40 32
```

The bake is an animation-specific, scalar shape-key search over one existing shoulder correction. It cannot move hair in an arbitrary collision-avoidance direction and is not continuous or real-time physics. Check real motions, skinning, timing, surfaces and every relevant collider before accepting any output.
