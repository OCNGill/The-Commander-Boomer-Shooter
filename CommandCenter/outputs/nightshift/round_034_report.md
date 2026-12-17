# NIGHTSHIFT ROUND 034 REPORT (bot38 / pkg38 — kiting v6 + brick walls)

- When: 2026-12-17T12:09-12:12 UTC · Log: `round_034_log.txt` · 4 shots: `round_034_shots/`

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 150.0s — survived (2nd time) |
| Health | 75/100 |
| Shots/Hits/Kills | 585 / 46 / 6 |
| Hit rate | **7.9%** (kiting v6 per-frame aim changed NOTHING: 8.9% → 7.9%) |
| Wave | stuck at 1 |
| Impact forensics | 544/585 impacts at **Z=100.00** on StaticMeshActor_53/48/33/50; enemies ~46 |
| Screenshot verdict | **giant black mass fills the crosshair** (3x WRAITH07 mega, dark Bulwark mat = near-black); enemies (green + tan) off to the side |

## VERDICT — THE MEGAS WERE EATING THE LINE OF FIRE

1. **Per-frame aim (kiting v6) did not fix the hit rate** — staleness was never
   the cause. The trace forensics: 92% of shots hit FOUR static actors, impacts
   clustered at exactly Z=100.00 in arcs following the bot's orbit band
   (radius ~1150-1470).
2. **The screenshot cracked it**: a 6m black statue looms directly in front of
   the camera; the enemies are beside it, off-crosshair. The six 3x
   WRAITH07_MEGA statues (spawned at Z=100 — floating 1m, ring around spawn
   (0,-1500)) sit IN the bot's orbit path. Their undersides/sides at Z~100 eat
   every ray. The showcase statues were contaminating COMBAT, not just frames.
3. **Fix shipped (pass 3, 4a937dc)**: megas moved OUTSIDE the walls (radius
   2900 ring, grounded Z=0) — skyline monuments, out of the play space.
4. **District material root cause (separate scar)**: the M_Ply_* MICs are
   ORPHANED — the XCOM_Armor_Plate parent graph is TINT-ONLY (uasset FName
   scan: `DiffuseColorMap => -1`; only DiffuseColor/SpecularColor/AmbientColor/
   Shininess exist). MIC texture overrides never sample → flat white tint.
   The project's OWN textured bases exist: **M_MAT_road/wall_0/wall_1/wall_2/
   ground/park/roof** with hardcoded texture-sample graphs wired to full PBR
   trios on disk (T_asphalt_03, T_patterned_brick_wall_03, T_plastered_wall_05,
   T_wood_planks, T_roof_tiles, T_grass_ground). Pass 3 swaps the dup slot-0
   onto M_MAT_road / M_MAT_wall_1 / M_MAT_wall_0.
5. **Rule learned**: a MIC parameter is only real if the PARENT graph consumes
   it — verify with a uasset FName scan before trusting any parameter set.

## NEXT

Pass 3 result → pkg39 (clear orbit + textured district + kiting v6) →
round-035 = first clean line of fire + real textures + WIN attempt #3.