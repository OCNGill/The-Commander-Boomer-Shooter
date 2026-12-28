# CREW V2 FIXLIST — evidence-grounded (2026-12-28 evening pass)

**Evidence basis:** `Tools/blender/out_crew_rerender/` — 8/8 Cycles CPU renders, 0 blank
(subject_frac 0.35-0.80, manifest-probed), all four heroes vision-verified 2026-12-28.
**Supersedes:** the 2026-12 era `out_crew/*_reveal.png` set — those renders are BLANK
(near-white canvas, stray magenta specks; EEVEE-headless failure class on this fleet).
**No screenshots = no score:** the old set could not support a fixlist; this one can.

## Pipeline finding (fix the tool, not just the art)

`crew_build.py` rendered the v1 crew with EEVEE headless → blank frames. The fleet rule
now stands: **Cycles CPU for all headless character renders on this fleet** (proven:
kitbash 10/10, crew re-render 8/8, both 0-blank). `crew_rerender_cycles.py` is the
replacement render path; keep it wired into any future crew iteration.

## Gate note for Commander

`conductor/setup_state.json` carries `"quality_gate": "Ebert >= 8.5 (hard gate)"` for crew
(Track 8). **8.5 is impossible on the 1-7 Likert rubric** — stale entry from a pre-rubric
era. Scoring below uses the standing 6.2 bar; confirm or restate the crew gate at handoff.

---

## CREW_HERMES (v1, 76 tris) — REBUILD, not patch

Evidence: squat white-clay prism figure; box head, wide box torso, column legs, block feet.
Spec: "tall lean commander, gunmetal body, cyan conduit neck→left temple, brass compass
pins on chest, cyber-nautical."

| # | Defect (observed) | Fix | Effort |
|---|---|---|---|
| H1 | Proportions squat/stocky, not tall-lean | Rescale torso/legs to ~7.5-head lean build; narrow shoulder-to-waist taper | MED |
| H2 | Flat white clay — no gunmetal | Gunmetal PBR body material (dark blue-gray, metal 0.8, rough 0.35) | LOW |
| H3 | No cyan conduit | Emissive strip mesh: neck → left temple (#19E3FF, strength ~3) | LOW |
| H4 | No brass compass pins | Two chest pin geometry (brass #B08D57, metal 1.0) | LOW |
| H5 | Featureless cube head, no temple anchor | Head blockout with jaw/brow mass + left-temple landmark for H3 | MED |
| H6 | No cyber-nautical detailing | Plating seams, compass motif, nautical hardware pass | MED |
| H7 | No arms articulated; legs unjoined blocks | Arm/leg articulation + stance pose | MED |

**Verdict: REBUILD from spec (crew_specs/HERMES.json) using the EDI v04 methodology** —
the EDI ground-up rebuild (out_crew_edi, v04 hand-bind) is the in-house benchmark for
what "crew-grade" means: sculpt-accurate hands, hair pass, forensic stage renders.
Patching a 76-tri prism toward 8.5-grade is false economy.

## CREW_LIARA (v1, 74 tris) — REBUILD, spec-critical

Evidence: white voxel figure, tiny violet eye square, violet cap + ambiguous violet
face-side plate; NO arms, NO hair, no neural fiber, no ear jack.

| # | Defect (observed) | Fix | Effort |
|---|---|---|---|
| L1 | **Violet side-plate reads as an appendage — violates "no antennae/tentacles" lock** | Remove; replace with ear-mounted data jack flush to skull | LOW |
| L2 | Palette white, spec is violet/black | Violet/black palette pass (primary #6B2FA0-ish, black trim) | LOW |
| L3 | No arms/hands | Full arm build (EDI hand methodology applies) | MED |
| L4 | No hair / "hair up" unmet | Updo hair geometry (EDI hair pass pattern) | MED |
| L5 | No neural fiber | Fiber strand from nape → collar | LOW |
| L6 | No left-ear data jack | Jack geometry at left ear (the L1 replacement) | LOW |
| L7 | Stubby voxel proportions | Semi-liara slender form (asari-lean, NO head-tails) | MED |
| L8 | One violet eye square only | Two-eye face build with cyberpunk implant read | MED |

**Verdict: REBUILD.** The liara_lock (semi-liara + cyberpunk, no antennae/tentacles, hair
up, neural fiber + left-ear data jack, violet/black) is a Commander-locked spec — the v1
violates two clauses (appendage-read plate, palette). Rebuild from crew_specs/LIARA.json.

## CREW_GEORDI (v1, 66 tris) — REBUILD

Evidence: three-quarter rear view; small head on broad deep torso, two long thin leg
columns, no arms, no neck, stray notch artifact upper-left head, flat white.

| # | Defect (observed) | Fix | Effort |
|---|---|---|---|
| G1 | No arms/hands | Full arm build | MED |
| G2 | No neck; head fused to torso | Neck + head transition | LOW |
| G3 | Stray notch artifact on head | Remove/repair (generator bug — check crew_build.py Geordi path) | LOW |
| G4 | Top-heavy proportions (torso wide/short, legs long/thin, head small) | Reproportion to Geordi spec build | MED |
| G5 | No facial features | Face build per spec | MED |
| G6 | Flat white, no material variation | Material pass per spec palette | LOW |
| G7 | No clothing/hair/accessory geometry | Gear pass per CREW_CHARACTERS.md | MED |

**Verdict: REBUILD from crew_specs/GEORDI.json.**

## CREW_EDI (v1, 624 tris) — DEPRECATE, do not fix

Evidence: blocky mannequin confirmed superseded. **The v04 ground-up rebuild
(out_crew_edi: CRW_EDI_BLACKICE_v04_handbind.blend/.fbx) is the canonical EDI.**
Action: mark `out_crew/CREW_EDI.*` deprecated in the manifest; route all EDI evidence
through out_crew_edi. (Manifest annotation rides the next manifest write — no deletion
without Commander nod per fleet rule 3, but deprecation tagging is safe.)

Known EDI v04 residual (from CHANGELOG 12-23): right-hand fingers 3-5 rest-pose/sculpt
mismatch — pose-fit the finger chains to the sculpt, then re-bind. That is the next EDI
iteration (v05), a visual-gate task.

---

## Sequencing recommendation (for Commander approval)

1. **EDI v05** (finger pose-fit + re-bind) — smallest delta, closest to done, validates
   the methodology on the benchmark character.
2. **HERMES rebuild** — the Commander avatar; highest narrative weight; specs locked.
3. **LIARA rebuild** — spec-critical (two lock violations in v1).
4. **GEORDI rebuild** — last; specs least detailed.

Each rebuild: crew_specs/*.json → Blender sculpt-blockout → forensic stage renders
(Cycles CPU) → Ebert score → iterate. Budget: ~1 session per character at EDI v04 pace.

*Verse for the commit: Proverbs 22:29 ESV — 'Do you see a man skillful in his work? He
will stand before kings; he will not stand before obscure men.' Chosen because the crew
four are the faces of the project — skillful work on them is what stands before kings.*
