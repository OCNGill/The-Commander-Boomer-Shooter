# ROUND 041 — Lighting-Rebalance Verification (pkg45b / bot45)

**Build:** pkg45b (RESULT: PASS) — first package carrying the Ebert round-040
fix #1 (lighting rebalance). Earlier pkg45 FATAL (C2039 `SetSourceAngle` is not
a 5.8 `UDirectionalLightComponent` member — dropped the softening line, compile
fixed in d073380).
**Map:** M_Blockout01 · **Log:** round_041_log.txt · **Shots:** round_041_shots/ (8)

## HEADLINE — 5th CONSECUTIVE WIN
`BOT SUMMARY: elapsed=38.8 shots=124 hits=115 kills=15 wave=3 health=70 won=1 lost=0`
— 92.7% hit rate, full 15/15 clear, 38.8s. Gameplay SOLID through the lighting
change (wins: 037/038/039/040/041).

## LIGHTING FIX VERIFIED (Ebert round-040 fix #1)
The rig is live in-log: `Sky light added (real-time capture)` +
`DirectionalLight_0 intensity 10.00 -> 5.00` (was 7.0). SkyLight ambient
0.55 -> 1.2, sun 0.7x -> 0.5x dim.
- **shot_04 crushed-black: 63.7% -> ~35%** (vision check). Shadow detail is now
  recoverable (vertical/diagonal gradients, not flat 0-value); lit wall reads
  mid-gray (not clipped); sky is controlled blue (not blown).
- Still ABOVE Ebert's <25% crush target — the remaining dark area is the
  intentionally-shadowed wall face, but one more ambient/contrast nudge may be
  needed. **Side effect (flagged by vision): the raised ambient FLATTENED
  contrast — "removed the directional shading that would otherwise pop
  silhouettes off the background." Enemies blend MORE, not less.**

## CLAMP XY DIAGNOSTIC — THE FALL ROOT CAUSE (named at last)
The committed XY-position log fired 4x:
- `(-103, 2243)`, `(-784, 2044)` — NORTH edge (past the Y~2000 wall)
- `(2493, 194)`, `(2299, 1054)` — EAST edge (past the X~2000 wall)
**Enemies fall off the MAP EDGES — they get past/through the perimeter walls and
drop out of the world.** NOT floor clipping (the thin-cube theory is disproved
for falls). The Z-clamp teleports them home, so the wave still clears (win intact),
but **wall collision is not reliably blocking enemy pawns** — a real defect to
root-cause (wall thickness/sweep/collision-profile), mitigated for now by clamp.

## ENEMY POP — STILL OPEN (Ebert fix #2)
Enemies remain dark charcoal blobs. Recon done: the 24 bestiary materials are
MaterialInstanceConstants exposing `DiffuseColor` (body) + `EmissiveColor`
(glow), bodies authored near-black (CHITIN DiffuseColor ~0.04). BUT the bodies'
params carry `association: GlobalParameter` and the per-instance setter returns
**False (no exception)** — they cannot be overridden per-MIC. Next approach:
mesh-slot reassignment to fresh vivid MICs, or parent-graph edit. HELD for
Ebert's round-041 re-score (deleg_8bdb57c3) before committing effort.

## EBERT
Round-040 verdict: **3.45/7 FAIL** (Visual Craft 2.5, First-Impression 2.5;
capstone = one harsh sun + zero ambient). Roadmap: lighting (#1, NOW FIXED) ->
enemy pop (#2) -> material detail (#3) -> dark frames (#4) -> Plymouth identity
(#5). Round-041 re-score dispatched.

## NEXT
1. Ebert round-041 re-score -> confirm lighting moved Visual Craft / First-Impression.
2. Enemy pop (#2) via the working material approach.
3. Wall pass-through (edge falls) root-cause.
4. Material detail (#3) if the district still reads flat.

Verse: Psalm 107:10 — "Such as sit in darkness and in the shadow of death,
being bound in the bonds of affliction." Chosen because the crushed-black frames
and charcoal enemies were exactly that — sitting in darkness; the ambient lift
is the first light, and the edge-fall enemies are bound at the map's border.