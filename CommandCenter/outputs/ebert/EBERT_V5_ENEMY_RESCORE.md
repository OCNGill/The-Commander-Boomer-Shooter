# EBERT V5 ENEMY KIT RE-SCORE — 2026-12-31 (night mission)

**Artifact:** `Tools/blender/out_bestiary_v5/` (5 FBX + 5 hero renders + turnaround/scale/silhouette plates + manifest + build report)
**Type:** Game enemy kit (static renders + manifest telemetry) — X-COM-derived, modernized
**Audience/purpose:** In-engine enemy roster for The Commander Boomer Shooter; Ebert gate 6.2/7
**Scorer:** EBERT (zero-trust critic, independent). Builder self-assessment inadmissible — renders, manifest and direct pixel measurement only.
**Rubric:** `Agents/Ebert/designs/zero_trust_likert_rubric.md` v1.0 (immutable)
**Prior baselines:** `EBERT_V4_ENEMY_VERDICT.md` (4.7), `EBERT_V4_RETUNE_RESCORE.md` (5.1). Delta requested vs **5.1**.

---

## 0. HEADLINE

**The two targeted geometry deltas (#3 Harrower scythes, #8 Graytide hands) LANDED.** But the v5
render set **regressed the lighting rig** back to the pre-retune profile, undoing the +0.4 the rig
retune earned. Net: the kit does **not** advance over 5.1 — it slips slightly, because the artifact
being scored (the renders) is worse-lit than the 5.1 baseline even though the geometry is better.

**Geometry improved; the render set's lighting regressed. The scored unit nets below baseline.**

---

## 1. Evidence set (≥5 screenshots + manifest + direct pixel audit)

| # | Evidence | Path | Viewed |
|---|---|---|---|
| 1 | Harrower hero | out_bestiary_v5/BESTIARY_Harrower.png | vision ✓ |
| 2 | Graytide hero | out_bestiary_v5/BESTIARY_Graytide.png | vision ✓ |
| 3 | Ratline hero | out_bestiary_v5/BESTIARY_Ratline.png | vision ✓ |
| 4 | Drifter hero | out_bestiary_v5/BESTIARY_Drifter.png | vision ✓ |
| 5 | Bulwark hero | out_bestiary_v5/BESTIARY_Bulwark.png | vision ✓ |
| + | Harrower turnaround (2nd angle, delta verify) | BESTIARY_Harrower_turn.png | vision ✓ |
| + | Graytide turnaround (2nd angle, delta verify) | BESTIARY_Graytide_turn.png | vision ✓ |
| + | Manifest telemetry | bestiary_manifest.json (tris, emissive, contact, bottom5) | audited ✓ |
| + | Build report | ENEMY_V2_BUILD_REPORT.md (v5) | audited against renders ✓ |
| + | **Direct pixel measurement** | PIL luma probe of all 5 heroes + the 5 retuned v4 heroes | measured ✓ |

Triangle counts cross-checked vs the v4 parity record: Graytide 7308 (+0), Ratline 5764 (+0),
Drifter 2184 (+0), Bulwark 5216 (+0), **Harrower 6572 (+320)** — the +320 is exactly the 4 new
joint spheres delta #3 designed (v4 Harrower was 6252). The other four are topology-identical to v4,
as stated. **Any score movement on Ratline/Drifter/Bulwark is therefore rig/lighting, not geometry.**

---

## 2. DECISIVE FINDING — the v5 renders regressed the rig retune (measured, not inferred)

The task framing said v5 used "the same reveal rig as the v4 scored renders." **It did not.** The v5
renders were regenerated with `bestiary_build.py`, whose rig is the **original** profile:
`setup_world(0.10)` (near-black) + a **700 W `reveal_cast`** spot (bestiary_build.py:775, :846; the
v5 manifest itself states "700 W near-vertical reveal_cast spot"). The retune — navy world
`(0.05,0.065,0.085)`, 45 W under-spot — lives in a **separate** script
(`bestiary_v4_rig_retune.py`) that was **never folded back into the generator**. Every fresh v5
generation therefore reverted to the blown-pool / crushed-black rig.

Direct pixel measurement (luma, top-20% rows = background; bottom-5% rows = floor):

| Subject | v5 top20 | v5 bot5_max | v4-retune top20 | v4-retune bot5_max |
|---|---|---|---|---|
| Graytide | **1.0 (pure black)** | **221 (blown)** | 90.3 | 166 |
| Ratline | **1.0** | **231 (blown)** | 99.8 | 173 |
| Drifter | **1.0** | 48 | 121.4 | 214 |
| Bulwark | **1.0** | **231 (blown)** | 86.6 | 162 |
| Harrower | **1.0** | **227 (blown)** | 98.6 | 217 |

The retune bar was `clip_frac < 0.005 AND background ≥ 40 AND floor in band` (it passed 3/3 on all
five). **v5 fails the background ≥ 40 bar on 5/5** (top-20% luma = 1.0, a pure-black void) and shows
blown floor pools (bot5_max 221–231) on 4/5. Vision independently confirms on every hero: "crushed
black void," "blown-out pool of light," "over-exposed shin." Two independent lines of evidence agree.

**This is the single largest fact in the v5 set.** The rig retune was worth +0.4 (4.7 → 5.1); the v5
render set gives most of it back. The geometry deltas are real, but they are being scored on frames
that re-opened the exact defect class the retune closed.

---

## 3. Prior-fix tracking (rubric §4.9 — every prior fix marked)

| # | Prior fix | Status | Evidence |
|---|---|---|---|
| 1 | **Rig retune** (kill blown pools + crushed blacks) | **REGRESSED** | v5 renders use the original 700 W / world-0.10 rig; measured top20=1.0 (5/5) + blown pools (4/5). See §2. |
| 2 | Contact patches readable | PARTIALLY REGRESSED | Pools return and wash the contact area on Graytide/Ratline/Bulwark/Harrower; contact probes still present in manifest but the blown floor steals the read. |
| 3 | **Harrower floating fragments** | **FIXED (LANDED)** | Hero + turnaround: scythe forelimbs are continuous sphere-bridged chains, blade roots embedded, all 4 legs connected, no detached triangle / mis-oriented plates. tris 6572 = +320 (4 joint spheres) as designed. |
| 4 | Drifter tab + filament | FIXED (geometry) — but see new finding | Planform clean; however the v5 Drifter frame reads unanchored/floating with a disconnected black band (§6). |
| 5 | **Ratline eyes unreadable** | **CARRIED (not attempted)** | Hero: still a faint single cyan glint, not a readable pair. Head-socket redesign not done (two prior surgeries failed; correctly stopped). |
| 6 | **Bulwark chest panel flat plastic** | **CARRIED** | Hero: rust-red chest still reads flat/matte plastic, off the metal family. |
| 7 | **Bulwark visor vs almond** | **OPEN — Commander judgment** | Hero: still a horizontal emissive visor bar. Unchanged, awaiting Commander call. |
| 8 | **Graytide weapon-hand fusion** | **FIXED (LANDED)** | Hero + turnaround: clear negative space between hands and belly, fingers point forward in profile, no weapon, `has_weapon=false`. tris 7308 (+0). |
| 9 | Generator lineage | OPEN | v5 built from `bestiary_build.py`; the retune rig was not merged in (§2 root cause). |
| 10 | **Build-report truthfulness pass** | **NOT CLOSED for v5** | The v5 build report describes a 640 W-cast / 260 W-floor-wash / "even ellipse, no bright foreground pool" rig that does **not** match the actual 700 W / black-world renders it ships; and claims Harrower "emissive eyes / venom glow" while the manifest measures `emissive_px=0` (§6). |

**Regressions: #1 (rig) and #2 (contact read) are regressions vs the 5.1 baseline and cost points.**
#3 and #8 are genuine FIXED. #5/#6 carried, #7 open, #10 not closed.

---

## 4. Scores (independent, pre-total)

| Dimension | Weight | 5.1 prior | v5 now | Contribution | Note |
|---|---|---|---|---|---|
| Visual Craft | 0.25 | 5.5 | **5.25** | 1.3125 | Geometry is the cleanest yet (fragments + fusion gone), but blown pools / crushed blacks / Graytide shin clip are finish-level regressions a designer would wince at. |
| Truthfulness | 0.20 | 4.5 | **4.50** | 0.9000 | Manifest telemetry honest+measured; but v5 build report overclaims the rig and Harrower emissive (§6). No gain; the rig-description mismatch is a new overclaim. |
| Clarity & Communication | 0.20 | 5.0 | **4.75** | 0.9500 | Harrower outline + Graytide midsection now read clean (+); but blowouts steal the eye on 4/5, Drifter reads unanchored, Ratline eyes still dim, Bulwark crotch cluster persists (−). |
| Technical Quality | 0.15 | 5.5 | **4.75** | 0.7125 | Probe pipeline + manifests still solid; but rig calibration regressed to the v3/v4-original failure class (blown pools + crushed blacks), plus Graytide whole-frame clip 0.0002. |
| Interaction & Depth | 0.10 | 5.0 | **5.00** | 0.5000 | Static-substitute per rubric §2.5; pose narrative + reveal-rig layering unchanged. |
| Brand Fit | 0.05 | 5.5 | **5.50** | 0.2750 | Restrained X-COM industrial palette; Bulwark rust panel remains the off-palette note. |
| First-Impression Impact | 0.05 | 5.0 | **4.75** | 0.2375 | Subject no longer reliably leads the first 3 s — blown pools / black void pull the eye on 4/5, as in the 4.7 era. |
| **TOTAL** | 1.00 | 5.1 | | **4.8875 → 4.89** | |

---

## 5. Verdict

**ITERATE — 4.89/7** (bar 6.2; gap 1.31; no categorical 1.0 axis).

**Delta vs the 5.1 baseline: −0.24 (a regression).** The two geometry deltas landed and are real
gains, but the render set was regenerated on the **old** rig, giving back most of the +0.4 the retune
earned. Honest read: **the builder's geometry work succeeded; the render pipeline regressed.** The kit
cannot clear — let alone approach — the bar while the frames it is scored on re-open the blown-pool /
crushed-black defect class.

No manufactured hope: the deltas did what they were asked. The rig did not.

---

## 6. New defects spotted in the v5 renders

- **Global rig regression (dominant):** pure-black crushed backgrounds 5/5 (top-20% luma = 1.0) and
  blown-out floor pools 4/5 (Graytide, Ratline, Bulwark, Harrower; bot5_max 221–231). Measured §2.
- **Graytide shin clipping:** the only subject with nonzero whole-frame clip (0.0002); the right lower
  shin blows to pure white in the hero. The turnaround shows the lower shins reading as separate
  emissive-white tubes and a **bulbous heel protrusion that does not connect cleanly** to the limb —
  possible new modeling artifact; verify before the next pass.
- **Drifter unanchored:** the v5 frame reads as a craft on a hovering slab split from the ground by a
  band of pure black; the soft shadow blob on the lower plane does **not** align with the craft, and
  the dorsal emissive is largely blown (form lost). Reads floating-unanchored — the v4-original defect.
- **Harrower emissive discrepancy (truthfulness):** the build report's silhouette text claims "venom
  glow" and "emissive eyes," and vision sees glowing eyes in-frame, but the manifest measures
  `emissive_px = 0`. Either the eyes are rig-lit (not emissive) or the probe is wrong — reconcile.
- **Bulwark crotch cluster persists:** hands + pelvis still converge into a muddled lower-torso blob.
- **Ratline left hand:** reads with a visible gap from the forearm end (detached-hand read), minor.

---

## 7. What remains between here and 6.2 (honest gap list, points-gained per effort)

1. **Re-apply the retuned rig to the v5 renders — and fold it into the generator.** The retune
   (`bestiary_v4_rig_retune.py`: navy world, 45 W under-spot, softer key) was never merged into
   `bestiary_build.py`, so v5 reverted to 700 W / world-0.10. **This is the biggest single lever
   (~+0.4) and is LOW effort — a re-render, no geometry change.** Merge the retune into the generator
   so fresh builds stop regressing. *This alone is the difference between 4.89 and ~5.3.*
2. **#5 Ratline head/eye redesign** — real sockets + readable eyeballs at render scale (two prior
   surgeries failed; this is a redesign, not a third poke). Gain: Clarity +0.25, Truth +0.5 (via #10).
3. **#6 Bulwark chest material** — rebind the rust panel to the armor/metallic family or make it a
   deliberate two-tone. Gain: VC/Brand +0.25. LOW effort.
4. **#7 Bulwark visor-vs-almond** — COMMANDER judgment (visor may be intentional for the heavy type).
   Gain: Truth/Clarity +0.25 if changed.
5. **#10 Align the v5 build report to the actual renders/rig** — the report describes a rig that did
   not produce these frames and overclaims Harrower emissive. Gain: Truth +0.5. LOW effort.
6. **Drifter grounding** — align the hover shadow to the craft and recover dorsal form (kill the blow,
   tie the slab to the ground plane). Gain: VC/Clarity.
7. **Graytide shin clip + heel artifact** — stop the shin blowing to white and resolve the heel bulb.
   Gain: VC.

**Path:** #1 alone ≈ 5.3. #1 + #2/#3/#6/#10 ≈ 5.8–6.1. The kit clears 6.2 only if the **rig is fixed
first** (it is the cheapest, highest-yield item and is currently a regression) **and** the remaining
geometry/material/report deltas close. Re-score on resubmission marks every prior fix
FIXED / NOT FIXED / REGRESSED — regressions (#1, #2 here) cost points, they do not merely fail to gain.

---

*Scoring notes: 5 hero renders + 2 turnarounds viewed via vision_analyze; manifest + build report
audited; direct PIL luma measurement of all 5 v5 heroes and the 5 retuned v4 heroes (§2) is the
grounding for the rig-regression finding. No rounding — weighted sum 4.8875 reported as 4.89.
Builder self-assessment not used for scoring. Only this verdict file was written; no code, renders,
manifests or other docs were modified.*
