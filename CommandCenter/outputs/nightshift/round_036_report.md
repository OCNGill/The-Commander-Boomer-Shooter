# NIGHTSHIFT ROUND 036 REPORT (bot40 / pkg41-prep — AIM DIAG + void-enemy root cause)

- When: 2026-12-17T12:40-12:42 UTC · Log: `round_036_log.txt` (309KB — AIM DIAG era) · 3 shots

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 150.0s — survived (4th), health 90 |
| Shots/Hits/Kills | 585 / 46 / 6 · hit rate 7.9% · won=0 |
| AIM DIAG (292 samples) | **dot > 0.9 on ALL** (0.914-0.997) — aim is PERFECT |
| Enemy-hit pairs | 23 · median dist **1060uu** (normal combat) |
| Geometry-hit pairs | 269 · median dist **284,684uu = 284 KM** · dot **1.000** |

## VERDICT — THE 284-KM VOID ENEMY (root cause of the 80%→9% collapse)

1. **AIM DIAG exonerated the aim**: dot(camDir, toEnemy) > 0.9 on every sample.
   The trace fix (pawn-eye + control rotation) changed nothing — correct,
   because the aim was never broken.
2. **The correlation cracked it**: the 269 geometry hits all aimed at a
   "nearest enemy" **284 KM below the map** — an enemy that fell out of the
   world and kept falling. The bot aimed at the void (dot=1.000, straight
   down-ish) and shot the floor at its feet. The wave never cleared: the void
   enemy was "alive" and unkillable.
3. **The 80%-vs-9% pattern explained**: rounds 024-027 (stationary bot) had no
   fallen enemies yet (or the bot stood fire). Rounds 033+ (moving bot):
   enemies started falling through the world (thin-plane floor repoint era /
   pit / wall pass-through — root cause = follow-up), and once one fell, the
   aim locked onto it forever.
4. **Fix shipped (ffeff2d)**: (1) enemy Z-clamp — past -300uu, teleport to
   (0,-800,300) over open floor + stop movement + warning log; (2) bot aim
   skips enemies below -200uu; (3) AIM DIAG mirrors the skip.
5. **Bonus finding**: enemy impact Z values 147-295uu = enemies standing ON
   cover/steps (step-1 top Z=200 → enemy center ~290) — vertical combat is
   real; the clamp target (0,-800,300) is open floor, clear of pit/pillar/
   platform.

## NEXT

pkg41 (clamp) → round-037: enemies stay in the fight → waves clear →
**WIN attempt #5 — first possible victory in game history.**