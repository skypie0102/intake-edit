# Clean-turn contact-bake check

This preserves a 45-frame head-turn test with no detected hair/cloak pairs in the sampled source. The current contact-bake workflow left its extra key at zero throughout. An independent 1/16-frame comparison found zero hair vertex displacement and no changed checked pair counts across 705 samples; existing shape drivers, action curves and 90 copied garment-cache files were also validated.

`input_baked/turn.blend`, the earlier `guarded_output/turn.blend`, and the current `checked_output/turn.blend` each require their adjacent `blendcache_turn/` directory. The input can be rebuilt from `review/hair_head_aware_turn/hair_motion_demo.blend` with `scripts/bake_garment_demo.py`; then `scripts/bake_hair_contact_correction.py` creates a new output directory. This is a useful no-op test, not a general collision guarantee.
