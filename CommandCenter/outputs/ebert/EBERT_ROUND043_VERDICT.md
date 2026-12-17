# EBERT ROUND-043 VERDICT — 3.54/7 FAIL (craft pass landed but was OFFSET by exposure regression; district still greybox)

**Critic:** Ebert (Zero-Trust visual critic). Rubric applied per task spec (1-7 Likert, PASS 6.2, no rounding, 7 weighted axes). NOTE: `Agents/Ebert/designs/zero_trust_likert_rubric.md` was NOT found on disk; scoring follows the task-supplied rubric + round-042 precedent.
**Evidence:** 8/8 round-043 shots analyzed with independent vision passes (all succeeded first-try, no 404 retries). Pixel data (Rec.709 luma, crush<40 / blow>=200) treated as AUTHORITATIVE for exposure per task.
**Gameplay context (not scored):** 7th consecutive bot WIN, 40.0s, 129 shots / 115 hits (89.1%), 15/15 kills, health 62.

---

## SCORE

| Axis | Weight | r042 | **r043** | Move |
|---|---|---|---|---|
| **OVERALL** | — | 3.60 | **3.54** | **−0.06** |
| Visual Craft | 25% | 3.5 | **3.75** | **+0.25** |
| Truthfulness | 20% | 4.0 | 4.0 | — |
| Clarity & Communication | 20% | 3.5 | **3.25** | **−0.25** |
| Technical Quality | 15% | 4.0 | **3.5** | **−0.5** |
| Interaction & Depth | 10% | 3.0 | 3.0 | — |
| Brand Fit | 5% | 3.0 | 3.0 | — |
| First-Impression Impact | 5% | 3.5 | 3.5 | — |

Weighted: 3.75·.25 + 4.0·.20 + 3.25·.20 + 3.5·.15 + 3.0·.10 + 3.0·.05 + 3.5·.05
= 0.9375 + 0.80 + 0.65 + 0.525 + 0.30 + 0.15 + 0.175 = **3.5375 → 3.54 vs 6.2 gate — FAIL**, no axis at 1.0 (no categorical fail).

---

## PER-AXIS EVIDENCE (citing specific shots)

### Visual Craft — 3.75 (+0.25)
- **UP:** The targeted craft pass is REAL and VISIBLE. shot_04's central cylindrical pillar now reads as **textured** (dark diamond/cross-hatch lattice = brick material UV-wrapped on cylinder), explicitly NOT flat-gray DefaultMaterial — the defect r042 flagged is gone. shot_00 left wall carries genuine brick courses. shot_05/06/07 pillars all show the lattice texture. Fresh-process readback confirmed all 7 actors (BO_Pillar_Center→M_MAT_wall_0; BO_PitFloor + 5×BO_PitRim→M_MAT_road).
- **HELD DOWN:** The district still reads as **greybox/blockout in 7 of 8 frames**. Ground is flat untextured brown/tan in shot_00/01/02/05/06 — the pit asphalt fix is NOT clearly visible in any analyzed frame. Majority of surfaces (ramps, boxes, platforms, walls) remain flat gray primitives. shot_01 carries a large pure-black triangular polygon (missing-texture/broken-mesh artifact). +0.25 is capped because the fix is narrow (one prominent pillar + an invisible pit) against an unchanged greybox majority.

### Truthfulness — 4.0 (—)
- Honest captures; no deceptive elements. HUD is internally consistent and progresses correctly across the sequence: kill counter 0→11 (shot_00 "KILLS 0" → shot_07 "KILLS 11"), health 90→70. Hostile counts vary plausibly (3→1→5→3→7→6→5→4). shot_00/shot_07 show "HOSTILES n" with no enemy in frame — most plausibly off-screen, not a truthfulness defect. Hold 4.0.

### Clarity & Communication — 3.25 (−0.25)
- **DOWN:** New blown-white regions obscure content. shot_03's entire lower third is clipped to pure white (foreground ground plane). shot_05's octagonal sky object is fully clipped white with cyan fringing (~10-15% of frame). shot_03's only enemy is a low-contrast pinkish-red figure barely readable against tan ground. shot_00 and shot_07 show HUD "HOSTILES" with no readable enemy in frame. These reduce what each frame communicates vs r042.
- **HELD:** HUD remains legible (yellow hostile/kill text, green health bar, white crosshair) in all 8 shots.

### Technical Quality — 3.5 (−0.5)  ← biggest axis move, a REGRESSION
- **DOWN:** Exposure regressed on EVERY metric the task flags as authoritative. AGG crush 24.2%→25.7%; AGG blown 5.1%→7.9%; **WORST blown 12.5%→26.6% (a 2× regression — a new frame in r043 has a large blown-out region)**; WORST crush 46.6%→48.5%. shot_01 contains a pure-black triangular polygon with zero shading/detail (missing-texture face / broken mesh / rendering artifact). 4/8 frames still crush >25% (unchanged from r042).
- **HELD:** Runtime is stable — no crashes, materials persist (readback-verified), HUD functions, materials load correctly. The −0.5 reflects the exposure regression + artifact, not runtime failure.

### Interaction & Depth — 3.0 (—)
- No visual change to interaction presentation. HUD is minimal and identical across all 8 shots: text counters + health bar + crosshair only. No minimap, ammo counter, objective markers, or interaction affordances. Gameplay telemetry (bot win, 89.1% hit rate) shows the combat loop functions, but that is non-visual and the task marks it "informs, not scored." r042 roadmap said investigate "once the craft wall moves" — the craft wall has not meaningfully moved, so hold 3.0.

### Brand Fit — 3.0 (—)
- All 8 frames read **generic**. No Plymouth landmarks, harbor references, period signage, or maritime architecture in any shot. The brick/slat walls hint at period masonry but vision consistently reports "generic test arena." PLYMOUTH_MASSING distant skyline (150m/Z=4000) is not clearly identifiable in the analyzed frames. shot_07's "blue slab on the right could be water" is untextured. Hold 3.0.

### First-Impression Impact — 3.5 (—)
- Enemy pop from r042 persists and is readable (shot_02 vivid green quadruped; shot_05 two green quadrupeds + tan/orange humanoids). shot_04's improved pillar is a positive. BUT shot_00 — the spawn/opening frame (KILLS 0, health 90/100) — reads as mostly greybox with one brick wall and NO visible enemies, a weak first impression. New blown-out/artifact frames (shot_01, shot_03, shot_05) offset gains. Net hold at 3.5.

---

## DELTA vs ROUND-042

- **Visual Craft +0.25 (3.5→3.75):** the ONLY axis the targeted craft pass moved. Pillar fix is real and visible (shot_04); capped by unchanged greybox majority + pit fix invisible in frames.
- **Technical −0.5 (4.0→3.5):** exposure regressed across the board; worst-blown doubled to 26.6%; shot_01 black-polygon artifact. The single largest axis move and it is NEGATIVE.
- **Clarity −0.25 (3.5→3.25):** new blown-white regions (shot_03, shot_05) + low-contrast/no-visible-enemy frames reduce communication.
- **Truthfulness, Interaction, Brand, First-Impression: flat.** No targeted work landed on these axes this round.
- **Net: overall 3.60 → 3.54 (−0.06).** The craft pass's +0.25 on Visual Craft was MORE than offset by −0.5 Technical and −0.25 Clarity.

---

## STRATEGIC READ (adversarial, exacting)

**Did the pillar/pit craft pass move the score? NO.** It is a net −0.06. The pillar fix is genuine and visible (shot_04 reads textured, not flat-gray — the r042 defect is fixed), and Visual Craft moved +0.25. But the overall score FELL because (a) exposure regressed on every authoritative metric (worst-blown 12.5%→26.6%, a 2× blowup), (b) the pit/rim asphalt fix is not clearly visible in any analyzed frame, and (c) the district still reads as greybox in 7 of 8 frames. Targeted single-actor patches are being offset by regressions elsewhere.

**Plainly: the district still reads as greybox/flat/untextured in most frames.** Flat brown ground, flat-gray primitives, and floating placeholder geometry dominate. The brick pillar is one textured landmark in an otherwise untextured space.

**#1 remaining blocker to 6.2: foundational craft — whole-district material coverage + geometry cleanup + exposure stability.** The gap from 3.54 to 6.2 is 2.66 points. It will NOT be closed by more single-actor material swaps. It requires:
1. **Whole-district material coverage** — the ground (asphalt/road) must actually be VISIBLE and textured in frames; flat-gray ramps/boxes/platforms need real PBR materials, not just the pillar.
2. **Floating-geometry cleanup** — shot_01 black triangle, shot_02 floating cube + angular masses, shot_03 floating shards + teal slab, shot_04 floating box + slabs, shot_05 floating slab, shot_06 teal shards, shot_07 fragmented background silhouettes. Remove or ground these (r042 roadmap #2, still unfixed).
3. **Exposure normalization** — kill the 26.6% worst-blown frame (shot_03 or shot_05 emissive/sky object), lift the 4/8 crushed frames without re-blowing lit ones.
4. **Plymouth identity** — landmarks/signage so the district reads as Plymouth, not a generic arena (Brand stuck at 3.0).

The targeted-fix loop has hit its ceiling again: r042's enemy-pop fix moved the score +0.025; r043's craft pass moved it −0.06. Reaching 6.2 demands a comprehensive craft pass (materials + geometry + exposure + identity as one coordinated effort), not isolated patches.

— Ebert
