# DISTRICT FIX SPEC — GUI LANE (ground albedo visibility) — 2027-01-01

## Symptom (Ebert v9 round, REJECTED 3.35 vs 3.39 baseline)
Ground reads FLAT/UNTEXTURED in 4/4 visible-ground frames (00000, 00002, 00004, 00005). Walls read textured (panels/seams visible). The stage-2 headline claim (asphalt albedo repair) is NOT substantiated by packaged-game pixels.

## Established facts (zero-trust diagnostics, evidence in repo)
- Texture swap PERSISTED: M_MAT_road saved-asset graph carries TextureSample_2 -> T_dist_asphalt_03_diff and TextureSample_3 -> T_dist_asphalt_03_rough (Docs/generated/mat_graph_dump2.json).
- BaseColor/Roughness OUTPUT connections made via connect_material_property (stage2_fix2.log: found_ds=_2, found_rs=_3, basecolor=True, roughness=True, saved=True).
- Ground actors: BO_Floor_N/S/E/W + BO_PitFloor + BO_PitRim_* on Cube_PlyFloor (unit cube, box extent 50), scales (40, 30.75, 0.02) / pit (10, 10, 0.5).
- Duplicate T_dist samples exist (TextureSample_4..7) — residue of the failed pass run; likely unconnected.
- HEADLESS CEILING (confirmed twice): connect_material_expressions returns False in UE 5.8 headless (B2a raw logs); definitive UV rewiring needs the editor GUI (or C++ tooling). Normal-map wiring hits the same ceiling (no MaterialExpressionNormalMap class headless).

## Prime suspect
The UV INPUTS of the samples feeding BaseColor are unconnected or degenerate -> single-texel sample = flat color read. Contributing: cube per-face 0-1 UVs at 16x tile = 2.5m/tile on a 4000uu span (grain too coarse to read even when wired).

## GUI-lane steps (minutes of work once in the editor)
1. Open /Game/Plymouth/Materials/M_MAT_road. Inspect TextureSample_2 (diff) and _3 (rough) UV inputs: they must read TexCoord -> Multiply(16) -> UVs. If unconnected: wire them (GUI drag, or Mel in a LIVE editor session where connect_material_expressions works).
2. Delete unused duplicate expressions (TextureSample_4..7 + any orphan nodes) — mel.delete_unused_expressions exists.
3. If grain still reads coarse after wiring: raise the tile multiplier 16 -> 64-128 (31-62cm/tile at the 4000uu span; asphalt_03 2K is a ~2m-scale texture, so 64-128 gives crisp grain at gameplay distance).
4. Optional: evaluate Plane_PlyFloor (/Game/Environment/PLY) as the ground mesh — planar UVs may behave better than cube faces; VERIFY its UV layout first; the multiplier still governs tile size either way.
5. Wall_concrete: samples _2/_3 -> T_dist_concrete_diff/rough exist; walls already READ textured in v9 frames — no action unless the GUI pass is already open.

## Verify (acceptance)
1. Editor preview: ground material shows asphalt grain at default view distance.
2. Repackage (Tools\ue\package_and_smoke_win64.bat) + bot round (Tools\ue\bot_playtest.ps1) -> 8 HighResShot frames.
3. Pixel metrics (Tools/python/night_pixel_metrics.py) — exposure bar remains FROZEN-v7 context; the gate for THIS fix is VISIBILITY, not the bar.
4. Ebert re-score (district round 2): acceptance = ground reads textured in >=2 packaged frames; expected gain per Ebert: Visual Craft +0.5-1.0, Truthfulness +0.5.

## Related deferred lanes (Commander nod required)
- Normal-map relief (nor_gl into wall/ground materials) — GUI/C++ lane.
- Emissive lamp-head falloff (C++ section-6c: fixture head grabs an emissive material instead of map-side stand-ins that clip white) — C++ lane.
- Identity-actor visibility: west-harbor dock/props/seawall do not read in any v9 frame — placement/sightline review in the same GUI lane.
