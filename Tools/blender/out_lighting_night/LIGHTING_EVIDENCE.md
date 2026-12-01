# Lighting Evidence (v4 reveal rig)

Generated 2026-12-01 06:23 by `Tools/blender/rig_evidence.py`.

All numbers below are MEASURED from the rendered PNGs in this folder by
the same script that rendered them, then re-measured independently by
`python Tools/blender/rig_evidence.py --verify --out <dir>`.

Metric definitions:

- `clipped_white_pixels` - r,g,b all > 248 anywhere in the frame.
- `clipped_body_pixels` - the same, restricted to the subject silhouette.
- `clipped_colour_pixels_non_emissive` - a channel at 250+ with a colour
  spread of 25+, on non-emissive pixels (emissive glow is allowed to clip).
- `emissive_pixels` - max channel > 190 with a colour spread of 25+.
- `rim_pixels` - g - r > 55 and g > 90 (the alien green rim).
- `background_darkness` - mean luminance of the outer 10% border.

## BESTIARY_Harrower

**Numbers:** clipped_white_pixels = **0**, clipped_body_pixels = **0**,
clipped_colour_pixels_non_emissive = **0**, emissive_pixels = **14733**,
rim_pixels = **72226**, background_darkness = **16.7**.

**Rig elements legible in this frame:** reveal_under, emissives.

**Detail:** floor zones front/shadow-side/outer = 6 / 0 / 106
(min difference 94%), contact shadow ratio 10.07, face p99 1,
torso p99 16, under-glow low-body/torso 2.38x and feet/torso 2.54x,
rim band mean 23 (hot 209), rim bright pixels 1166 = 0.009 of the body.

**Did not meet the bar:** floor_zones_in_window, contact_shadow_present, face_p99_ge_25, torso_p99_ge_25, rim_3pct_of_body, rim_band_mean_ge_120.

**Emissive proof frame** (`BESTIARY_Harrower_emissive_only.png`, no scene lights,
emission x2.0, Fog Glow only): 0 bright pixels, 0 clipped.

## BESTIARY_Bulwark

**Numbers:** clipped_white_pixels = **29**, clipped_body_pixels = **28**,
clipped_colour_pixels_non_emissive = **0**, emissive_pixels = **101715**,
rim_pixels = **21419**, background_darkness = **44.8**.

**Rig elements legible in this frame:** reveal_key, reveal_rim, reveal_under, emissives.

**Detail:** floor zones front/shadow-side/outer = 119 / 59 / 182
(min difference 35%), contact shadow ratio 0.34, face p99 237,
torso p99 222, under-glow low-body/torso 1.32x and feet/torso 1.37x,
rim band mean 89 (hot 204), rim bright pixels 2390 = 0.037 of the body.

**Did not meet the bar:** no_clipped_white, no_clipped_body, floor_zones_in_window, background_darkness_le_40, rim_band_mean_ge_120.

**Emissive proof frame** (`BESTIARY_Bulwark_emissive_only.png`, no scene lights,
emission x2.0, Fog Glow only): 0 bright pixels, 0 clipped.

## BESTIARY_Drifter

**Numbers:** clipped_white_pixels = **0**, clipped_body_pixels = **0**,
clipped_colour_pixels_non_emissive = **0**, emissive_pixels = **253**,
rim_pixels = **0**, background_darkness = **5.8**.

**Rig elements legible in this frame:** emissives.

**Detail:** floor zones front/shadow-side/outer = 49 / 53 / 25
(min difference 8%), contact shadow ratio 0.01, face p99 243,
torso p99 24, under-glow low-body/torso 0.44x and feet/torso 0.14x,
rim band mean 19 (hot 229), rim bright pixels 366 = 0.010 of the body.

**Did not meet the bar:** floor_zones_in_window, floor_zones_differ_15pct, torso_p99_ge_25, rim_3pct_of_body, rim_band_mean_ge_120, under_lowbody_1_3x_torso, under_feet_1_3x_torso.

**Emissive proof frame** (`BESTIARY_Drifter_emissive_only.png`, no scene lights,
emission x2.0, Fog Glow only): 0 bright pixels, 0 clipped.

## BESTIARY_Ratline

**Numbers:** clipped_white_pixels = **0**, clipped_body_pixels = **0**,
clipped_colour_pixels_non_emissive = **0**, emissive_pixels = **93177**,
rim_pixels = **17626**, background_darkness = **41.7**.

**Rig elements legible in this frame:** reveal_key, reveal_rim, reveal_under, emissives.

**Detail:** floor zones front/shadow-side/outer = 48 / 122 / 95
(min difference 22%), contact shadow ratio 1.89, face p99 188,
torso p99 203, under-glow low-body/torso 1.37x and feet/torso 1.47x,
rim band mean 88 (hot 198), rim bright pixels 1948 = 0.047 of the body.

**Did not meet the bar:** background_darkness_le_40, contact_shadow_present, rim_band_mean_ge_120.

**Emissive proof frame** (`BESTIARY_Ratline_emissive_only.png`, no scene lights,
emission x2.0, Fog Glow only): 0 bright pixels, 0 clipped.

## BESTIARY_Graytide

**Numbers:** clipped_white_pixels = **0**, clipped_body_pixels = **0**,
clipped_colour_pixels_non_emissive = **1270**, emissive_pixels = **98412**,
rim_pixels = **42060**, background_darkness = **45.9**.

**Rig elements legible in this frame:** reveal_key, reveal_rim, reveal_pool + contact shadow, emissives.

**Detail:** floor zones front/shadow-side/outer = 116 / 49 / 91
(min difference 21%), contact shadow ratio 0.72, face p99 249,
torso p99 249, under-glow low-body/torso 1.17x and feet/torso 1.05x,
rim band mean 128 (hot 234), rim bright pixels 2879 = 0.040 of the body.

**Did not meet the bar:** no_colour_clip_off_emissive, background_darkness_le_40, under_lowbody_1_3x_torso, under_feet_1_3x_torso.

**Emissive proof frame** (`BESTIARY_Graytide_emissive_only.png`, no scene lights,
emission x2.0, Fog Glow only): 0 bright pixels, 0 clipped.

