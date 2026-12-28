# EBERT V4 ENEMY KIT VERDICT — 2026-12-28

**Artifact:** `Tools/blender/out_bestiary_v4/` (5 FBX + 20 renders + reveal-rig plates)
**Type:** Game enemy kit (static renders + manifest telemetry) — X-COM-derived, modernized
**Audience/purpose:** In-engine enemy roster for The Commander Boomer Shooter; Ebert gate 6.2/7
**Scorer:** Commander Hermes (session local-87db2f34), Commander-directed evening pass
**Rubric:** `Agents/Ebert/designs/zero_trust_likert_rubric.md` v1.0 (immutable)

## 1. Evidence set (≥5 screenshots + manifest audit)

| # | Evidence | Path | Viewed |
|---|---|---|---|
| 1 | Graytide hero | out_bestiary_v4/BESTIARY_Graytide.png | vision_analyze ✓ |
| 2 | Ratline hero | out_bestiary_v4/BESTIARY_Ratline.png | vision_analyze ✓ |
| 3 | Drifter hero | out_bestiary_v4/BESTIARY_Drifter.png | vision_analyze ✓ |
| 4 | Bulwark hero | out_bestiary_v4/BESTIARY_Bulwark.png | vision_analyze ✓ (retry after transient 404) |
| 5 | Harrower hero | out_bestiary_v4/BESTIARY_Harrower.png | vision_analyze ✓ |
| + | Manifest telemetry | bestiary_manifest.json (tris, emissive probes, contact probes) | audited ✓ |
| + | Build report | ENEMY_V2_BUILD_REPORT.md | audited against renders ✓ |

Triangle counts cross-checked vs October parity record (PARITY-01): Graytide 7308, Ratline 5764,
Drifter 2184, Bulwark 5216, Harrower 6252 — IDENTICAL to the shipped v3-era counts. The v4 pass
changed pose/material/rig, not topology.

## 2. Prior-fix tracking (v3 deltas → v4 status)

| v3 delta | Status | Evidence |
|---|---|---|
| Ratline head-neck gap (background visible through seam) | **FIXED** | Vision: "solid neck column... no hole through which the black background shows" (minor shading discontinuity at joint remains) |
| Drifter underside lobes breaking body bottom edge | **FIXED w/ NEW defects** | Single continuous planform confirmed; BUT new detached leading-edge tab (front-centre-left) + only ONE rear filament visible vs report's claim of two |
| Blown whites: Graytide shins clip + floor pools; contact patches not reading (Ratline/Bulwark) | **NOT FIXED — same defect class, now 4/5 subjects** | Blown floor pool: Graytide (feet), Ratline (feet), Bulwark (feet), Harrower (ground pool). Contact patches washed out or absent on Ratline/Bulwark/Harrower. Cause: 700W reveal_cast spot clips the floor; no ambient fill → pure-black crushed background on all 5. |

## 3. New v4 findings (named defects, located)

- **Ratline:** eyes do NOT read in-frame — only a tiny specular glint; manifest reports emissive_px=14 (present in geometry, invisible at render scale). Right forearm reads detached from upper arm. Cast-shadow direction mismatches key-light pool.
- **Bulwark:** visor bar instead of almond eyes (spec fail OR intentional design — judgment call for Commander); rust-red chest panel reads flat plastic, material/color mismatch vs green-metal body; pauldrons flat gray; hands+crotch muddled cluster breaks lower-torso silhouette; shins borderline-clipped.
- **Harrower:** NEW floating fragments — detached triangular blade (bottom-centre, unconnected) + two left-side plates reading as detached/mis-oriented; no foot contact patches; abdomen rim near-blown.
- **Drifter:** dorsal emissive blob fully blown (zero form); no cast/contact shadow → reads floating-unanchored; low-contrast head cluster nearly disappears; asymmetric single filament off-balance.
- **Graytide:** weapon+hands merge into torso mass (silhouette muddied midsection); noisy low-res head texture; contact shadow present but partially washed by feet blowout.
- **Global:** pure-black crushed background (studio rig has no ambient fill); blown floor pools 4/5.

## 4. Scores (independent, pre-total)

| Dimension | Weight | Score | Contribution | Note |
|---|---|---|---|---|
| Visual Craft | 0.25 | 5.0 | 1.250 | Geometry much improved (hunch, planform, neck) offset by new fragments + material mismatch + merged weapon-hands |
| Truthfulness | 0.20 | 4.5 | 0.900 | Manifest probes real & verifiable; build report OVERCLAIMS vs render evidence (eyes "rebuilt" on Ratline/Bulwark not readable; "two filaments" = one; contact probes "confirmed" while pools wash them out) |
| Clarity & Communication | 0.20 | 4.5 | 0.900 | 5-second read compromised on 3/5 (blowout erases Drifter top edge; Harrower stray plates; Bulwark crotch cluster) |
| Technical Quality | 0.15 | 4.5 | 0.675 | Renders/FBX/manifest clean; rig calibration failure (blown pools + crushed blacks) is same technical class as v3 |
| Interaction & Depth | 0.10 | 5.0 | 0.500 | Static-substitute per rubric §2.5: pose narrative improved (stalking/hovering/aiming reads) + reveal-rig layering (emissive-only, studio-vs-reveal plates) |
| Brand Fit | 0.05 | 5.5 | 0.275 | Restrained X-COM industrial palette; Bulwark rust panel is the off-palette note |
| First-Impression Impact | 0.05 | 4.5 | 0.225 | Graytide's glowing hunch is a genuine moment; 4/5 frames open with the eye drawn to a blown defect pool instead of the subject |
| **TOTAL** | 1.00 | | **4.725 → 4.7** | |

## 5. Verdict

**ITERATE — 4.7/7** (bar 6.2; gap 1.5; no categorical 1.0 axis)

Honest co-signed read: v4 closed the two structural deltas but did NOT advance the kit over v3's
4.85, because the lighting-rig delta class (blown floor pools / crushed blacks / washed contact
patches) persisted on 4 of 5 subjects and new fragment defects appeared. The highest-value fix is
the RIG, not the geometry: one retune pass moves every subject at once.

## 6. Delta list (points-gained per effort, max 10)

1. **Rig retune** — reveal_cast spot 700W → ~250-350W (or raised+softened); add dim ambient fill
   (world ~0.02-0.05) so backgrounds are not pure #000; re-probe bottom-5% rows for clipping.
   ALL 5 subjects benefit. Gain ≈ +0.35-0.5 total. Effort: LOW (re-render existing FBX w/ new rig).
2. **Contact patches** — real occlusion darkening under each foot that survives the retuned pool.
   Gain: VC/Clarity +0.25. Effort: LOW-MED. (Pairs with #1.)
3. **Harrower fragments** — merge detached bottom-centre blade + left plates to body or remove.
   Gain: VC/Clarity +0.25. Effort: MED.
4. **Drifter tab + filament** — merge leading-edge tab into planform; mirror or centre the rear
   filament. Gain: VC/Clarity +0.25. Effort: MED.
5. **Ratline eyes** — enlarge glowing lens / darken socket so eyes read at render scale.
   Gain: Clarity +0.25, Truth +0.5. Effort: LOW.
6. **Bulwark chest panel** — rebind to armor material family (metallic response) or deliberate
   two-tone. Gain: VC/Brand +0.25. Effort: LOW.
7. **Bulwark eyes** — visor-bar vs almond-eye spec: COMMANDER judgment call (visor may be
   intentional for the heavy type). Gain: Truth/Clarity +0.25 if changed. Effort: LOW.
8. **Graytide weapon-hand fusion** — break hand/weapon silhouette from torso (pose or gap).
   Gain: VC +0.25. Effort: MED.
9. **Generator lineage** — ENEMY_V2_BUILD_REPORT references `Tools/blender/bestiary_enemies_v2.py`
   which is NOT in the repo (only bestiary_enemies.py). Recover from HTPC working tree or rewrite;
   geometry fixes #3/#4/#8 need it. Effort: MED. Process fix, no direct points.
10. **Report truthfulness pass** — align ENEMY_V2_BUILD_REPORT claims to render evidence before
    the next score. Gain: Truth +0.5. Effort: LOW.

**Path to 6.2 on this kit:** #1+#2 alone ≈ 5.1-5.2; + #3-#6 ≈ 5.6-5.9; + #8/#10 ≈ 6.0-6.3.
The kit needs the rig retune AND the fragment/material cleanup to clear the bar. Re-score on
resubmission marks every prior fix FIXED / NOT FIXED / REGRESSED (regressions cost points).

---
*Scoring notes: Bulwark vision call hit a transient dead-endpoint 404 (nvidia nemotron super-vl:free
routing flap) on first attempt; retry succeeded via main-local STRATA. All 5 heroes viewed. No
rounding. Builder self-assessment not used for scoring — renders and manifest only.*
