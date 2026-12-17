# EBERT CRITIQUE REPORT — The Commander Boomer Shooter, ROUND 041 (lighting-fix verification)

**Artifact:** round-041 packaged build (pkg45b) — FIRST build carrying Ebert
round-040 fix #1 (lighting rebalance: SkyLight ambient 0.55->1.2, sun 0.7x->0.5x).
**Reviewed:** 2026-12-17 · Ebert zero-trust pass · rubric v1.0 (6.2 bar, no rounding).
**Method (Ebert's disclosure):** vision endpoint was **UP** this round — all 8 shots
viewed directly via vision_analyze, PLUS quantitative pixel A/B (Rec.709 luma
histograms, band decomposition, dark-region tint) run identically on round-040 and
round-041 shot sets. Scoring basis validated by exactly reproducing r40's published
3.45. NOTE: rubric file `Agents/Ebert/designs/zero_trust_likert_rubric.md` was NOT
found on disk at review time — weights taken from task context + r40 verdict doc.

## SCORE: 3.575 / 7.0 — **FAIL** (bar 6.2) · up from 3.45 (+0.125) · no categorical fail

| Axis | Wt | r40 | r41 | Move | Note |
|---|---|---|---|---|---|
| Visual Craft | 25% | 2.5 | **3.0** | +0.5 | Lighting defect verifiably fixed in build; blown down (agg 10.8->9.6%, worst 27.2->18.9%); shadows lifted+cooled (shot_04 dark-mean luma 4.5->7.7, blue tint +8.5->+13.3). BUT crushed FLAT (24.5->24.6%), materials untouched. |
| Truthfulness | 20% | 4.0 | 4.0 | — | Log corroborates win EXACTLY (124 shots/115 hits/92.7%/15 kills/42.2... 38.8s/won=1). HUD monotonic KILLS 0->12. "Realistic Plymouth" still not representable. |
| Clarity | 20% | 3.5 | 3.5 | — | Defect is ENEMIES not exposure: dark-charcoal enemies, readability accidental. shot_04 "no clearly readable enemy"; shot_06 "blend into background." |
| Technical | 15% | 4.0 | 4.0 | — | Clean 5th win; r40 stuck-enemy (StaticMeshActor_45) did NOT recur (but fix unshipped). |
| Interaction | 10% | 4.0 | 4.0 | — | Full loop end-to-end. |
| Brand Fit | 5% | 4.0 | 4.0 | — | Restraint reads unfinished: **magenta health-bar square, floating disconnected platforms, un-lit white figure**, tiling textures. |
| First-Impression | 5% | 2.5 | **2.5** | — | **THE axis the lighting fix FAILED to move.** shot_01 50.4->54.1%, shot_04 63.7->63.8% crushed; shot_07 REGRESSED to dual-clip (28.3 crushed + 18.9 blown). |

## KEY CORRECTIONS TO THE BUILDER'S CLAIMS
- **"~35% crushed" for r41 shot_04 was UNSUPPORTED** — measured **63.8%** <40 luma
  (51.1% in pure-black 0-10 band). The ambient lift under-delivered on
  shadow-dominated framings. **Lesson: verify against the critic's exact metric
  (<40 luma), not a looser perceptual "no detail" judgment.**
- shot_07 now trips the r40 roadmap's OWN dual-clip target (>25% crushed AND >15%
  blown) — a regression the higher ambient did not prevent.
- SkyLight 1.2 was **under-tuned** for shadow-dominated framings.

## UPDATED RANKED ROADMAP (Ebert's order)
1. **ENEMY POP** (now #1 — "highest points-per-effort"; lighting no longer caps it).
   Material pass on EXISTING assets: emissive accents / vivid color on dark chassis,
   albedo+luminance above environment band. Verify 20m enemy identifiable <1s in
   >=6/8 frames. Lifts Clarity 3.5->~5.0, Visual Craft +0.5.
2. **SHADOW FLOOR INCOMPLETE** — "practicals not just higher sky value." Add 3-5
   practicals (streetlamps/window glow/harbor floods) + raise floor (SkyLight
   ~2.0-2.5 or post-process shadow-tone lift/black clamp). Target: ZERO frames
   >25% crushed; shot_07 dual-clip eliminated. **This moves First-Impression 2.5->4.0.**
3. **MATERIAL DETAIL + PLACEHOLDER CLEANUP** — saturation flat (0.295-0.388), floor
   block-variance flat-to-down; remove magenta health-bar square, floating platforms,
   un-lit white figure. Normal/AO/grunge detail. Lifts VC toward 5.0, Brand to 5.0.
4. **NO PLACE IDENTITY** — nothing reads as Plymouth; generic olive/brown/gray.
   2-3 landmark silhouettes (Smeaton's Tower, Barbican) + signage.
5. SECONDARY: ship the root-caused stuck-enemy fix + confirm in a future log.

## WHAT CLOSES THE GAP
3.575 -> 6.2 is a **finish gap**, 2-3 round arc: (1) enemy-pop material pass,
(2) shadow-floor completion WITH practicals, (3) material detail + placeholder
cleanup, (4) Plymouth identity. "The +0.125 proves the fix-and-rescore loop works;
the next lighting increment must be paired with practical lights and a re-capture
of the shot_01/04/07 framings specifically."

## ACTION TAKEN (night-lane, same session)
- **Fix #2 SHIPPED** (commit d1eb589): SkyLight 1.2->2.0 + 5 practical point lights
  (3 warm streetlamps mid-height ring + 2 harbor floods high on +Y waterfront).
  Localized shadow fill + Plymouth harbor atmosphere (also serves fix #4).
- **Fix #1 (enemy pop) IN FLIGHT** (deleg_0975f892): subagent applying the
  WRAITH07-proven VectorParameter+default_color material path to the 24 bestiary
  MICs (GlobalParameter-locked DiffuseColor cannot be set per-instance).
- Both will be packaged together -> round-042 -> Ebert re-score, with shot_01/04/07
  framings specifically re-captured.

Verse: Psalm 119:105 — "Thy word is a lamp unto my feet, and a light unto my path."
Chosen because the verdict is a lamp on the road: it shows the builder exactly where
the light still fails to reach (the shadow-dominated frames), and the practicals +
enemy accents are the next lamps set along the path.