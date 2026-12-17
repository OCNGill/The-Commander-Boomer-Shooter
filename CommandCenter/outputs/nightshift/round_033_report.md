# NIGHTSHIFT ROUND 033 REPORT (bot37 / pkg37 — kiting v5 + district pass 1)

- When: 2026-12-17T11:43-11:46 UTC · Log: `round_033_log.txt` · 8 shots: `round_033_shots/`

## Evidence

| Marker | Value |
|---|---|
| Elapsed | **150.0s — SURVIVED FULL RUN** (every prior round: dead ≤15.8s) |
| Health | **82/100** (took 18 damage in 150s) |
| Shots/Hits/Kills | 585 / 52 / 7 |
| Hit rate | **8.9%** ← the new problem |
| Wave | stuck at 1 (last wave-2 enemy unkillable) |
| Distance profile | 525→1758→947→525 — orbiting at full speed, enemies chase but never catch |
| Result | won=0 lost=0 (timeout) |

## VERDICT — MOVEMENT SOLVED; STALE AIM EXPOSED; DISTRICT PASS 1 RENDER FAILURE

1. **MOVEMENT IS FIXED (kiting v5, PlayerTick every-frame input).** Round-033
   is the first round the bot survived: 150s, health 82. The distance profile
   (525-1758uu swing) proves a full-speed CCW orbit; enemies (max 450) never
   catch the 600-speed orbiter. The 028→032 crawl saga is closed — engine
   source (Pawn.cpp:820) proved AddMovementInput ≡ AddInputVector and
   PerformMovement consumes input every frame; timer bursts crawl, per-frame
   input flies.
2. **NEW PROBLEM: 8.9% hit rate.** Aim ran on the 0.25s BotTick — the ray is
   up to 112uu stale while bot (600) and enemy (450) both move. kills=7,
   wave stuck at 1. **Fix shipped: kiting v6 (0e3b28b)** — nearest-enemy
   search + SetControlRotation moved to PlayerTick (every frame); BotTick
   keeps fire/shots/heartbeat.
3. **DISTRICT PASS 1 RENDER FAILURE (LOOKS).** Cook log proves textures built
   (T_PLY_asphalt/concrete 2048² DXT) and the map repointed (save=True, fresh
   probe OK) — yet the game renders flat light-gray floors + checkerboard
   covers = ENGINE DEFAULT FALLBACK. Diagnosis: the mesh-dup slot-0 material
   assignments (Plane_PlyFloor→M_Ply_Road, Cube_PlyCover→M_Ply_Sidewalk) did
   not persist — and the pass-1 probe never verified mesh→material slots
   (diagnostic gap, now closed).
4. **DISTRICT PASS 2 (walls): editor-verified OK** — 4 BO_Wall_* repointed to
   Cube_PlyWall, M_Ply_Brick tex_ok=true (fresh probe). Same slot risk as
   pass 1 — the repair chain covers all three dups.
5. **Repair chain IN FLIGHT**: `repair_plymouth_mesh_mats.py` (read slot-0
   before/after, reassign, save) + `probe_plymouth_mesh_mats.py` (fresh
   readback). Result gates pkg38.
6. **No white figures** (showcase removal holds). Enemies colored (brown/tan
   Ratline visible). HUD correct.

## NEXT

Repair chain result → commit mesh mats → pkg38 (kiting v6 + all district
passes) → round-034: first brick district + per-frame aim + WIN attempt.