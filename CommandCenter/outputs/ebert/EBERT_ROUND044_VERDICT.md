# EBERT ROUND-044 VERDICT — 3.39/7 FAIL (night pass did NOT land in the frames; fixtures gate PASSES narrowly; exposure bar still missed 7/8)

**Critic:** Ebert (Zero-Trust visual critic). Rubric per `Agents/Ebert/designs/zero_trust_likert_rubric.md` (read in full this round; found on disk). 1–7 Likert, PASS 6.2, no rounding, 7 weighted axes.
**Evidence:** 8/8 v7 shots at `CommandCenter/outputs/nightshift/main_shots/v7_night_ae_shots/HighresScreenshot00000..7.png` analyzed with independent vision passes (8/8 succeeded). Pixel metrics **independently recomputed** from the PNGs (Rec.709 luma, crush<40 / blow>=200): all 8 rows match `pixel_metrics_v7_night.json` within rounding — the scored set is the on-disk v7 files. Sky color probed objectively per frame (RGB band probes, sky + horizon + ground).
**Runtime evidence:** console markers quoted per task and corroborated on disk: `NIGHT_HANDOFF_2026-12-31.md` line 53 ("log marker 'Level fixes applied: 32 changes' every round") and `LEDGER.md` (won=1 entries). NOTE: the only packaged-round logs present in this machine's `%TEMP%` are from Dec 28 ("31 changes", won=0) — tonight's Main-node log was not found locally; the quoted markers are admitted as cited, not independently re-read.

---

## SCORE

| Axis | Weight | r043 | **r044 (v7)** | Move |
|---|---|---|---|---|
| **OVERALL** | — | 3.54 | **3.39** | **−0.15** |
| Visual Craft | 25% | 3.75 | **3.50** | **−0.25** |
| Truthfulness | 20% | 4.00 | 4.00 | — |
| Clarity & Communication | 20% | 3.25 | **3.00** | **−0.25** |
| Technical Quality | 15% | 3.50 | **3.25** | **−0.25** |
| Interaction & Depth | 10% | 3.00 | 3.00 | — |
| Brand Fit | 5% | 3.00 | 3.00 | — |
| First-Impression Impact | 5% | 3.50 | 3.50 | — |

Weighted: 3.50·.25 + 4.00·.20 + 3.00·.20 + 3.25·.15 + 3.00·.10 + 3.00·.05 + 3.50·.05
= 0.875 + 0.80 + 0.60 + 0.4875 + 0.30 + 0.15 + 0.175 = **3.3875 → 3.39 vs 6.2 gate — FAIL**, no axis at 1.0 (no categorical fail). Gap to bar: **2.81 points** (r043 gap was 2.66 — the gap WIDENED).

---

## THE HEADLINE FINDING: THE NIGHT CLAIM IS NOT IN THE EVIDENCE

The task brief states the night dome "kills the pale daylight sky read; the district reads NIGHT." **The frames do not support this.** Objective sky-band probes on all 8 scored frames return blue-dominant skies (B>G>R in every frame): frame 0 (56,92,142), 1 (80,114,147), 2 (65,108,162), 3 (79,103,119), 4 (63,100,138), 5 (52,68,92), 6 (22,51,94), 7 (39,70,115). Independent vision passes on all 8 frames read the sky as **daytime or deep dusk — not night** (no stars, no moon, no night read). The scattering x0.25 did darken/mute the sky (these are muted blues, not bright noon), and hard sun shadows + brightly lit tan ground persist in every frame. **The district does not read NIGHT in 0/8 frames.** Whatever the atmosphere dome change did in-engine, it did not produce a night read in the captured evidence. Claims are inadmissible; the pixels say day/dusk.

---

## FIXTURE GATE (round-044 item) — PASS (narrow)

Task claim: practical fixtures (pole + lamp-head geometry at 5 practical-light positions) are now captured in packaged-round frames. **Verified in 3/8 frames:**
- **Frame 00003:** two streetlamp poles with rectangular heads visible (center-right and right).
- **Frame 00004:** one streetlamp — thin dark-blue pole with boxy lamp head, right side.
- **Frame 00005:** one green streetlamp (dome head + pole), largely occluded by the black geometry mass.
- Frames 00000, 00001, 00002, 00006, 00007: **no fixtures visible.**
- **No harbor floods in any frame** — no water/harbor is visible in any of the 8 shots.

Gate verdict: **PASS on the capture condition** (pole+head geometry IS in packaged-round frames — the r043 gate item is closed), but narrowly: coverage is 3/8 frames, and the fixtures read as **unlit geometry, not light sources** — no glow, no light pools, no emissive read, because the scene is sun-lit. The gate asked "are they captured," and they are. It did not ask "do they light the scene," and they do not.

---

## PER-AXIS EVIDENCE (citing frame numbers)

### Visual Craft — 3.50 (−0.25)
- **HELD:** textured elements persist and read: diamond-lattice cylinder in 00003/00006/00007, checkered tile walls in 00000/00001/00004, brick wall in 00003/00006 background. The r043 pillar fix is not regressed.
- **DOWN:** the blowout increase washes surface detail out of the set. AGG blown 7.9% (r043) → **22.76% (v7, ~3× worse)**; 00003 and 00006 foregrounds wash to near-white peach (34.6% / 35.9% blown) with zero ground texture; 00001 is half matte-black untextured wall. The greybox majority is unchanged: ground is flat/untextured tan in **8/8 frames**. No new material or geometry craft landed this round — the night pass was a lighting change, and lighting is not craft coverage.
- Net −0.25: regressions (washed surfaces, black-void wall) against an unchanged greybox base.

### Truthfulness — 4.00 (—)
- Honest captures, no deceptive elements. HUD internally consistent and monotonic across the sequence: KILLS 0 (f0) → 1 (f1) → 3 (f2) → 6 (f3) → 8 (f4) → 10 (f5) → 11 (f6) → 13 (f7); health 90/100 (f0–f4) → 58/100 (f5–f7). Hostile counts vary plausibly (3→2→5→2→7→5→4→2).
- Note: the builder's *claim* that the district reads NIGHT is not supported by the frames — but claims are inadmissible and the artifact itself invents nothing. Hold 4.0.

### Clarity & Communication — 3.00 (−0.25)
- **DOWN:** frame 00005 communicates almost nothing — 51.68% of the frame is a featureless black mass (left/center), the subject is a half-occluded streetlamp sliver, and a stranger sees a void plus a blue wedge. Frames 00003/00006 lose their foregrounds to white wash. Frames 00000 and 00004 show "HOSTILES 3" / "HOSTILES 7" with **no readable enemy in frame**. 7/8 frames fail at least one exposure bar; only 00007 is fully readable.
- **HELD:** HUD legible in all 8 frames (yellow counters, green health bar, white crosshair).

### Technical Quality — 3.25 (−0.25)  ← exposure bar miss lands here, plainly
- **The exposure bar is missed and it costs this axis.** Task bar: 0/8 frames >25% crushed AND 0/8 >15% blown. v7 result: **3/8 crush-fail (worst 51.68%, frame 00005) and 5/8 blow-fail (worst 35.78%, frame 00006) — 7/8 frames fail at least one bar; only 00007 passes both.** vs r043 (worst blow 26.6%, worst crush 48.5%, AGG blow 7.9%): AGG crush improved 25.7%→20.31%, but AGG blow tripled and worst-case got worse on both sides. The AE volume adapts frame-to-frame (mean luma spread 65–158 shows it is working), but it is not taming the scene's dynamic range: bright sun-lit ground vs unlit geometry still clips at both ends.
- Artifacts persist: 00001 matte-black untextured wall (half-frame), 00004 overhead floating hull, 00006 floating platform, 00007 near-black floating sky slabs.
- **HELD:** runtime is stable — round completed (won=1 marker), HUD functions, materials load and persist, no crash evidence. The −0.25 reflects the exposure evidence + artifacts, not runtime failure.

### Interaction & Depth — 3.00 (—)
- No change to interaction presentation: HUD is identical across all 8 frames (text counters + health bar + crosshair; no minimap, ammo, objective markers, or affordances). Enemies visible in 00001 (worm + humanoid), 00002 (insect creature), 00007 (two green creatures); 00004 shows none. Tonight's runtime telemetry (won=1) shows the combat loop functions, but that is non-visual and informs, not scores. Hold 3.0.

### Brand Fit — 3.00 (—)
- All 8 frames read **generic arena/desert**. No Plymouth landmarks, no harbor/water in any frame, no period signage or maritime architecture. Frame 00007's lighthouse-style tower + distant blocky skyline is the faintest maritime hint and is not identifiable as Plymouth. Hold 3.0.

### First-Impression Impact — 3.50 (—)
- Opening frame 00000 (KILLS 0, health 90/100) is unchanged in character: greybox-leaning, flat ground, no visible enemies — still a weak first three seconds.
- Frame 00007 is the set's one genuinely good frame: balanced dynamic range (the only both-bars pass), readable whites with shading retained, subject present (two green enemies, lighthouse, lattice cylinder). It is a real positive — but it is the LAST frame, not the first.
- Frame 00005's black void is comparable in kind to r043's worst-crush frame (48.5%), not a new defect class. Net hold 3.5.

---

## DELTA vs ROUND-043 (3.54 → 3.39, −0.15)

- **Visual Craft −0.25 (3.75→3.50):** no new craft landed; the 3× blowout increase (AGG 7.9%→22.76%) washes foreground detail out of 00003/00006, and 00001's half-frame black wall persists. Textured elements held.
- **Clarity −0.25 (3.25→3.00):** 00005 is a 51.7% black void that communicates nothing; more washed frames; two frames with hostile-counters-but-no-visible-enemy (00000, 00004).
- **Technical −0.25 (3.50→3.25):** exposure bar missed 7/8; worst-blown regressed 26.6%→35.78%; worst-crush regressed 48.5%→51.68%. AGG crush improved, but the authoritative worst-case numbers got worse. **Stated plainly: the exposure bar miss is reflected in this axis and in Clarity.**
- **Truthfulness, Interaction, Brand, First-Impression: flat.** No targeted work landed on these axes; the night pass was lighting-only.
- **What improved:** the fixture gate closed (r043's open item — poles+heads now captured in 00003/00004/00005), AE adaptation is real (frames adapt instead of fixed-clip), and 00007 proves the scene CAN hold both bars in one configuration.
- **What regressed:** the night read itself (claimed, not present in evidence), aggregate blowout, and worst-case exposure on both ends.
- **Net:** the night-mission spend moved the score −0.15. Three build cycles (v5→v6→v7) produced adaptation but not a shippable frame set.

---

## STRATEGIC READ (adversarial, exacting)

**Did the night pass move the score? NO — it moved it −0.15.** The exposure work (AE volume) is genuine engineering and the fixtures gate is honestly closed, but the two claims that mattered for the score — "the district reads NIGHT" and "exposure is stabilized" — are both contradicted by the evidence: 0/8 frames read night, 7/8 frames fail an exposure bar. r043's #1 weakness (exposure/flat lighting) was NOT fixed; it was re-shaped: crush aggregate improved, blowout tripled.

**The 0.15-point slide is small; the 2.81-point gap to 6.2 is the real story.** Four rounds of targeted passes have moved the total 3.60 → 3.54 → 3.39. The gap is not closing because each round patches one axis while another regresses. The evidence now shows what 6.2 requires as ONE coordinated pass:

1. **Make the night read REAL or drop the claim.** Either the sky+sun+practicals actually produce a night frame (dark sky read, practicals visibly emitting, ground not sun-lit) — or stop scoring against a night brief. Right now the frames are dusk/day with a muted sky. This is the single biggest lie-in-the-evidence and it suppresses Visual Craft, Brand, and First-Impression simultaneously.
2. **Close the exposure bar for real.** 00007 proves one configuration holds both bars. Find what 00007 has (balanced mid-tone anchor, no pure-black voids, whites under clip) and apply it district-wide: kill the 00005-style unlit voids (fill light or emissive practicals), pull the 00003/00006 foreground washes (AE headroom or ground albedo), and re-shoot until 0/8 crush-fail AND 0/8 blow-fail is measured, not hoped.
3. **Whole-district material coverage** (r043 fix #1, still open): flat tan ground in 8/8 frames is the greybox tell. The ground must read textured in frames.
4. **Floating-geometry cleanup** (r043 fix #2, still open): 00004 overhead hull, 00006 floating platform, 00007 sky slabs, 00001 black wall.
5. **Plymouth identity** (r043 fix #4, still open): Brand stuck at 3.0 for five rounds. Landmarks/signage/water, or the district stays a generic arena.

**Next move recommendation (honest):** do NOT run a fourth lighting-only cycle. The lighting axis is now measured and the bar is explicit — run ONE combined pass that (a) verifies the night read in-frame before capture (a sky probe + one scout shot, not a claim), (b) tunes AE/practicals against the 0/8 bar with 00007 as the reference configuration, and (c) lands ground material + floating-geometry cleanup in the same build. If the next round's shots still show a day/dusk sky or a missed exposure bar, the night-mission brief itself should be retired in favor of a daylight-craft brief — because the evidence says this district is being shot in daylight whether the dome says night or not.

— Ebert
