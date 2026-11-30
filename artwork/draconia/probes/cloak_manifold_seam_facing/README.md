# Surface-deformed seam facing probe

This is an **unapproved/rejected test**, not the current working model. The 84 faces removed by the manifold-cloak study were placed in a separate object and bound with Surface Deform to the remaining cloak surface after a Triangulate modifier. The separate facing reduces the green center line in selected rear renders but does not remove it entirely.

In the 40-frame mixed motion, `motion_report.json` shows up to 10 detected non-adjacent self-overlap pairs on the facing, a minimum face-area ratio of about 0.112 relative to frame 1, and one face whose normal rotates more than 90 degrees relative to the initial normal. That is a deformation warning, not by itself proof of a geometric normal inversion. More importantly, this thin facing is not a collision-aware simulation surface and has not been checked against all garments or motions. It is retained for review rather than adopted.

The directory contains the editable probe scene, mixed demo, front/rear sample renders, animation report, and scripts. Run Blender 4.3.2 from the repository root:

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/probes/cloak_manifold_seam_facing/build_probe.py -- /tmp/new-facing-study/scene.blend
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_spring_mixed.py -- /tmp/new-facing-study/scene.blend /tmp/new-facing-study/mixed
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/probes/cloak_manifold_seam_facing/check_motion.py -- /tmp/new-facing-study/mixed/mixed_motion_demo.blend /tmp/new-facing-study/report.json
```

The builder refuses to overwrite the output. The Surface Deform bind uses a triangulated evaluated target because Blender rejected the target's concave polygons without it. The study does not establish final garment clearance or physics.
