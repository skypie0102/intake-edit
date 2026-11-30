# Earlier transparent WebP preview problem

The earlier ffmpeg-based preview encoder left prior transparent animation frames composited over later frames. In the retained `legacy_mixed.webp`, frame 40 is shown in `legacy_frame_040.png`; `blender_frame_040.png` is the actual separately rendered Blender frame for that same action. The old preview can therefore show a pose that the model has already left. It is retained as evidence, not a reliable review asset.

`previous_review_previews.zip` preserves the nine earlier review WebPs from the repository history before regeneration. `legacy_eighth_preview.webp` is the earlier unverified eighth-sampling probe preview. They are historical files and may contain ghosting.

The current preview scripts now render full PNG frames, encode a lossless transparent animated WebP with Pillow/libwebp, decode every frame, and require exact alpha plus exact RGB wherever alpha is nonzero before replacing the output. A `.validation.json` sidecar stores frame hashes. Run `python artwork/draconia/scripts/verify_webp_frames.py PREVIEW.webp` to check the encoded file against its sidecar. The source Blender scenes are not modified. Encoded timing is quantized to milliseconds and the diagnostics are not guaranteed to loop seamlessly.
