# NIGHTSHIFT ROUND 027 REPORT

- When: 2026-12-17T05:25 (pkg31 — Ratline fix cooked in)
- Raw log: `round_027_log.txt` · 3 screenshots (bot died at 15.0s before the 4th marker)

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 15.0s |
| Shots / Hits / Kills | 45 / 37 / 8 |
| Waves | 1:3 (type0 x2, type1), 2:5 (type0, type1 x2, type2, type4) |
| Player | health 0, lost |
| Log errors | 0 |

## VERDICT — RATLINE FIX CONFIRMED; WHITE FIGURE IDENTIFIED AS WRAITH07-PROFILE, SHOWCASE PRIME SUSPECT

1. **Ratline renders COLORED in-package ✅** — shot_00's type-1 target at
   ~8m (live, died 0.5s post-shot): colored body, no white figures anywhere
   in that frame. The Harrower-MIC swap held through package+cook.
2. **A white WRAITH07-profile figure persists** (shot_01 left third, shot_02
   center): tight-zoom signature = sleek narrow ~2m silhouette, ASYMMETRIC
   raised pauldron, layered chest plates, rifle-like weapon (receiver +
   barrel + rounded muzzle + hanging magazine), standing on a flat base
   platform, small yellow/tan head patch. Vision verdict: "matches the
   WRAITH07 profile — NOT a skull-type bestiary enemy."
3. **Map dump (48 actors) is CLEAN**: showcase + 6 megas all on
   WRAITH07_Density with Bulwark mat0, visible, correct scales/locations.
   No stray humanoid actors exist in the map. Corpses tip 90° (lie prone) —
   the standing white figure is not a corpse. Enemies all logged — not one.
4. **Prime suspect: WRAITH07_SHOWCASE** — 1x scale (~2m), spawned 2.5m from
   the player start at z=100 (floating 1m = "base platform" read), close
   enough to dominate frames whenever the camera faces it. Editor state is
   healthy (density + Bulwark MICs), yet the megas' colored renders came
   from pkg29b-era shots; the showcase's package render is unconfirmed
   colored anywhere. If it cooks white, it is the figure.

## Actions taken

- **remove_showcase.py** written + run on Main: destroys WRAITH07_SHOWCASE
  from the map, saves, fresh-readback verifies. The 6 megas (3x, 10m ring)
  remain the WRAITH-07 showcase. Diagnostic value: if a white figure persists
  in round-028 frames it is NOT the showcase, and triangulation follows.
- **Bot kiting (FUN job)**: won=0 in every round ever run — the bot stood and
  traded (9+ attacks, ~15s death). KiteRange 600uu: retreat from the nearest
  live enemy while aiming+firing; player speed 600 > every enemy move speed
  (max 450). Random strafe stays as fallback. First win-state attempt:
  round-028 (pkg32).
- Predicted round-028: no white figure near spawn; megas confirm density
  package render (colored or white = decisive); kiting may clear all 3 waves
  (15 enemies) -> first WON=1 + "DISTRICT SECURED" banner ever exercised.

## Lesson logged

- A figure's IDENTITY needs geometry signatures + actor accounting, not
  timeline inference alone: corpses, pickups, and spawn-adjacent statues all
  masquerade as "white enemies." The full-actor map dump is the ground truth
  that ends the argument (Docs/generated/map_actors_full.json, 48 actors).