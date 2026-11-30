# Cloak center-seam topology probes

These are **rejected research probes**, not replacements for `Draconia_collar_relax_study.blend`. The source cloak has 28 edges shared by four faces, all near the center seam. Splitting those edges produces 112 boundary edges and duplicates 30 original vertices (82 additional vertex copies). The split preserves face corners, UVs, material assignment and non-pin vertex-group weights at rest. It removes the four-face edges from the cloth input, but creates open boundaries; it does not by itself solve collisions.

Each subfolder contains an editable neutral scene, a mixed-action Blender demo, whole-frame pair comparison against `review/collar_relax_mixed/mixed_motion_demo.blend`, and rear screenshots at frames 20 and 40. Common baseline screenshots are alongside this README. The original neutral and demo scenes were not changed.

- `split`: unpinned seam opened visibly. The largest separation of copies of one original vertex reached **0.2914 scene units** over the 40 integer frames.
- `pin`: setting all duplicate seam vertices to full `Physics pin` reduced the maximum separation to **0.00763**, but a green lining streak remained visible in the rear render. It constrains motion along the seam. Cloak/skirt pair counts increased in 7 of 40 whole frames relative to the source.
- `pin_weld`: pinning followed by 30 separate group-restricted Weld modifiers closes the rendered/evaluated seam in sampled views; welding happens **after** cloth simulation and reconnects geometry at the output, so it does not turn the simulated seam into a physically sewn continuous surface. Cloak/skirt pair counts increased in 7 of 40 frames. This is a display/geometry workaround with a stiffness tradeoff, not an accepted repair.
- `sew`: 82 loose sewing edges and cloth sewing springs (maximum force 100) yielded a maximum separation of **0.0491** and a visible rear seam opening. Cloak/skirt counts increased in 30 of 40 whole frames, with the maximum 9 to 12. The result is specific to these settings; it does not establish that every sewing approach will fail.

`seam_report.json` in split, pin and sew records the 40-frame vertex-copy gaps and geometry preservation checks. `comparison.json` reports other object-pair hits. Treat self-overlap totals between source and split variants with particular caution: splitting duplicates shared vertex IDs, so the usual exclusion of adjacent faces changes and totals are **not directly comparable**. Even with pin/weld, check whether welds merge in each pose. Counts do not measure penetration depth or prove visual defects. Scene units are not calibrated. All tests use one artificial action; no final bake, arbitrary-pose clearance, or Android/device validation is implied.

To rebuild a probe to a **new** filename (the builder refuses to overwrite) and reproduce its 40-frame mixed demo, for example:

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/probes/cloak_seam_topology/build_probe.py -- artwork/draconia/Draconia_collar_relax_study.blend /tmp/new-seam-probe/scene.blend sew
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/check_spring_mixed.py -- /tmp/new-seam-probe/scene.blend /tmp/new-seam-probe/mixed
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/probes/cloak_seam_topology/inspect_probe.py -- artwork/draconia/Draconia_collar_relax_study.blend /tmp/new-seam-probe/scene.blend /tmp/new-seam-probe/seam_report.json /tmp/new-seam-probe/mixed/mixed_motion_demo.blend
```

The builder also accepts `split`, `pin`, and `pin_weld`. The inspection script measures gaps on the un-welded split-index demos only; omit its fourth argument for the welded variant. The saved probes were checked against freshly rebuilt data for vertices, edges, polygon order, UVs, weights, modifiers and sewing settings. Additional motion, cloth settings, texture and visual checks are required before adopting any topology approach.
