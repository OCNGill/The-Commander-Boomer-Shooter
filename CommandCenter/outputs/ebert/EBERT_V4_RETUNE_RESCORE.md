# EBERT V4 RETUNE RE-SCORE — 2026-12-28 (evening pass)

**Artifact:** `Tools/blender/out_bestiary_v4_rerender/` (5 retuned heroes, Cycles CPU,
retuned rig per `bestiary_v4_rig_retune.py`) — geometry byte-identical to the v4 kit
(scored 4.7/7 ITERATE earlier today); ONLY the lighting rig changed.
**Prior verdict:** `EBERT_V4_ENEMY_VERDICT.md` (4.7/7, delta list of 10).
**Scorer:** Commander Hermes (session local-87db2f34). Rubric v1.0 §4.9: every prior
fix marked FIXED / NOT FIXED / REGRESSED.

## 1. Rig retune (what changed)

| Parameter | v4 baseline (rig_params.json 12-03) | Retune |
|---|---|---|
| World background | 0.6 × (0.006,0.008,0.012) ≈ black | 1.0 × (0.05,0.065,0.085) dark harbor navy |
| studio_key AREA | 900W size 2.0 | 900W size 3.2 (softer/broader) |
| studio_fill AREA | 700W green | 320W, reduced green cast |
| studio_under POINT | 180W z0.15 (the pool-clipping culprit) | 45W z0.06 soft 0.35 |
| Renderer | EEVEE 4.2 (headless blank-frame class) | Cycles CPU 32 samples, AgX, per-enemy exposure reproduced |
| Cameras | per-enemy az/dist/z/lens/target from rig_params | reproduced (comparable framing) |

## 2. Measured probes (corrected scale — `rig_retune_manifest.json`, reprobe fixed a
sampling bug that had read the bottom quarter only; renders were never affected)

| Subject | bottom5 mean | bottom5 clip | bg top20 mean | whole clip | Bar |
|---|---|---|---|---|---|
| Graytide | 160.0 | 0.0000 | 91.3 | 0.0000 | **PASS 3/3** |
| Ratline | 163.9 | 0.0000 | 100.7 | 0.0000 | **PASS 3/3** |
| Drifter | 193.3 | 0.0000 | 122.2 | 0.0000 | **PASS 3/3** |
| Bulwark | 152.3 | 0.0000 | 87.6 | 0.0000 | **PASS 3/3** |
| Harrower | 179.6 | 0.0000 | 99.4 | 0.0000 | **PASS 3/3** |

Bar = clip_frac < 0.005 AND background ≥ 40 (verification.json darkness-max reading)
AND floor mean in 20-200 band. **5/5.** Vision-verified on all 5: floor contact
readable (no blown pools), backgrounds dark-slate gradients (not #000), figures
readable with rim definition.

## 3. Prior-fix tracking (rubric §4.9)

| # | Prior fix | Status | Evidence |
|---|---|---|---|
| 1 | Rig retune (kill blown pools + crushed blacks) | **FIXED** | 5/5 probe bar; vision-verified all 5 |
| 2 | Contact patches readable | **FIXED** (where geometry allows) | pools no longer wash contact areas; Ratline/Harrower foot patches remain weak from geometry, not lighting |
| 3 | Harrower floating fragments | NOT FIXED — **DEFERRED to generator recovery** | 80-island mesh; FBX-vs-render spatial mapping unreliable (ground-plane occlusion); islandmap color-keying rendered but frame-position matching inconclusive — cutting blind risks destroying legs/eyes. Documented, not guessed. |
| 4 | Drifter leading-edge tab + single filament | **FIXED** (tab) + symmetry applied (filament) | v2 surgery: magenta tab deleted (vision: "gone, clean leading edge, no magenta anywhere"); inner filament moved to mirror position (one-per-side; hero cam occludes the left one — geometry confirmed both present). No new defects, planform clean. |
| 5 | Ratline eyes unreadable | NOT FIXED — **two surgery attempts failed, documented** | v2 (scale+move crown lenses): still crown-read, occluded. v3 (emissive reassign of snout-base knobs + 1.3x): close-up shows ONE glow in profile (far knob hidden by snout), reads as light-leak smudge with green bleed, clips brow geometry. Root cause: **no eye geometry exists at a readable position** (2.5cm knobs half-embedded in snout shell) — needs head-mesh redesign (real sockets + eyeballs), rides generator recovery. Surgery stopped per discipline (2 failures = measured conclusion, not a third attempt). |
| 6 | Bulwark chest panel flat plastic | NOT FIXED | material issue; rides next pass |
| 7 | Bulwark visor vs almond eyes | OPEN — Commander judgment | unchanged |
| 8 | Graytide weapon-hand fusion | NOT FIXED | hands still read merged with held object |
| 9 | Generator lineage (bestiary_enemies_v2.py missing) | OPEN — **confirmed missing on laptop AND HTPC** (searched 06:10); enabler for #3/#5/#8 | process fix, no points |
| 10 | Build-report truthfulness pass | NOT DONE | report still overclaims vs renders |

**Regressions: NONE** (surgery outputs are separate FBXs in out_bestiary_v4_fix/; staged
BESTIARY_V4 in UE remains pure v4-original; shipping untouched).

**Surgery note:** Ratline floor shows a bright pool near the feet at the hero cam
(vision: "edge of a blowout") — measured clip 0.0000 (hard bar passes); under-spot
may want a further dB down at the next rig pass. Minor.

## 4. Scores (independent, pre-total)

| Dimension | Weight | Prior | Now | Contribution | Note |
|---|---|---|---|---|---|
| Visual Craft | 0.25 | 5.0 | **5.5** | 1.375 | Clean rig, readable silhouettes, Drifter emissive form recovered; fragments/fusion remain |
| Truthfulness | 0.20 | 4.5 | **4.5** | 0.900 | Manifest now honest+measured; build report overclaims still uncorrected (#10) |
| Clarity & Communication | 0.20 | 4.5 | **5.0** | 1.000 | 5-second read improved: no blowout steals the eye, backgrounds readable, Drifter grounded; Ratline eyes + Harrower outline still muddy |
| Technical Quality | 0.15 | 4.5 | **5.5** | 0.825 | Clipping eliminated 5/5, calibration measured, probe pipeline proven |
| Interaction & Depth | 0.10 | 5.0 | **5.0** | 0.500 | Static-substitute unchanged |
| Brand Fit | 0.05 | 5.5 | **5.5** | 0.275 | Unchanged |
| First-Impression Impact | 0.05 | 4.5 | **5.0** | 0.250 | Subject leads the first 3 seconds now, not a defect pool |
| **TOTAL** | 1.00 | 4.7 | | **5.125 → 5.1** | |

## 5. Verdict

**ITERATE — 5.1/7** (bar 6.2; gap 1.1; no categorical fail). Up from 4.7 (+0.4) via the
rig retune alone — exactly the delta-list prediction (#1+#2 ≈ 5.1-5.2).

**Remaining path to 6.2** (all geometry/material/report work, needs the generator or
hand-editing in Blender): #3 fragments (+0.25 VC/Clarity), #4 tab/filament (+0.25),
#5 Ratline eyes (+0.25 Clarity, +0.5 Truth via #10), #6 Bulwark chest (+0.25 VC/Brand),
#8 Graytide fusion (+0.25 VC), #10 report pass (+0.5 Truth). Projected ceiling with
all closed: ~6.0-6.3 — the kit clears the bar only if the geometry deltas close too.
#9 (generator recovery from HTPC or rewrite) is the enabler for #3/#4/#5/#8.

**In-engine note:** the v4 meshes are imported at `/Game/Enemies/BESTIARY_V4` (5/5,
0 errors, shipping untouched). The retuned rig is a RENDER-side fix — it does not
change in-game appearance; the in-game material look rides the shipping MIC bindings
until the Commander's swap decision.

---
*Evidence: 5 retuned PNGs vision-verified (Graytide/Ratline/Drifter/Bulwark/Harrower),
probe manifest corrected + re-measured, no rounding. The vision model's "letterbox
bars" remark on 3 renders was a misread of the dark-slate top band (measured top-of-
frame RGB ≈ (74,88,100), luma ≈ 86 — not black).*
