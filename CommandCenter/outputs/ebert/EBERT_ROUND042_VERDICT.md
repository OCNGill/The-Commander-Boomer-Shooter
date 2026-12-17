# EBERT ROUND-042 VERDICT — 3.6/7 FAIL (enemy-pop VERIFIED; craft/geometry now the wall)

**Delegation:** deleg_e348c321 (leaf, 832.7s, completed 12:46:16). Scored the 8
round-042 shots with independent vision passes + pixel measurement (pixels
authoritative for exposure, vision for content/enemy readability).

## SCORE
| | r040 | r041 | **r042** | move |
|---|---|---|---|---|
| **OVERALL** | 3.45 | 3.575 | **3.6** | +0.025 |
| Visual Craft | 2.5 | 3.0 | **3.5** | +0.5 |
| Truthfulness | 4.0 | 4.0 | 4.0 | — |
| Clarity | 3.5 | 3.5 | 3.5 | — |
| Technical | 4.0 | 4.0 | 4.0 | — |
| Interaction | 4.0 | 4.0 | **3.0** | **−1.0** |
| Brand | 4.0 | 4.0 | **3.0** | **−1.0** |
| First-Impression | 2.5 | 2.5 | **3.5** | **+1.0** |

Weighted: 3.5·.25 + 4.0·.20 + 3.5·.20 + 4.0·.15 + 3.0·.10 + 3.0·.05 + 3.5·.05
= **3.60 vs 6.2 gate — FAIL**, no axis at 1.0.

## ENEMY-POP (#1 FIX) — VERIFIED, REAL, VISIBLE
Ebert (verbatim, truncated in log): *"YES — the fix is real and visible.
Independent vision passes on shots 01/02/03/05/06/07 all report vividly colored
enemies (saturated green quadrupeds, orange/tan crouching figures, pink/yellow
humanoids) that read clearly against the ground even in dark frames; no
charcoal-blend defect remains in any shot. This moved Visual Craft and
First-Impression upward (~+0.5 each vs round-041)."*
- **First-Impression +1.0 (2.5→3.5)** and **Visual Craft +0.5 (3.0→3.5)** — the
  baked M_ENEMY material fix is the single biggest axis mover yet. CONFIRMED.

## THE OFFSET — why the score barely moved (+0.025)
Ebert: *"Score barely exceeds round-041's 3.575 because the two targeted fixes
landed (enemy pop fully, blown exposure fully, shot_04 crushed partially) while
the PRE-EXISTING greybox craft, floating-geometry, and dark-frame defects —
which no one targeted — [hold it down]."*
- **Interaction 4.0→3.0 and Brand 4.0→3.0 (−1.0 each)** cancel the enemy-pop
  gains. Brand drop = the district still does not read as Plymouth (no
  landmarks/signage). Interaction drop + the brand drop are the NEW wall now
  that enemies pop. (Full per-axis reasoning is in the completion message; the
  log truncates it.)
- **shot_05 p99 = 255.0** — fully-clipped highlights present, likely an EMISSIVE
  sky object. New exposure defect to hunt.

## SHADOW-FLOOR (#2 FIX) — blown ELIMINATED, crushed PARTIAL
My pixel A/B (Rec.709 luma, crush<40/blow>=200), Ebert treating pixels as
authoritative: blown agg 9.6→5.1%, worst 23.9→12.5%, **0/8 frames >15% blown
(target MET)**; shot_04 crush 63.8→25.6%. BUT agg crushed FLAT (24.6→24.2%) and
**4/8 frames still >25% crushed** (shot_01 46.6, shot_02 44.4, shot_04 25.6,
shot_07 31.3; shot_02/06 REGRESSED darker). Practical lights are LOCALIZED —
dark framings outside their reach didn't lift.

## RANKED ROADMAP (Ebert's named bottlenecks → the wall between 3.6 and 6.2)
1. **GREYBOX CRAFT / material detail** — the district is flat low-poly with
   low-detail textures (round-040: "the gap is NOT graph plumbing; it's flat
   low-contrast textures + harsh lighting + blocky geometry"). Biggest lever.
   Per Commander: realistic PBR, GRAB FREE ASSETS (don't author what exists).
2. **FLOATING DISCONNECTED GEOMETRY** — "dark angular floating geometric masses
   (black monolith-like shapes) hanging overhead" + floating cubes (vision,
   shot_02/04). Placeholder-geometry cleanup: remove or ground them.
3. **DARK FRAMES (crushed 4/8)** — shadow floor needs a NON-localized lift for
   the dark framings (more practicals covering them, or a careful ambient
   bump that does NOT re-blow lit frames — round-041 flattening warning).
4. **PLYMOUTH IDENTITY (brand 3.0)** — landmarks/signage (harbor, period
   buildings) so the district reads as Plymouth, not a generic graybox arena.
5. **INTERACTION DEPTH (3.0)** — dropped; investigate (HUD/gameplay readability)
   once the craft wall moves.

## STRATEGIC READ
The targeted-fix loop (fix one defect → re-score) has hit its ceiling: enemy
pop + blown exposure both landed and the score moved +0.025 because the
FOUNDATIONAL craft (greybox district, floating geometry, dark frames) was never
targeted. Reaching 6.2 requires a CRAFT PASS (material/texture detail + geometry
cleanup + Plymouth identity), not more single-defect patches. This is the
big-work item for the remaining night window.