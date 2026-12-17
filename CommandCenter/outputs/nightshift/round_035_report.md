# NIGHTSHIFT ROUND 035 REPORT (bot39 / pkg39 — clear orbit + textured district)

- When: 2026-12-17T12:29-12:31 UTC · Log: `round_035_log.txt` · 4 shots: `round_035_shots/`

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 150.0s — survived (3rd time), health **90** (best yet) |
| Shots/Hits/Kills | 585 / 53 / 7 |
| Hit rate | **9.1%** — megas removed, aim still broken |
| Impact forensics | **480/585 now hit Z≈0 (FLOOR)** — was Z=100 (statue undersides) in round 034 |
| Screenshot verdict | **crosshair systematically OFF the enemy** (enemy right of crosshair, same height); camera ~10° down; floor STILL flat gray (no asphalt) |

## VERDICT — MOVEMENT BREAKS THE AIM; CAMERA-TRANSFORM LAG IS THE PRIME SUSPECT

1. **The mega move worked** (Z=100 statue impacts gone → Z=0 floor impacts) but
   the hit rate did NOT recover (8.9% → 9.1%). The statues were only the first
   blocker; the deeper bug is the aim itself.
2. **The pattern across all rounds**: STATIONARY bot (024-027, AddMovementInput
   no-op era) = **80% hits**. MOVING bot (033-035, any speed/aim cadence) =
   **9% hits**. Movement — not aim staleness — breaks the shots.
3. **Screenshot**: crosshair sits systematically off the single remaining enemy
   (horizontally offset, same height) — the trace is not going where the aim
   says. Prime suspect: `CommanderCamera->GetComponentLocation()/GetForwardVector()`
   — the camera COMPONENT transform lags the per-frame SetControlRotation while
   the pawn orbits at 600uu/s.
4. **Fix shipped (ae12e0f)**: trace from `GetActorLocation() + (0,0,64)` (pawn
   eye — authoritative) along `GetControlRotation().Vector()` (the aim itself).
   Equivalent to the camera ray when transforms are fresh; round-002's lesson
   preserved (control rotation IS the camera aim). **AIM DIAG** logging (every
   other shot: dot(camDir, toEnemy) + ctrlRot vs actorRot) names WHICH link
   broke and confirms/exonerates the lag theory in the same cycle.
5. **Floor still flat gray** — M_MAT_road (asphalt_03) swap did not visibly
   render. Suspects: UV stretch (1 tile across a 40m plane) or the texture did
   not cook. Registry check queued for pkg40.

## NEXT

pkg40 (aim fix + diag) → round-036: hit rate should jump; WIN attempt #4.
Registry check: M_MAT_road / T_asphalt_03_diff / Plane_PlyFloor cooked?