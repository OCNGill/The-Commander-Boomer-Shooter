# NIGHTSHIFT ROUND 024 REPORT

- When: 2026-12-17T03:47 (pkg28, clean+spawn v6 map)
- Raw log: `round_024_log.txt`
- Bot seconds configured: 90

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 15.2s |
| Shots fired | 46 |
| Hits landed | 37 |
| Kills | 8 |
| Wave reached | 1 |
| Waves spawned | 1:3, 2:5 |
| Enemy attacks on player | 9 |
| Enemy deaths | 8 |
| Player health at end | 0 |
| Player death | True |
| Won / Lost | 0 / 1 |
| Log errors | 0 |
| BOT SHOT markers | 4 |
| Screenshots pulled | 4 (round_024_shots/shot_00..03) |

## Verdict

**FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 15.2s survived**

## VISUAL VERDICT — THE WHITE-FIGURE SAGA IS SETTLED

Round 024 is the first round on the CLEAN map (clean_and_spawn_v6.py, commit
aec1fa4): 14 legacy October proxies (ENC_ x9, WP_ x3, PU_Key x2) destroyed,
showcase + SIX TRUE 3x (~6m) WRAITH07 megas spawned with the PROVEN
set_actor_scale3d() API (v5's set_actor_scale_3d does not exist in 5.8
python — the 'megas' were saved at scale 1.0, which is why round-023 was
inconclusive), Plymouth massing intact. Scale 3.0 + meshes + zero leftovers
verified by component-level readback (repair_spawn_v6.py, status OK 8/8).

Shot reads (vision, 4 frames):
- **MEGAS RENDER COLORED IN-ENGINE**: dark chitin bodies + red/orange
  shoulder accents + yellow backpack + red visor + green-olive emissive
  reads. The rawfb v2 Bulwark MIC material pipeline WORKS in the packaged
  build. The 'white body' problem of rounds 011-023 is RESOLVED — it was
  frame contamination, not material failure.
- **The persistent 'white dome/slab' in the lower foreground of EVERY shot
  since round 008 = the PLAYER BODY**: CommanderCharacter.cpp:50 uses
  /Engine/BasicShapes/Cylinder.Cylinder (default WHITE engine primitive),
  scale (0.8,0.8,0.9) at z=8, camera at z=64 — the first-person camera
  looks down onto its own white cylinder every frame. Source-confirmed,
  not inferred. FIX: hide or darken CommanderBody (C++, pkg29).
- CommanderLevelFixSubsystem.cpp:81-86/300-302 also spawns white
  BasicShapes Cube/Cylinder at runtime (pit-rim fixes) — the white slabs/
  blocks in frames. FIX: grey material or darker tint (pkg29 candidate).
- 'White rifle-carrying mech' of round-022 = legacy proxy contamination
  (destroyed) and/or player-body misreads. No rifle-carrying white figure
  remains attributable to WRAITH07 or enemies in round-024 frames; the
  colored mechas + dark bestiary enemies are the only figures.

## Combat loop status

Unchanged: 46/37/8 on wave 1, bot dies standing (9 attacks / 15.2s). WIN
state still never exercised — the FUN job (bot kiting or difficulty pass)
remains open. HUD still reads 'WAVE 1/3' (Theo violation) — reskin queued
for pkg29.

## Next job (fixed order: bugs -> looks -> content -> fun -> playthrough)

- BUGS: none new proven. (Win-state = FUN lane, not a bug.)
- LOOKS (in flight): pkg29 = player-body hide/darken + HUD reskin +
  LevelFix white-shape grey + WRAITH07 density FBX import (HTPC density
  pass: 23,634 tris, beveled 124/124 parts, layered chest, asymmetric
  pauldron; Blender triage 2.4 -> 3.0, wood-grain pauldron + raw limb
  bevels flagged for v2) + material re-assignment + re-spawn on density
  mesh -> bot29 -> round-025 shots -> Ebert formal score.
- (This report was written by the night-lane session, not the driver;
  numbering continues the manual round chain 011-024.)