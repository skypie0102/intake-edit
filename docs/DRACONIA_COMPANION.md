# Draconia companion — design and work record

Updated 2026-11-13. This is the active design reference; [ROADMAP.md](../ROADMAP.md) is the task tracker.

## Character and acting

Draconia is a fan-created female interpretation of Draco Malfoy; different creators tell different stories rather than sharing one canon. The [fan guide](https://malfoid.me/guide) describes this variety, while [Know Your Meme's overview](https://trending.knowyourmeme.com/editorials/guides/what-is-the-malfoid-meme-the-viral-female-draco-malfoy-fan-art-trend-explained) documents the fan-art trend. Draco's rivalry and pride inform the direction ([official character profile](https://www.harrypotter.com/fact-file/characters-and-pets/draco-malfoy)). This design interprets her as poised, proud, expressive and quick to hide affection or embarrassment; it does not claim a single canonical Draconia personality.

- **New:** absorbed in reading, notices the viewer, briefly surprised, collects herself, offers a restrained greeting and returns to reading.
- **Waiting:** composed, curious reading and occasional impatient glances or a small haughty look.
- **Happy:** visible delighted surprise and a fleeting warm smile; she recovers her proud composure. Energy can rise without frantic motion.
- **Hungry:** slower, tired and irritable; distracted by food, not inexplicably smiling.
- **Sad:** subdued and less guarded; a quiet glance away or comfort from her book, with tears used sparingly.

Mundane actions are shared across moods but timed and acted differently. Prefer specific poses, meaningful pauses, expressive face and controlled follow-through to constant body swaying. Symbols should appear only when relevant. Avoid depicting character interpretations as approved finished animation.

## Source and observed model

The user supplied the [Sketchfab FBX](https://sketchfab.com/3d-models/malfoid-chibi-draco-malfoy-25dce601e17945a89fac8381fab5f7cc), **Malfoid Chibi (Draco Malfoy)** by **0x00001337**, with six texture images. The user's download screen states Creative Commons Attribution and commercial use; confirm the exact license version and attribution obligations before redistribution. Rights in the underlying character/franchise are a separate consideration.

Blender inspection found separate mesh objects and UVs, but no armature, animation actions, or shape keys. Its original pose is asymmetrical; the coarse facial geometry and fixed arm position limit expression and book handling. Textures needed manual reconnection. [Textured static preview](https://chatgpt.com/library?file_id=libfile_a946878ce15481919152116b417d171f&account_id=personal) includes a packed Blender scene. This is not an approved rig.

The [exploratory motion study](https://chatgpt.com/library?file_id=libfile_11436cc12e0c819189cf6f2bdc666d7b&account_id=personal) contains 24-frame reading and happy-labelled head-movement tests and the script used to generate them. They are **unapproved diagnostics**, not completed acting: the book floats with its pages facing the viewer, the hands do not hold it, there is no independently animated face, gaze or blink, and the happy test does not actually express happiness. The script depends on temporary paths and is not a portable production pipeline. No companion replacement has been shipped.

## Preservation and visual gates

Keep the existing Book Spirit in production while preparing and reviewing the alternative. Preserve the 2×2 transparent, borderless, text-free widget, full sequences, tapping to a chapter, five moods, daily feeding after successful QA tag/commit, project/branch separation, token gate, level counts and offline behavior.

Before production: demonstrate a coherent book grip, convincing face and gaze, a reading and a happy reaction, clean motion transitions, and 160px readability. Seek visual feedback on the two pilot performances before creating the entire animation set. Then validate the approved frames in the app and actual Android launchers, including state changes, restart, performance and update compatibility. The previous illustration-based artwork and raster experiments are historical references, not the active 3D rig or proof of approval.

## Head-control and topology pilot — 2026-11-13

The [feasibility and head pilot](https://chatgpt.com/library?file_id=libfile_7b404028f5b881919bce733ca8db10d0&account_id=personal) records original source hashes, mesh connected-component diagnostics, repeatable camera/lighting renders at full and 160px sizes, and a Blender scene with a single head bone. Three static poses were rendered and visually inspected; face, eyes and hair follow the head, but the whole hair mesh moves rigidly. This does not establish acceptable deformation or hair clearance over a full range. Neither arm/hand posing, eye movement, blink, expression, reading nor happy action is implemented. Flat and smooth shading remain faceted; neither is an approved final style. The separate left/right arm and sleeve-hand islands give a starting point for a real arm rig; hair and cloak require further articulation/deformation evaluation. No app integration or device test was performed.

## Appearance restoration — 2026-11-13

The user supplied a Sketchfab viewer screenshot as the appearance reference. The prior lit Blender preview exaggerated polygon shading on the face and dulled the original colors. A revised experimental scene connects each original texture to an unlit emission shader, with Standard color management and transparent output; original model geometry and image textures are unchanged. The visual result is closer to the screenshot, but exact original Sketchfab viewer settings are unknown, and no user approval is implied. [Editable scene and comparison renders](https://chatgpt.com/library?file_id=libfile_a9ca408cffbc8191b0d201d1f40f5e67&account_id=personal).

The preview branch pack revision `2026-11-13-appearance-2` contains a static close-up and a full-body head-control test with the revised materials. These replace the old floating-book/head-motion studies in the downloaded pack; they are not reading or happy performances. Refresh in the existing Draconia preview app. The APK's initial bundled fallback still contains the earlier studies until a network update succeeds. Not tested on a physical device. Preview branch and assets remain separate from production.

## Experimental body and cloak rig — 2026-11-13

A first body armature and preliminary weights were added for the head, torso, arms, hands and legs. The original model's head tilt and bent, lifted leg are built into its asymmetric mesh. In the [cloak rig study](https://chatgpt.com/library?file_id=libfile_9c044aa9fffc8191b98f36bd2c64fd18&account_id=personal), the head and hair have been rotated toward level and the lifted leg partially reshaped toward standing; the arms, wand and foot remain asymmetric, so this is not a fully neutral pose. The corrected appearance materials remain in use.

The cloak is one connected mesh. Experimental weights blend sleeve areas with the arm bones and the rest of the robe with torso and hips. Modest movement is visible in preview, but wide poses show deformation, gaps and clipping. Further manual skin weighting and possibly topology changes are required; hair remains rigid, and facial and finger controls are still absent. Neither reading nor happy animations are complete. The preview branch revision `2026-11-13-cloak-straight-pose-test-1` supplies a still and two modest sleeve tests. This is separate from production and has not been tested on a physical device.

## Standing pose and cloak-weight study — 2026-11-13

The source leg was visibly positioned behind the other. In the [standing and cloak study](https://chatgpt.com/library?file_id=libfile_4d2115a0abe08191964dbbdfe525c911&account_id=personal), the bent leg mesh island was replaced by a mirrored copy of the straighter leg, aligning both feet in height and depth; the original model remains preserved separately. The head remains level. The wand-holding arm keeps its original raised pose, so this is not a symmetrical arms-down or T-pose. Front and three-quarter renders were inspected.

Cloak skin weights were smoothed locally across the upper mesh; 24-frame tests show small arm motions, but wide and forward motions still cause visible gaps, stretching and clipping. Manual weight painting and possibly mesh corrections remain needed. Preview branch revision `2026-11-13-standing-cloak-study-2` contains front and angled stills and separate sleeve motion tests. No final performance or physical-device validation is claimed.

## Wand attachment correction — 2026-11-13

The wand had been inadvertently weighted to the torso and stayed behind when the hand moved. In the [wand attachment study](https://chatgpt.com/library?file_id=libfile_2d90539257f08191aba049a17b577c42&account_id=personal), the wand and the existing rigid hand island are bound to the same hand bone; the original grip position is preserved. Relative position was checked across shoulder, elbow, wrist and combined poses, and a 24-frame test was rendered. Preview pack revision `2026-11-13-wand-attached-test-1` includes the new test. This does not add finger controls or fix the previously noted cloak deformations; the rig remains experimental and no physical device test is claimed.

## Secondary-motion physics prototype — 2026-11-13

The [physics prototype](https://chatgpt.com/library?file_id=libfile_7093aa743b8081918f6e71a6bbacc00a&account_id=personal) adds experimental pinned cloth modifiers to the cloak, hair and skirt after their existing armature modifiers, with trial collision modifiers on body objects. A gentle keyed head and torso motion drives the test. A 19-frame segment after warm-up is sampled and reversed into a 36-frame diagnostic loop. The reversal makes a loop, but is not a physically continuous production simulation; a future animation needs a settled or cyclic bake. Preview pack revision `2026-11-13-secondary-physics-prototype-1` adds the diagnostic while retaining prior previews.

The hair remains a single stiff mesh and motion is barely visible at widget size. No cloth self-collision or independent hair strand controls are configured. The existing wide/forward-arm cloak gaps and stretching were not fixed by adding physics. Collision is experimental and needs careful testing across poses and viewing angles; small frame samples are not proof that intersections are absent. The .blend needs sequential playback or baking to rebuild its simulation cache. No finished performance, production integration or physical-device test is claimed.

## Refined cloak and sleeve weights — 2026-11-13

The [refined cloak rig](https://chatgpt.com/library?file_id=libfile_815ff4d63fc08191be7457bafdee454c&account_id=personal) rebuilds the cloak's arm influences using interpolated under-sleeve weights and smooths transitions into torso and hips. The undersleeves were then matched to the cloak surface to reduce previously visible poke-through. Seven rest, shoulder, and elbow poses were rendered from front, three-quarter and rear; three additional 24-frame diagnostic loops exercise the wand arm, other arm side lift, and forward movement. Skin weights are normalized and the existing wand-to-hand relationship was checked numerically across shoulder, elbow and wrist poses. The earlier large visible gaps are reduced in these tested poses, but minor poke-through and deformation can remain, and this does not establish correctness for all possible poses or production animations.

Preview revision `2026-11-13-cloak-rig-refined-1` adds the updated sleeve tests. Its physics clip is explicitly labeled as based on the previous rig: the physics setup has not been ported or checked with the new weights. Hair, facial, gaze, blink and finger controls remain incomplete, and neither final performances nor physical-device tests are complete.

## Continuous elbow and cuff tests — 2026-11-13

The [elbow and cuff study](https://chatgpt.com/library?file_id=libfile_73cae2bbcb1c8191845a761fc873ad91&account_id=personal) adjusts the cloak weights around both cuffs toward their forearm bones, smooths the transitions, and remaps the under-sleeve weights. Static stress tests on the preceding rig used front, both three-quarter views and rear. The revised rig was rendered in four continuous 24-frame loops, front and angled views for each arm, with +/-45 degrees on the wand-side forearm and +/-50 on the other plus a shoulder lift during one half of the cycle, relative to the original asymmetric pose. These are local-axis stress tests, not an anatomical full-range or production animation validation.

Simple nearest-hand proximity comparisons improved in the sampled poses, but are not collision tests. Visual review still shows the non-wand sleeve/cuff stretching at stronger bends and shoulder lifts; the posed source mesh and cuff shape need more work. Do not claim clipping is fully resolved. The revised armature and textures are packed in the study file; cloth physics remains based on a previous rig. Preview revision `2026-11-13-elbow-cuff-test-1` supplies the four elbow tests. No device testing is claimed.

## Sleeve corrective smoothing — 2026-11-13

The [sleeve correction study](https://chatgpt.com/library?file_id=libfile_be51803ed0788191a7529e22f5a7cfaa&account_id=personal) adds a mild corrective smoothing modifier to arm-weighted areas of the cloak and undersleeves, after the armature. It retains the preceding elbow/cuff weights, standing pose and wand attachment. Three smoothing strengths were compared in four sampled stress poses. For the non-wand arm outstretched test, the selected mild setting reduced the 95th-percentile area ratio of 715 sleeve-influenced polygons from 1.463 to 1.374 and the count with more than twice their rest area from seven to zero. The mild version also had zero above-2x polygons in the other three sampled poses; stronger settings caused some new high ratios. Polygon area is a narrow diagnostic, not proof of no clipping or natural appearance.

Four 24-frame elbow and shoulder loops were re-rendered from the front and angled cameras; the preview pack revision `2026-11-13-elbow-smoothing-test-1` replaces the earlier elbow tests. Visual differences are subtle, and the cloak can still deform during larger motion. Real gestures, other views and collisions need individual review. The old physics preview is still from an older rig, and facial, gaze and finger controls remain unfinished; there is no finished character animation or physical device test.

## Gaze and smile controls — 2026-11-13

The [gaze and smile study](https://chatgpt.com/library?file_id=libfile_f97c6230fb488191ab3079ae921c32f1&account_id=personal) builds on the sleeve-correction rig. Driven shape keys move both eyes' iris, pupil and highlight assemblies horizontally and vertically, raise the eyebrow mesh, and bend the mouth into a modest smile. Controls are experimental; front and angled poses, including a small head tilt, were rendered and control drivers were checked. Preview revision `2026-11-13-gaze-smile-test-1` adds two 32-frame tests at close-up and widget scale, preserving elbow tests. The prior physics clip was removed from the remote pack to fit the new previews and remains available in the earlier physics prototype archive.

The source eye whites are part of the head texture. Two attempted masking-based blinks produced visible mismatched edges and were discarded; the .blend contains no blink. Facial shapes remain limited; no eyelid, sad/angry expression, complete mouth, finger or independent hair controls have been finished. The older physics prototype has not been adapted, and cloak deformation requires animation-specific testing. Full character rigging and final performances remain unfinished; no device testing is claimed.

## Preserved source and renewed physics study — 2026-11-29

The user-supplied gaze/smile archive, original packed scene, new editable wand-free working scene, build and diagnostic scripts, and test renders are preserved under [artwork/draconia](../artwork/draconia/README.md). Experimental skirt, cloak and hair cloth and body/garment collision were added on the newer facial-control rig. The 40-frame diagnostic finds remaining intersections, including cloak/sleeve and cloak/skirt overlaps; collisions are not resolved and the new physics is not production-ready. The original scene and the shipping Book Spirit remain unchanged. See the study README for reproducibility, measured limitations and next steps.

## Symmetric standing T-pose study — 2026-11-29

A separate packed Blender candidate with horizontal arms in the armature rest pose, mirrored arm bones and symmetric arm/sleeve/cloak geometry is preserved in [artwork/draconia](../artwork/draconia/README.md). The previous source and physics studies remain intact. The test verifies symmetry and sampled motion, but cloak/sleeve intersections and stretched underarm cloak geometry remain unresolved; cloth remains experimental. No completed production rig, new performance or app integration is claimed.

## Undersleeve clearance study — 2026-11-30

A new packed [sleeve-clearance candidate](../artwork/draconia/README.md) retains the T-pose and tapers the hidden undersleeves inward. In nine sampled frames of a test motion, measured cloak/undersleeve polygon-pair overlaps decrease compared with the preserved T-pose source, while undersleeve/hand counts remain similar and a few individual samples increase. The cloak still stretches and other intersections remain. Saved baseline and candidate reports and renders document the test; the rig and cloth simulation are not finished.

## Underarm drape study — 2026-11-30

A further [underarm drape candidate](../artwork/draconia/README.md) narrows the stretched cloak panels and adjusts the hidden undersleeves, with the earlier scenes retained. Compared with the sleeve-clearance scene, two sampled motion diagnostics show fewer cloak/undersleeve and, in the arm-lowering test, cloak/skirt polygon overlaps. Some sleeve/hand overlaps increase. The cloak and collision setup remain experimental; saved comparison reports and renders do not establish production readiness.

## Cuff clearance study — 2026-11-30

A new [cuff-clearance candidate](../artwork/draconia/README.md) retracts the hidden undersleeves while preserving the previous underarm study. Three sampled 40-frame motion tests (including wrist bending) report no undersleeve/hand polygon crossings at sampled frames and substantially fewer cloak/undersleeve crossings; other overlaps persist, and this is not proof of collision-free animation. Symmetry, gaze drivers and a limited face-area/normal check passed. Comparison renders, reports and scripts are saved with the packed scene; physics and the complete rig are still experimental.

The neutral cloak/jacket overlap is concentrated at the collar and shoulders. An outward collar trial reduced its polygon-pair count but visibly opened the neckline and increased hair/cloak overlaps, so it was rejected. Current motion checks additionally report hair/cloak and hair/jacket pairs; earlier baseline reports did not include them. Those contact regions remain unresolved.

The expanded motion diagnostics revealed substantial hair/cloak polygon overlaps during simulation. Two hair-pinning probes and their sampled reports are preserved, but neither is adopted as a fix: overlap remains and head-motion behavior needs testing.

## Slimmer cloak sleeve study — 2026-11-30

A separate packed [slimmer cloak candidate](../artwork/draconia/README.md) reduces the sleeve cross-section and adjusts the inner layers and forearm weights. Its comparison renders, 40-frame sampled diagnostics, geometry checks, and build script are preserved; the cuff-clearance scene remains intact. Physics is not finished: cloth is unbaked and hair/cloak and collar overlaps remain, and the appearance has not been approved.

## Hair stability and clearance studies — 2026-11-30

Head-turn and nod tests revealed that the prior closed-mesh hair cloth visibly breaks apart from the rear. Separate packed [stability and clearance scenes](../artwork/draconia/README.md), reproducible tests, baseline renders and a rejected looser probe are saved. Stronger hair attachment plus moving the lower rear hair back reduced sampled hair/cloak overlaps and preserved the silhouette better, but the clearance hair has almost no independent movement in the turn test and nonzero hair/cloak, hair/head and nod self-overlaps remain. This is an experimental stability tradeoff, not finished hair physics or a final bake.

## Spring-baked hair motion study — 2026-11-30

A separate [spring-baked hair candidate](../artwork/draconia/README.md) replaces cloth on the copied hair mesh with three weighted bones and a reproducible damped angular-lag bake. Turn and nod demos, a rear-view animated preview, tests and scripts are preserved. The sampled motion shows more follow-through than the near-rigid clearance study without the earlier visible breakup, but hair/cloak and hair/head overlaps remain and the spring has no collision response. It requires rebaking per animation and does not complete cloth physics or production validation. Prior scenes are unchanged.

## Hair rest-clearance study — 2026-11-30

A separate [hair rest-clearance scene](../artwork/draconia/README.md) adjusts the lower rear hair and left fringe. Its rest-pose check finds no hair/cloak polygon pairs, and two 45-frame head-motion comparisons report fewer such pairs at every sampled integer frame than the prior spring demo. Moving-pose and hair/head overlaps remain, and the spring has no collision response. The earlier spring rig, editable demos, tests, and sources remain preserved; physics is still unfinished.

A separate sampled collision-guard probe is preserved but not adopted: stricter choices suppressed motion and made the control curves abrupt, while the smoother choice reduced contact counts in only one of 45 turn-test frames. The remaining rest hair/head pairs are concentrated around the forehead and temple and require visual/topology review; their count alone does not identify whether they are visible defects or intended hairline attachment.

## Moving-hair clearance checkpoints — 2026-11-30

Two further [moving-hair clearance scenes](../artwork/draconia/README.md) and their tests are preserved. A localized left rear adjustment reduced measured hair/cloak pairs in turn and nod comparisons without a detected integer-frame regression. A subsequent right-tip adjustment improved some nod frames but increased the turn maximum from 33 to 35 and worsened two turn frames. These are experimental checkpoints; combined body motion still has substantial overlaps and the spring has no collision response.

## Hair pose-clearance checkpoint — 2026-11-30

A separate [hair pose-clearance scene](../artwork/draconia/README.md) adjusts right-rear hair and the left fringe. In the specific baked turn and nod tests it has no measured hair/cloak pairs at the tested integer and half frames. Its combined body-motion comparison reduces the peak from 103 to 77 pairs without a tested integer/half-frame regression relative to the tip checkpoint; other hair/object pair counts did not increase in that comparison. Hair/head attachment overlaps and mixed-motion hair/cloak and undersleeve overlaps persist. The spring has no collision response, and this is not finished physics or general clearance proof.

## Hair shoulder-corrective checkpoint — 2026-11-30

A separate [pose-driven hair shoulder corrective](../artwork/draconia/README.md) preserves the neutral T-pose and improves the tested mixed arm motion: the measured hair/cloak pair peak drops from 77 to 55, and the hair/undersleeve peak from 36 to zero, at the sampled whole and half frames. The editable scene, motion demos, previews, scripts, and comparisons are retained. The adjustment is specific to the tested right-arm rotation; intersections still remain and hair motion has no collision response. Cloak and skirt cloth are unbaked, and physics remains unfinished.

## Baked garment motion study — 2026-11-30

A separate [40-frame skirt and cloak bake](../artwork/draconia/review/garment_baked_mixed/mixed_cloth.blend) and its external `blendcache_mixed_cloth` directory are preserved with reproducible bake and validation scripts. Both caches survived reopening and copying, and produced the same vertices in sequential and random frame access. The bake reproduces existing experimental behavior; it does not fix collisions. The cloak already has hundreds of detected non-adjacent self-overlap pairs near sleeves and shoulders, and hair/cloak intersections remain. Physics is not production-ready.

## Collar relaxation study — 2026-11-30

An additional [collar relaxation scene](../artwork/draconia/README.md) and separate 40-frame cloth bake preserve a small symmetric upper-cloak adjustment. In the mixed test it reduces cloak self-overlap counts at all tested whole and half frames, while a few cloak/jacket and cloak/skirt samples regress. A smaller trial has some contact-count regressions and is preserved as a probe. Correction: the previous claim that its tie disappeared was wrong; the saved frame-20 renders show the tie in both scenes. Substantial overlaps, animation review and production physics remain unfinished. The [handoff](DRACONIA_HANDOFF.md) identifies the current scenes, checks and remaining work.

## Center-seam topology investigation — 2026-11-30

A [preserved topology investigation](../artwork/draconia/probes/cloak_seam_topology/README.md) found 28 four-face cloak edges near the center seam. Four experiments splitting, pinning, welding or sewing that seam either opened it, constrained the cloth, or worsened some cloak/skirt contacts in the sampled action. They are rejected probes, not a completed physics fix; scenes, scripts and evidence remain available for continuation.

## Cloak manifold-surface study — 2026-11-30

A separate [manifold cloak study](../artwork/draconia/README.md) removes two narrow center strips from a copy of the cloak, leaving a closed, consistently oriented surface without Blender-detected non-manifold vertices or edges. Surviving face data and rig symmetry were validated, and mixed/lowering/wrist tests and a 40-frame cloth cache are saved. A narrow green line appears down the back, and some cloak/skirt contact samples worsen, so the earlier collar scene remains the working reference. The separate Surface Deform facing test has deformation problems and was not adopted. Physics and visual finishing remain incomplete.

Correction: an earlier note said the tie disappeared in the 0.05 collar trial. Pixel checks of the saved frame-20 renders show the tie present in both; that earlier observation was wrong.

## Cloak back-seam UV study — 2026-11-30

A separate [back-seam UV study](../artwork/draconia/README.md) darkens the narrow green line exposed by the manifold cloak experiment by remapping 16 center-back faces to the existing dark cloak texture. Neutral mesh and rig data match the prior manifold scene, and evaluated vertex positions match over a 40-frame mixed motion. Front/angled sample renders match pixel-for-pixel; small portions of the inside seam also change color and need review. The editable scene, samples, scripts, reports and a 40-frame cloth cache are preserved. This is an experimental appearance improvement, not collision response or finished physics.

## Head-aware hair shoulder corrective — 2026-11-30

A separate [head-aware shoulder corrective](../artwork/draconia/README.md) preserves the neutral pose while reducing the tested mixed-motion hair/cloak peak from 55 to 4 polygon pairs at sampled whole and half frames. An expanded static arm/head grid found no increase in the checked hair pair counts, but substantial extreme-pose overlaps remain. The scene, helper-driver tests, poses, demos and a separate 40-frame garment cache are saved. The pose driver is not collision response; hair and garment physics and Android/runtime validation remain unfinished.

## Sampled hair-contact bake and preview correction — 2026-11-30

A separate [animation-specific hair-contact bake](../artwork/draconia/README.md) adds a small keyed shoulder-hair correction chosen from sampled hair/garment geometry. In the saved mixed motion, an independent 1/32-frame check reports no hair/cloak polygon pairs and no increases in other checked hair-pair counts; the neutral rig and existing shoulder driver remain preserved. An extreme-motion test still reaches 183 hair/cloak pairs. This is an offline sampled corrective, not collision-aware runtime physics or a guarantee for other motions. The source, caches, scripts, reports and stress tests are saved.

The prior ffmpeg-generated transparent WebP previews could retain ghost frames. Review previews have been regenerated with frame-by-frame alpha/visible-pixel verification, and the earlier files and an example are archived. Earlier downloaded preview copies may be misleading.
