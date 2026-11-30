# Rejected hair collision-guard probe

This is **not** the working rig or a completed collision solver. The probe samples 27 combinations of the three spring-bone rotations at each integer frame, compares hair against eight body/clothing objects and non-adjacent self-overlaps, then chooses a smooth candidate path. It does not model penetration depth or subframe/continuous collisions. Pre-existing contacts are allowed. The separate check verifies the stored result against the unguarded turn demo; it does not certify arbitrary animations or geometry.

`candidate.blend` and `report.json` are the probe output for frames 1–45 of `review/hair_rest_turn/hair_motion_demo.blend`; `independent_check.json` is its separate verification. The check found no increases in measured pair counts for the checked objects relative to the unrestricted spring at those integer frames, and the unrelated body animation matched. However, the optimization only reduced measured contacts in **one of 45 frames**, retained all existing rest contacts, and showed larger changes in angular acceleration while damping some hair motion. Pair counts do not prove visible quality or penetration depth. Earlier stricter variants suppressed much of the motion and produced abrupt changes in the control curves. The guard is therefore retained for research, not recommended as a fix.

The scripts are preserved to reproduce or improve the experiment; Blender 4.3.2 is required. Input, output and report must be different paths, and the input needs the spring rig and a head animation. The bake overwrites hair-tip quaternion keys in the selected range in the output copy. It refuses selected obvious hair-dependent collider configurations, but does not detect every possible custom dependency. It can be expensive because it evaluates many candidates per frame.

```sh
blender -b --disable-autoexec --python-exit-code 1 --threads 2 --python artwork/draconia/probes/hair_collision_guard/bake_guarded_hair_springs.py -- artwork/draconia/review/hair_rest_turn/hair_motion_demo.blend /tmp/draconia-guard-probe.blend /tmp/draconia-guard-probe.json 1 45
```

Do not treat this sampled heuristic as real-time collision response or as evidence that the user-requested physics are complete.
