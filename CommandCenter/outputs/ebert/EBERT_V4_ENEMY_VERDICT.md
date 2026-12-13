# EBERT CRITIQUE REPORT — X-COM Enemy Asset Kit (v4 re-score, round 4)

**Artifact:** `The_Commander_Boomer_Shooter` X-COM enemy kit v4 — 5 FBX + hero/turn/scale/silh renders per enemy (27-file kit, regenerated 2026-12-01 on HTPC, Blender 4.2.23, deterministic generator, hash-verified to laptop)
**Artifact type:** 3D game assets (character models) with lit preview renders (Blender 4.2.23, EEVEE Next, AgX view transform)
**Reviewed:** 2026-12-03 · Ebert round 4 (v4 re-score vs round-3 baseline `EBERT_V3_ENEMY_VERDICT.md`) · Rubric: `Agents/Ebert/designs/zero_trust_likert_rubric.md` v1.0
**Generator:** `Tools/blender/bestiary_build.py` (v4 block at lines 12–24: Ratline neck buried into skull; Drifter head pod raised to in-plane front boss; render Standard → AgX + floor wash dimmed)
**Build report / manifest:** `Tools/blender/out_bestiary/ENEMY_V2_BUILD_REPORT.md` (still the v2/v3 report — its probe lines are v3 numbers; the v4 changes are documented in the generator header, and its carried-over "all feet carry a dark contact patch" claim was re-tested against the v4 frames, see Truthfulness), `bestiary_manifest.json` (v3 numbers; v4 FBX not independently re-verified — no in-engine import shot, gap persists)

**Scope rule applied (per task):** enemies only. The formal 13-criterion lighting-rig bar is **PENDING-RIG** (a separate deterministic instrument is re-measuring it in parallel — I did not attempt it). Lighting is observed qualitatively below and is NOT scored in the axes. The level and lighting submissions are separate; not touched.

## EVIDENCE (all viewed with `vision_analyze`, sequential, 2026-12-03)

Required set, all viewed (no UNSCORED images, no failed calls):

- `BESTIARY_Graytide.png` (720×900 hero) + full-res face-zone crop (0,0–720,450)
- `BESTIARY_Ratline.png` (hero) + full-res foot-zone crop (0,700–720,900) + full-res head-zone crop (0,0–720,400)
- `BESTIARY_Drifter.png` (hero)
- `BESTIARY_Bulwark.png` (hero) + full-res foot-zone crop (0,700–720,900)
- `BESTIARY_Harrower.png` (hero) + full-res foot-zone crop (0,620–720,900) — examined twice; the two passes disagreed on grounding, so it was settled by objective pixel probing (below)
- `BESTIARY_Ratline_turn.png` (2160×900, 3 panels) — head/neck junction examined per panel
- `BESTIARY_Drifter_turn.png` (2160×900, 3 panels) — underside silhouette examined per panel
- `BESTIARY_Graytide_scale.png` (720×900)

**Objective pixel probes (v4 PNGs, my own measurement; the on-disk report carries v3 probe lines, so I probed the v4 frames directly):** luminance (0–255) median of a 24-px window under each foot vs. the surrounding floor band (±28 px lateral), foot positions from the v3 projection (pose unchanged in v4 per the changelog):

| Enemy | Foot A (px,py) | foot / floor / Δ | Foot B | Foot C | Foot D |
|---|---|---|---|---|---|
| Graytide | (294,827) | 146 / 73 / **+73** (bright, no dark patch) | (397,808): 142 / 68 / **+74** | — | — |
| Ratline | (311,812) | 129 / 60 / **+69** (no dark patch) | (386,806): 75 / 60 / **+15** (no dark patch) | — | — |
| Bulwark | (297,809) | 115 / 53 / **+62** (no dark patch) | (404,807): 74 / 53 / **+21** (no dark patch) | — | — |
| Harrower | (221,764) | 48 / 52 / **−4** (flat — patch lost) | (504,862): 34 / 76 / **−42** (clear) | (341,698): 34 / 59 / **−25** (clear) | (563,760): 23 / 53 / **−30** (clear) |

Pure-white census (pixels ≥ 254): Ratline **0**, Bulwark **0**, Harrower **0**, Graytide **113 — all in one ~40×20 px cluster (y 760–780, x 280–320), the hot core of the floor pool in front of the feet, none on the body/shins**. p99.9 (bottom half): 223–229 across the set.

**Methodology note (disclosed):** the Harrower foot zone was viewed twice by the vision endpoint; the passes disagreed (one: "all four patches gone, floating"; other: "right two feet clear, planted"). The pixel probe above is the tiebreaker and the verdict rests on it: 3 of 4 patches remain clearly dark, foot 1's patch is lost, the other two are slightly weaker than v3 (v3 medians vs floor-mean: −20/−45/−42/−49; v4: −4/−42/−25/−30). This is a **partial regression**, not a clean loss.

---

## VERDICT

**VERDICT: ITERATE** — weighted total **5.25 / 7.0** against a 6.2 bar. (v3 was 4.85; delta **+0.40**.)
No axis is at 1.0, so no categorical fail. Gap: **0.95 points.**
Of the three v3 named deltas: **(1) Ratline head-neck seam — CLOSED, (2) Drifter underside lobe — CLOSED, (3) blown whites + contact patches — HALF CLOSED** (blown whites closed; the Ratline/Bulwark contact patches still do not read in-frame).

| # | Axis | Weight | v3 | v4 | Δ | Contribution |
|---|------|--------|----|----|---|--------------|
| 1 | Visual Craft | 0.25 | 5.0 | **5.5** | +0.5 | 1.375 |
| 2 | Truthfulness | 0.20 | 4.5 | **5.0** | +0.5 | 1.000 |
| 3 | Clarity & Communication | 0.20 | 5.0 | **5.5** | +0.5 | 1.100 |
| 4 | Technical Quality | 0.15 | 5.0 | **5.5** | +0.5 | 0.825 |
| 5 | Interaction & Depth | 0.10 | 4.5 | **4.5** | 0.0 | 0.450 |
| 6 | Brand Fit | 0.05 | 5.5 | **5.5** | 0.0 | 0.275 |
| 7 | First-Impression Impact | 0.05 | 4.5 | **4.5** | 0.0 | 0.225 |
| | **TOTAL** | **1.00** | 4.85 | | **+0.40** | **5.250** |

Threshold 6.2. Gap: **0.95 points.** No rounding applied; 5.25 < 6.2.

---

## 1. PER-AXIS TABLE

| # | Axis | Score | Evidence (anchored, observed) | What would raise it |
|---|------|-------|-------------------------------|---------------------|
| 1 | **Visual Craft** (25%) | **5.5** | v3's biggest finish gap is gone: Graytide's shins now hold tone with visible shading in every view (no clipping — the kit's only ≥254 cluster is 113 px in the floor pool, none on the body), and the floor pools hold gradients instead of hard-clipping (0 px ≥254 on Ratline/Bulwark/Harrower heroes). The two seam artifacts no longer read as defects: no background sliver at the Ratline head/neck junction in any of the three turn panels, and the Drifter's underside is one unbroken line in hero + all three turn panels. Remaining finish gaps: the Ratline's legs still read chrome/metallic; both weapons still under-resolve at hero resolution (Ratline pistol = green slab in hero, only the profile turn resolves barrel/grip/trigger guard/coil; Bulwark rifle = glowing block + one small stub, marginally improved); the Bulwark still reads top-heavy (slab pauldrons over thin legs, small feet); the Harrower's scythes are still flat plates and the dorsal spurs a single flat triangle; the Drifter still reads faceted-slab, not manta; foot grounding is weak on 3 of 5 (Graytide/Ratline/Bulwark feet sit in the bright pool with no dark patch — objective probes +73/+74, +69/+15, +62/+21 vs floor). Harrower grounding **partially regressed**: 3 of 4 crisp v3 patches remain clearly dark (−42/−25/−30), foot 1's patch is lost (−4). | Make the contact patches actually read in-frame on Graytide/Ratline/Bulwark (and re-strengthen Harrower foot 1); resolve both weapons into parts at 720 px hero; de-chrome the Ratline legs. |
| 2 | **Truthfulness** (20%) | **5.0** | The two v3-failed geometry claims are now two truths: the Drifter's "nothing hangs below the body" is supported by the renders (one unbroken underside in four views; the head pod is a visible in-plane front boss, lowest point tangent to the shell bottom), and the Ratline head is genuinely joined (no background pixel between head and neck in any panel). The blown-whites claim holds (0 clipped pixels on three heroes; the sole residual is a 113 px pool hot-core on Graytide). STILL NOT SUPPORTED: (a) the report's "six bone teeth in a recessed jaw seam" — the v4 head-zone crop shows a slatted green grille (3–4 horizontal slats + 2 grey tip caps), zero teeth visible; (b) the report's carried-over "all feet now carry a tight dark contact patch… reads in the images" — objectively false in the v4 frames for Graytide (+73/+74 vs floor), Ratline (+69/+15), Bulwark (+62/+21), and weakened on Harrower foot 1 (−4); (c) the "swept manta planform" descriptor — the outline is still the 10-point faceted polygon. Documentation lag: the on-disk build report is still the v2/v3 report (v3 probe lines, v3 tris/KB in the manifest); the v4 changes live only in the generator header. | Either model the teeth visibly or amend the report; make the contact patches actually read (or amend the claim); update the build report/manifest to v4 numbers. |
| 3 | **Clarity & Communication** (20%) | **5.5** | All five remain distinct at a glance (hunched gaunt biped / snouted tall biped / legless hovering slab / wide slab-shouldered heavy / low scythe quadruped). v4 improved the Drifter's identity: the face (two emissive eyes) now sits on the front boss of the planform — the correct place for a manta's head — and the clean underside makes the hover read unambiguous. Unchanged residuals: the Drifter still reads faceted rhombus slab rather than swept manta (v3 delta 6, open); the Bulwark still reads lanky, not tank; the Ratline's snout still reads as stacked slats/grille, weakly reptilian (head-zone crop confirms: parallel green slats, flat grey tip caps, no scale/nostril/lip cues). | Sweep the Drifter outline into a true manta curve; rebalance the Bulwark stance; give the Ratline snout reptilian cues or at least visible teeth. |
| 4 | **Technical Quality** (15%) | **5.5** | Two real assembly/geometry defects are resolved at the source: the Ratline head-neck join (verified: no background sliver in any of the three turnaround panels, and the hero) and the Drifter underside (verified: one unbroken line in hero + three panels). Exports are lean and consistent (manifest: 2,184–7,308 tris, 65.7–187.0 KB per enemy); no render failures, no z-fighting, no broken textures in any viewed frame; scale shots consistent (Graytide clearly ~77% of the 1.8 m reference in the v4 scale shot; the reference figure reads as a blocky grey mannequin rather than a smooth capsule — a description-level note, not a defect). STILL MISSING: no in-engine/UE import shot, no console capture, no topology/wireframe capture; the v4 FBX tris/KB were not independently re-verified (manifest carries v3 numbers). | One UE import screenshot per enemy at 1:1 with the capsule reference + one topology capture; refresh the manifest with v4 numbers. |
| 5 | **Interaction & Depth** (10%) | **4.5** | Static assets — scored on inherent depth per rubric §2.5 (substitution noted). Depth is still designed, not accidental: per-enemy turn/scale/silh evidence, faces on all five (and now a correctly-placed Drifter face), real weapons on Ratline/Bulwark, emissive cores/eyes on all five, posed hunch on Graytide. No change in v4: no rig or animation (baked rest pose — disclosed), no baked texture/wear layer (procedural only, doesn't survive FBX — disclosed), and the weapons still don't resolve into parts at hero resolution. | One rigged idle pose per enemy (or at least one posed variant) and a baked material break-up layer per asset. |
| 6 | **Brand Fit** (5%) | **5.5** | Palette discipline held across the set (mint/sage/forest/oxblood, no purple gradients, no emoji, no slop); the AgX grade makes the set read more controlled and engineered than v3's Standard-clipped frames — the chrome Ratline legs and the hot floor pool no longer push it toward "uncontrolled render." No change in the deliverable's restraint (silh plates, direct report). | Consistent matte value discipline on the Ratline limbs would hold this at or above 5.5. |
| 7 | **First-Impression Impact** (5%) | **4.5** | The set still lands as a designed bestiary, not a blockout test; the Drifter's reveal is cleaner now (no underside lobe, face on the front boss) and the Ratline no longer has a floating head in the first three seconds. But no single frame is hero-grade yet: the Bulwark's glowing-block rifle, the Ratline's chrome legs + slab pistol, the floating-feet read on three of five enemies, and the Harrower's flattened grounding all sit in-frame. | One framed, unblown, defect-free hero shot per enemy — ideally the Drifter, since its reveal is the game's signature moment. |

**Weakest axes:** Truthfulness (5.0), Visual Craft (5.5), Clarity (5.5). The pattern improved: v3's failure mode was "the renders show geometry the report claims doesn't exist"; v4's is narrower — "the report claims contact detail the renders still don't show" (teeth, contact patches).

**Strengths, specifically:** both named geometry defects from v3 are verifiably closed at the source, not masked; the render grade is finally controlled (no hard-clipped pixels on three of four ground-contact heroes); the Drifter now has a face in the right place; five silhouettes, still five different animals; framing clean in every view; no regressions in eyes, weapons presence, or detached geometry; the evidence discipline (hero + turn + scale + silh per enemy) is intact.

---

## 2. PER-ENEMY NOTES

**Graytide — best of the five; the shins are fixed.** The v3 blown-white defect is closed: both shins hold tone with visible shading in the hero (and the scale shot); the floor pool holds a gradient. The kit's only clipped pixels (113) form one small hot core in the pool in front of the feet — a lighting note for the rig pass, not a body defect. Eyes: both alien almonds emissive, symmetric, intact. Face: the v3 "faint dark dash" mouth smudge is no longer visible on the full-res face crop — brow ridge, nasal slit, and chin plate only. Hunch, oversized cranium, clasped hands, framing: all intact, nothing cut. Detached parts: none. Scale shot: clearly ~77% of the 1.8 m reference (the reference now reads as a blocky mannequin shape rather than a smooth capsule — noted, not a defect). Residual: no dark contact patch under the feet (objective: feet sit +73/+74 above the local floor — inside the bright pool), so the grounding read is still soft; the v3 "present but weak" is now "washed into the pool."

**Ratline — head joined; the feet still float.** The named v3 defect is CLOSED: no background sliver at the head/neck junction in panel 1 (front), panel 2 (3/4), or panel 3 (profile), and the hero reads joined; the neck column visibly tapers into the skull. Dorsal ribbed spine: present and clearly lit in the profile panel. Eyes: emissive in all three panels + hero. Pistol: PRESENT; the profile turn panel now resolves a horizontal barrel, grip, trigger-guard loop, and a small glowing coil — the best weapon read in the kit — but in the hero it is still an abstract green slab. Teeth: the claimed "six bone teeth in a recessed jaw seam" remain invisible — the head-zone crop shows a slatted green grille (3–4 slats, grey tip caps), 0 teeth. Feet: **no distinct dark contact patch under either foot** (full-res crop + probe: +69/+15 vs floor; only a hairline shadow at the base) — the feet sit on the back edge of the bright pool and read floating. Legs: still read chrome/metallic (unchanged). No detached geometry; framing clean.

**Drifter — the underside is clean; the manta read is still only half-met.** The named v3 defect is CLOSED: the underside is one unbroken line in the hero and in all three turnaround panels; no dome, lobe, or fin protrudes below the baseline in any view. The head pod is now an in-plane front boss at the FRONT of the planform — the lowest point sits tangent to the shell bottom rather than hanging below it, and the two emissive eyes moved onto the boss (both intact, glowing, consistent across all panels). Dorsal core: segmented, intact, glowing in every view. Filaments: two trailing from the rear (visible in panels 2–3). No legs, no rods, no appendages under the body. Hover ellipse present; no blown pure-white areas (core/eyes glow without clipping). Residual: the planform is still a faceted angular polygon — straight edges, concave corners, vertical cut at the tip — so it reads as a flat faceted slab/rhombus more than a swept manta (v3 delta 6, open).

**Bulwark — face and plate still land; the rifle and the feet don't.** Visor slit: intact, horizontal, continuous in the hero and front-facing panels. Oxblood chest plate: still the focal point (most saturated, highest-contrast element). No detached geometry (v1's shard/hip-block/fragments: still gone). Rifle: PRESENT, two-handed, but still a compact glowing block with one short angular stub at hero resolution — a marginal improvement over v3's barrel-stub, not a resolved rifle (no distinguishable stock/grip/foregrip/muzzle). Feet: **no distinct dark contact patch under either foot** (full-res crop + probe: +62/+21 vs floor); the pool in front of the left foot holds a gradient (no hard clip in the full-res crop) but the feet still read floating over it. Silhouette: still top-heavy — wide slab pauldrons over thin tapered legs and small clawed feet; the "walking tank" read remains only half-met. The pauldron/upper-arm gap in the front view persists. No blown body pixels (0 ≥254 in frame).

**Harrower — strongest asset, but grounding took a partial regression.** Pose, framing, venom glow, and silhouette all read well: low, wide, forward-pitched quadruped, four digitigrade legs, two scythe forelimbs clearly distinct from the walking legs. Eyes: both almond emissives intact. Detached geometry: none. No blown pixels. Scythes: still flat angular plates, not curved blades with a defined cutting edge (v3 micro-delta, open). Dorsal spurs: still one flat pale triangle, not a ridge (v3 micro-delta, open). **Grounding regression (partial, pixel-verified):** v3 had four clearly dark contact patches (medians −20/−45/−42/−49 vs floor-mean); v4 has three (−42/−25/−30) plus one lost (−4 at the far-side front foot). The dimmed floor wash and AgX roll-off erased the per-foot patches on the left two feet; the creature still reads planted (vision pass 2 + pixel data agree), but the v3 strength is now 3/4 and the weakest patch is invisible. This costs Visual Craft, not a categorical fail.

---

## 3. CATEGORICAL CHECK

| Rule | Result | Finding |
|------|--------|---------|
| Any axis at 1.0? | **NOT TRIGGERED** | Lowest axis is 4.5 (Interaction & Depth, First-Impression). No catastrophic failure. |
| Fabricated metric / testimonial / citation / result? | **NOT TRIGGERED** | No fabricated numbers presented as results. The manifest reports only measurable quantities (tris, KB, dimensions — v3 numbers, not independently re-verified for v4 FBX). Several *descriptive* claims are not supported by the v4 renders (Ratline teeth; contact patches "read in-frame" on Graytide/Ratline/Bulwark; "swept manta" outline) — scored into Truthfulness at 5.0, not a fabrication of metrics, so no 1.0 hard rule. |
| Artifact will not load or render? | **NOT TRIGGERED** | All 20 PNGs exist and render; all five hero views, both turnarounds, and the scale shot were viewed. FBX import not independently verified (no in-engine shot) — gap reflected in Technical Quality. |
| Fewer than 5 screenshots? | **NOT TRIGGERED** | 20 PNGs submitted; 8 distinct images viewed (all five heroes + Ratline turn + Drifter turn + Graytide scale) plus 4 full-res region crops and objective pixel probes. Coverage gap disclosed: no in-engine import, console, or topology capture. |
| Scored what was not looked at? | **NO** | Every axis rests on viewed frames or pixel probes of viewed frames; no UNSCORED items this round. |

**Categorical result: no automatic ITERATE from a 1.0.** The ITERATE verdict stands on the 5.25 total alone.

**Lighting (qualitative only — formal bar PENDING-RIG):** the AgX grade visibly worked: consistent cool key / green rim across the set, no hard-clipped key highlights on shins or pools, emissives read self-lit with a soft bloom, and the dimmed floor wash gives the set a darker, more controlled look. Residual qualitative notes for the rig instrument: one hot core in the Graytide floor pool (113 px ≥254), foot-zone pools still brighter than the surrounding floor on all four ground-standing enemies (this is what erases the contact patches), and the Harrower's per-foot patches are now at the threshold of visibility. No lighting-criterion scores issued until the 13-criterion `rig_evidence.py` pass lands.

---

## 4. V3 NAMED-DELTA RECONCILIATION (by name — the round-4 acceptance checks)

| v3 named delta | v4 status | Evidence |
|---|---|---|
| **(1) Ratline head-neck seam** — extend the neck up into the skull; no background sliver at the head/neck junction in any turnaround panel | **CLOSED** | All three panels of `BESTIARY_Ratline_turn.png` examined per-panel: no background sliver in panel 1 (front), panel 2 (3/4), or panel 3 (profile); the neck column tapers into the skull with a continuous rim edge in the profile. Hero also reads joined. (Generator: neck top z 1.952 inside skull bottom 1.861.) |
| **(2) Drifter underside lobe** — head pod raised to an in-plane front boss, lowest point tangent to the shell bottom; underside silhouette one unbroken line in every panel plus the hero | **CLOSED** | `BESTIARY_Drifter.png` hero: single unbroken bottom edge, head boss tangent, no sub-baseline bump. All three `BESTIARY_Drifter_turn.png` panels: PASS — bottom edge one unbroken line, boss tangent rather than hanging. Eyes correctly relocated onto the front boss. Four independent views, zero sub-baseline geometry. |
| **(3) Blown whites + contact patches** — no pure-white clipping on Graytide's shins or the floor pools; dark foot contact patches actually reading in-frame on Ratline and Bulwark | **HALF CLOSED** | Blown whites: **CLOSED** — Graytide shins hold tone in all views (no body clipping); floor pools hold gradients; objective census: 0 px ≥254 on Ratline/Bulwark/Harrower heroes, 113 px on Graytide confined to one ~40×20 px pool hot-core. Contact patches: **OPEN** — full-res crops + pixel probes show no distinct dark patch under either foot of Ratline (+69/+15 vs floor) or Bulwark (+62/+21 vs floor); the feet read floating over the pools in the hero frames. Side effect: the same wash/grade change partially erased Harrower's previously crisp patches (3 of 4 remain clearly dark, 1 lost — a regression, not just a miss). |

**Non-regression sweep (per task):** emissive eyes intact on all five (Graytide 2 almonds; Ratline eye in hero + all 3 panels; Drifter 2 eyes on boss; Bulwark visor slit; Harrower 2 almonds) — **PASS**. Weapons present: Ratline pistol present (resolves in profile turn), Bulwark rifle present (still block+stub) — **PASS** (detail is a scored delta, not presence). No new detached geometry in any viewed frame — **PASS**. Silhouettes still distinct (five different animals) — **PASS**. One regression found: Harrower grounding, partial (above).

---

## 5. REMAINING DELTA LIST FOR BUILDERS (ranked by points-gained per effort)

1. **Make the contact patches actually read in-frame on Graytide, Ratline, and Bulwark** — and re-strengthen Harrower's far-side front foot (now −4 vs floor, effectively invisible). The v4 probes show the feet sitting +15 to +74 *above* the local floor: the painted dark patches are being erased by the pool the feet stand in, now that the surrounding floor is dimmed. Either darken the per-foot patch far below the pool's floor value, shrink the pool so the feet sit on darker floor, or re-aim the floor wash so the foot zone is the dark zone. Fixed = a visibly darker patch under each foot in the 720 px hero (probe Δ ≤ −25 vs local floor), on all four ground-standing enemies, all four feet. Expected: Visual Craft +0.5, Truthfulness +0.5 (the report's contact-patch claim becomes true).
2. **Give the two weapons readable part structure at hero resolution.** Ratline: the profile turn already resolves barrel/grip/trigger guard/coil — carry that detail into the hero angle (scale/orient the pistol so the long axis faces camera at 3/4). Bulwark: resolve stock/grip/foregrip/muzzle (currently a block + stub). Fixed = at 720 px hero, a viewer can name the parts without the turnaround. Expected: Visual Craft +0.5, Clarity +0.5.
3. **Update the build report and manifest to v4.** The on-disk `ENEMY_V2_BUILD_REPORT.md` and `bestiary_manifest.json` still carry v2/v3 numbers (probe lines, tris/KB) that no longer match the v4 frames. Regenerate them from the v4 run so the probe lines, tris, and KB describe the files that exist. Expected: Truthfulness +0.5.
4. **Ratline teeth — model them or amend the report.** The "six bone teeth in a recessed jaw seam" remains invisible (slatted grille in the v4 head crop). Either give the jaw seam visible teeth or change the report line. Expected: Truthfulness +0.5, Clarity +0.5.
5. **Sweep the Drifter outline into a true manta planform** (replace the 10-point faceted polygon with a continuous curve; remove the concave corner notches and the vertical cut at the tip). Expected: Clarity +0.5, Visual Craft +0.5.
6. **In-engine proof:** one UE import screenshot per enemy at 1:1 with the capsule reference, plus a topology/wireframe capture (closes the manifest-vs-v4-FBX verification gap). Expected: Technical Quality +0.5.
7. **Rebalance the Bulwark's stance** — widen the legs/feet or lower the crotch so the side view reads heavy and planted, not a slab on sticks. Expected: Clarity +0.5.
8. **Deliver the depth layers the report admits are missing:** one rigged idle pose per enemy (or at least one posed variant) and a baked material break-up (decal/wear/roughness) per asset. Expected: Interaction +1.0, Visual Craft +0.5.
9. **De-chrome the Ratline's legs** (matte value discipline on limbs). Expected: Visual Craft +0.5, Brand Fit hold.
10. **Micro-cleanup:** Harrower scythes are flat plates (curve the cutting edge) and the dorsal spurs are one flat triangle (make it a ridge); Bulwark pauldron/upper-arm gap in the front view; the 113 px hot core in the Graytide floor pool (for the rig pass); the scale reference reads as a blocky mannequin rather than a capsule (either is fine, but the report should say which one it is). Expected: Visual Craft +0.5 across the set.

**Cheapest path to 6.2:** items 1–3 are the short board — contact patches (fixes a visible defect AND makes the report true), weapon parts, and a v4-accurate report. v3's math lands the kit at ~5.25 today; items 1–3 at full value reach ~6.15, and item 4 or 5 closes the remaining 0.05–0.15. Items 1 and 3 together are the difference between "the renders show the design" and "the design, the renders, and the report all agree."

---

**VERDICT: ITERATE** — weighted total **5.25 / 7.0** (bar 6.2, gap 0.95; delta from v3 **+0.40**, no rounding). No categorical fail. **v3 named deltas: (1) Ratline head-neck seam — CLOSED; (2) Drifter underside lobe — CLOSED; (3) blown whites + contact patches — HALF CLOSED** (blown whites closed; Ratline/Bulwark contact patches still not reading in-frame). One regression found and named: Harrower grounding, partial (3 of 4 patches remain, 1 lost).
