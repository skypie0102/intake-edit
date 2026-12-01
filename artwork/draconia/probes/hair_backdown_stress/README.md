# Experimental back/down correction for the stress action

This is a separate animation-specific experiment, not the neutral master. Open `stress.blend` with `blendcache_stress/` kept alongside it. The 40-frame `stress_preview.webp` is a diagnostic rendered from this saved file; its validation sidecar checks decoded frame integrity. The model, original pose drivers, and cloth caches are preserved in the copied scene. `BackDownClearance.R` is a new keyed hair shape, not collision-aware runtime physics.

The input is `../hair_contact_stress/input_baked/stress.blend` and its adjacent cache. The additional shape uses a tapered mask in start-pose world coordinates and displaces selected vertices by up to (0, 0.08, -0.08) scene units. This mask and direction were chosen for this particular stress action and scene: they are not a general solution and should not be assumed valid for another object transform or animation. The sampled search checks hair against cloak, head, sleeves, arms, jacket, skirt, neck, and nonadjacent hair faces, then backs off where subframe samples worsen or face quality fails. It requires baked garment caches and refuses to overwrite the input. The first and last correction values are zero. The mask can visibly change the hairstyle, so inspect the actual action from all directions.

`independent_32.json` compares the source and the reopened saved output at 1,249 times, 1/32 frame apart. Hair/cloak face-pair maximum fell from 183 to 157; 515 samples improved and none worsened. Sleeve pairs improved at 228 samples; the other checked pair counts had no increases. Maximum hair vertex displacement was 0.11314 units. No sampled face reversed or fell below one-quarter of its same-pose baseline area (minimum ratio 0.7118). These are triangle/polygon pair counts, not penetration depths or continuous collision detection. Many intersections remain; untested objects, times, poses, simulations, and views may behave differently. The report also confirms unchanged evaluated bone matrices and original shoulder driver at the sampled times.

`cache_check.json` compares copied baked cloth to the original **baked** input (despite its generic `unbaked_sequential_vs_baked` field name) and checks shuffled playback after reopening: maximum cloak and skirt vertex difference is zero in both tests. It does not prove collision quality. `backdown_bake_report.json` records the search, rejected intervals and selected keyframes. The unchanged neutral candidate remains `../../Draconia_hair_head_aware.blend`.

To reproduce without overwriting the existing experiment, from the repository root:

```sh
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/bake_hair_backdown_correction.py -- artwork/draconia/probes/hair_contact_stress/input_baked/stress.blend /tmp/draconia-backdown-new 1 40
blender -b --threads 2 --disable-autoexec --python-exit-code 1 --python artwork/draconia/scripts/compare_hair_contact_samples.py -- artwork/draconia/probes/hair_contact_stress/input_baked/stress.blend /tmp/draconia-backdown-new/stress.blend /tmp/draconia-backdown-new/independent_32.json 1 40 32
python3 artwork/draconia/scripts/verify_webp_frames.py artwork/draconia/probes/hair_backdown_stress/stress_preview.webp
```

Cloth collision, hair collision-aware physics, and final motion/visual review remain unfinished.
