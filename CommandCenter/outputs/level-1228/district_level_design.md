# District Level Design — M_Blockout01 (Plymouth Waterfront District)
Slot: level-1228 · Grounded in: Docs/plymouth_map_design.md, conductor/tracks.md (Track 10), Docs/DESIGN.md, CommandCenter/outputs/LEDGER.md (LEVEL-02/03, PIT-01, EBERT-LEVEL-01, NIGHT-024/037), Docs/generated/level_transforms.json (62 actors, read directly). Anything not measured is labeled INFERRED.

## 1. Measured arena geometry (ground truth, from level_transforms.json + LEDGER)

| Actor | Location (uu) | Note |
|---|---|---|
| BO_PlayerStart | (0, -1500, 100) | South edge, facing north (yaw 0) |
| WP_PilgrimPuckle_Spawn | (0, -1450, 40) | Wave spawn point, 50uu north of player start, same lane |
| LGT_SpawnWarm | (0, -1450, 220) | Practical light over spawn |
| BO_Pillar_Center | (0, 0, 300), scale (4,4,6) | Central monolith, 4m wide × 6m tall, top ≈ z=600 |
| BO_PillarStep_1 | (233.8, 135, 185) | Ledge ring, 120° spacing around pillar |
| BO_PillarStep_2 | (-233.8, 135, 375) | |
| BO_PillarStep_3 | (0, -270, 565) | |
| PU_KeyGreen_PillarTop | (0, 0, 620) | Green keycard on pillar top |
| BO_Platform_NE | (1200, 1200, 250), scale (8,8,5) | NE platform, deck top z=500, south edge y=800 |
| BO_Ramp_NE | ends low (1120, -700, 0) → high (1120, 800, 500), roll −18.435° | Measured ends (LEVEL-03); high end coincident with platform south edge at deck height — ramp IS reachable (LEVEL-03 retraction settled this) |
| PU_Armor_Platform | (1300, 1300, 520) | Armor reward on platform deck |
| BO_PitFloor | (-1200, -1200, -125) | SW pit, floor 125uu below grade |
| PU_Health_Pit | (-1150, -1150, -100) | Health in pit |
| PU_KeyRed_Pit | (-1250, -1250, -100) | Red keycard in pit |
| Pit rim | BO_PitRim_W/N/S + E1 (-900,-1462.5) / E2 (-900,-1137.5) | Gap between E1/E2 on the east rim = the pit exit opening |
| Floor | BO_Floor_N/S/E/W slabs around the pit void | Pit hole is real (PIT-01 cut it; LEVEL-02 verified flush exit) |

District scale target (Track 10): OSM house→Lobster-Hut corridor 1260×1884m — the blockout arena is the combat core; the district extends it toward the harbor (see waterfront_extension.md).

Locked boomer rules (Docs/DESIGN.md): ≥600 UU/s movement floor, no reloads, instant switch, pickup-only health (no regen), keycards + secrets + verticality, 144+ FPS. Jump budget: 250uu implied by the pillar rises 200/190/190uu (LEVEL-02) — every designed climb must fit under it.

## 2. Encounter pacing — 15/15 wave structure

Measured pacing baseline (NIGHT ledger): bot survived wave 1 in 14.2–18.0s, wave 2 in 27.5s; first full clear 39.2s with 91.3% hit rate (NIGHT-037); wave-1 engagement counts 46/37/8 (NIGHT-024). The arena currently clears fast — the district must stretch tension across 15 waves without padding. INFERRED target: ~4–7 min total run at 15–30s/wave.

Wave flow (each wave = spawn at WP_PilgrimPuckle_Spawn unless noted; composition INFERRED, anchor points measured):

| Wave | Beat | Space used | Design intent |
|---|---|---|---|
| 1 | Ground-level intro, front lane | Spawn lane → pillar base | Teach movement + fire on flat ground; pillar visible ahead as landmark |
| 2 | Flank pressure | E/W floor slabs | Force strafing; pit mouth (SW) visible — tease the hole |
| 3 | First verticality tease | Pillar base ring | Enemies circle pillar; player learns steps exist (fix: see §5) |
| 4 | Pit dive | SW pit (-1200,-1200) | Drop-in wave; health+red keycard reward inside; exit via east rim gap (measured E1/E2 opening) — exit is a vulnerable 300uu crawl, not a teleport |
| 5 | Ramp run | BO_Ramp_NE (1120,-700,0)→(1120,800,500) | Push up the 18.4° ramp under fire; high end feeds platform |
| 6 | Platform defense | BO_Platform_NE deck (z=500) | Hold-the-deck wave; armor (PU_Armor_Platform, 1300,1300,520) is the payout at wave end |
| 7 | Mixed ground+elevated | All four quadrants | Enemies on floor AND platform edge → forces ramp/pit loop rotation |
| 8 | Pillar ascent | Steps 1→2→3 | Climbing wave: enemies at step height, keycard glow (LGT_KeyGreen, 0,0,750) visible from ground — fix §5 makes it read |
| 9 | Spawn-lane harassment | (0,-1450) area | Wave spawns creep closer to player start lane; pressure the retreat path |
| 10 | Pit + platform pincer | SW pit mouth + NE ramp foot | Two entrances, one arena; player must choose route under fire |
| 11 | Dark wave | Whole district, night HDRI | cobblestone_street_night HDRI + neon practicals (plymouth_map_design §4); practical lights (3 streetlamps + 2 harbor floods — NIGHT-043: currently invisible, fix §5.4) carry readability |
| 12 | Pillar-top finale setup | Steps + pillar top | Elites route up the climb; green keycard (0,0,620) is the objective |
| 13 | Return run | Pit→ramp→platform loop | Full verticality circuit; no safe quadrant |
| 14 | Last stand | Center, around BO_Pillar_Center | Circular arena fight around the monolith; 360° spawns INFERRED (only 1 measured WP — add 2–3 more INFERRED) |
| 15 | Clear + district gate | North edge | Wave clear opens the sightline to the harbor extension (waterfront_extension.md) — district exit/reward beat |

Risk/reward routing (measured placement, design intent):
- **Pit (SW)** = health (PU_Health_Pit) + red keycard (PU_KeyRed_Pit), 125uu below grade, one exit gap → high risk (confined, slow exit), guaranteed reward.
- **Platform (NE)** = armor (PU_Armor_Platform) at z=520, reached only via the 1500uu ramp → medium risk (exposed slope, 18.4°), high reward.
- **Pillar top (center)** = green keycard (PU_KeyGreen_PillarTop, z=620) via 3 ledges → skill-gated reward, center of map = most contested ground.
- Ammo (PU_Ammo_01/02 at ±500,±100, z=30) on the mid-ring between pit and platform → keeps the loop flowing.

## 3. Verticality → wave pacing

- Pit (−125uu) is the **low beat**: waves 4/10/13 use it as a reward dive and an ambush pocket.
- Platform (+500uu) is the **high beat**: waves 5–7 make the ramp the choke; holding the deck = map control (INFERRED: elevated vision over center).
- Pillar climb (185→565uu, rises 185/190/190 — all under the 250uu jump budget, measured) is the **skill beat**: waves 8/12 gate the green keycard behind clean jumps.
- Pacing rule INFERRED: every wave must use a different combination of the three vertical bands so the 15-wave run never repeats the same sightline twice.

## 4. Spawn placement vs player start

Measured: single WP at (0,-1450,40), 50uu from BO_PlayerStart (0,-1500,100) — spawn is essentially on the player's nose. That is why wave 1 dies in 14–18s (NIGHT-024/025 measured). Fixes:
1. Move/extend wave 1 spawn to the pillar ring (INFERRED: ~600–900uu out) so the first wave is a walk-up, not a point-blank.
2. Add 2–3 secondary WPs (pit mouth, ramp foot, platform stair) INFERRED for waves 7+ so spawns rotate quadrants.
3. Keep LGT_SpawnWarm (0,-1450,220) paired with whatever WP remains at the spawn lane.

## 5. EBERT-LEVEL-01 defect fixes (verdict 3.6/7, bar 6.2 — named defects)

EBERT-LEVEL-01 measured facts: pit exit ramp NOT visible in renders (build_game draws one 40×40 slab, `cut` at render_level.py:1027 is dead code — 0/1543 pit-footprint samples show G_Pit red); platform ramp slope reads but upper landing is back-facing (deck top z=5.00 vs CAM_PLAT eye z=2.40); pillar climb + keycard do NOT read (keycard 6.8×9.0px wide-shot only, off-frame in 4/6 ground frames; ledges 120° apart around a 4.00m pillar with no intermediate surface = not traversable in renders); blueprint callouts 'NO FLOOR CUT' / 'RAMP INSIDE PLATFORM' are hardcoded and contradicted by the map.

### 5.1 Pit exit ramp not visible
- **Geometry:** the pit exit is real (rim gap E1/E2, flush floor per LEVEL-02) — the defect is in the *render/build_game path*, not the map. Fix render_level.py: implement the floor-cut branch (replace the dead `cut` at :1027 with an actual hole + rim extrusion matching BO_PitRim_W/N/S/E1/E2 transforms), or render from the .umap actors directly.
- **Camera:** add a ground-level camera at the pit mouth (~(-900,-1300, eye 170)) looking INTO the hole so the red keycard/health glow and the rim gap are in-frame.
- **Lighting:** put a practical (or emissive strip on the rim) at the exit gap so the hole reads as a destination, not a texture error. G_Pit red material on the rim interior gives the color signature Ebert's pixel checks can validate.

### 5.2 Platform ramp upper landing back-facing
- **Camera:** CAM_PLAT eye z=2.40 vs deck top z=5.00 — the camera is below the landing it's meant to show. Raise CAM_PLAT to z≈5.5–6.0 (on/above deck) or add a second camera at the ramp mid-slope (1120, 50, ~2.5) looking up-slope. The landing must be seen from the front (player side), not the back face.
- **Geometry (cheap, keeps actor):** extend the deck lip 50–100uu south of y=800 as a visible landing pad so the "upper landing" has a front-facing surface in frame. No deletion — extension only (keep+anchor doctrine).

### 5.3 Pillar climb + keycard do not read
- **Geometry:** Ebert measured "ledges 120° apart, no intermediate surface = not traversable." Add intermediate step geometry between Step_1→2→3 (half-lands at ~90–100uu rises, INFERRED placement on the 120° ring) so the climb reads as a staircase in-frame, and each rise stays ≤250uu (jump budget safe).
- **Camera:** ground-level frames must include the pillar top: add/aim a camera at ~(600, -600, eye 170) looking at (0,0,620) so the keycard + LGT_KeyGreen (0,0,750) are in the same frame as the steps. Keycard at 6.8×9.0px fails; at 600uu distance with the glow light it should clear the pixel bar INFERRED (verify by re-measuring px in the next render pass).
- **Lighting:** LGT_KeyGreen exists at z=750 but NIGHT-043 showed practicals invisible in frames — confirm it is in-frustum for the pillar camera and boost intensity enough to bloom against the night HDRI.

### 5.4 Practical lights invisible (supports 5.1/5.3)
NIGHT-043: 5 practicals (CommanderStreetlampE/W/S, CommanderHarborFloodNE/NW) spawned in-log but invisible in every frame. Fix: place fixtures meshes at the light positions, move into camera frusta, set streetlamps 150 lm / harbor floods 300 lm (handoff numbers), then re-shoot and pixel-check.

### 5.5 Hardcoded blueprint callouts
Remove/replace 'NO FLOOR CUT, NO ACCESS' and 'RAMP INSIDE PLATFORM — NO CLIMB' — both contradicted by LEVEL-03 measured ground truth (ramp ends (1120,-700,0)→(1120,800,500), pit hole real). Callouts must be generated from level_transforms.json, not strings.

## 6. Verification gates
- Re-render 9+ frames after fixes; Ebert pixel-checks: pit samples show G_Pit red (>0/1543 is the pass condition Ebert used), keycard ≥ readable px in ≥5/6 ground frames, ramp landing front-facing in CAM_PLAT set.
- Traversal: bot or manual run must complete pit dive, ramp climb, pillar climb within 250uu jump budget (measured rises 185/190/190 + new half-lands ≤250).
- Ebert bar: ≥6.2 weighted, no axis at 1.0 (7D plan D4 gate).
