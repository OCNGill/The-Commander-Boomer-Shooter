# EBERT V4 BUILD-REPORT TRUTHFULNESS PASS — 2026-12-31 (delta #10)

**Scope:** reconcile `Tools/blender/out_bestiary_v4/ENEMY_V2_BUILD_REPORT.md` (the v4 kit build
report, plus its near-duplicate copy `CommandCenter/outputs/enemy_models/ENEMY_V2_BUILD_REPORT.md`)
and `Tools/blender/out_bestiary_v4/bestiary_manifest.json` against measured evidence:
`CommandCenter/outputs/ebert/EBERT_V4_ENEMY_VERDICT.md` (4.7/7),
`CommandCenter/outputs/ebert/EBERT_V4_RETUNE_RESCORE.md` (5.1/7),
`Tools/blender/out_bestiary_v4_rerender/rig_retune_manifest.json`,
`Tools/blender/out_bestiary_v4_fix/fix_actions.json` / `fix_v2_actions.json` /
`fix_v3_actions.json` + islandmap keys, and
`CommandCenter/outputs/nightshift/bestiary_v4_import_20261228.log`.
No rounding. Every row cites the file it is based on. Ebert verdict docs were NOT modified
(they are evidence). The build report was appended to, not edited in place.

---

## (a) Corrections table

| # | Claim (as written) | Where | Verdict | Evidence source | Corrected statement |
|---|---|---|---|---|---|
| 1 | "Generator: `Tools/blender/bestiary_enemies_v2.py`" | report line 11 | **STALE** | `Tools/blender/bestiary_build.py` exists in-repo (task ground truth: committed 89cec13; git not run per pass constraints). No `bestiary_enemies_v2.py` exists in `Tools/blender/`. The stale name is hardcoded into the report generator itself at `Tools/blender/bestiary_build.py:1605`. | The v4 kit generator is `Tools/blender/bestiary_build.py`. `bestiary_enemies_v2.py` is a stale filename baked into the report-generation code; any statement that the generator is "missing" (e.g. re-score delta #9 wording) is FALSE — only the stale-named file is missing. |
| 2 | Report titled "X-COM Enemy Models - v2 / v3 Build Report" while describing the v4 kit | report line 1 | **STALE** | File lives in `Tools/blender/out_bestiary_v4/` alongside Dec-17 v4 FBX; Ebert verdict §1 audited it as the v4 build report. | This is the v4 kit build report; the title is stale. |
| 3 | "all eyes were rebuilt as alien almond eyes (dark socket, dark ball, glowing lens, no chrome bezel)" for Ratline/Bulwark/Harrower | report line 7 | **OVERCLAIM** | `EBERT_V4_ENEMY_VERDICT.md` §3: Ratline "eyes do NOT read in-frame — only a tiny specular glint"; Bulwark "visor bar instead of almond eyes". `EBERT_V4_RETUNE_RESCORE.md` #5: two Ratline eye surgeries FAILED — "no eye geometry exists at a readable position". | The blanket almond-eye claim is contradicted for Ratline (eyes unreadable; 2 failed fix attempts; head redesign needed) and Bulwark (visor bar; visor-vs-almond is an OPEN Commander judgment per re-score #7). Harrower eye readability was not independently verified either way (see UNKNOWN list). |
| 4 | "all feet now carry a dark contact patch" / per-enemy "tight dark contact patch" (Ratline, Bulwark, Harrower sections) | report lines 7, 32, 57, 69 | **OVERCLAIM** | `EBERT_V4_ENEMY_VERDICT.md` §2: "Contact patches washed out or absent on Ratline/Bulwark/Harrower"; §3 Harrower: "no foot contact patches". `EBERT_V4_RETUNE_RESCORE.md` #2: "Ratline/Harrower foot patches remain weak from geometry, not lighting". | Contact patches did NOT read in the v4 renders: washed out on Ratline/Bulwark, absent/weak on Harrower. After the rig retune they are readable only where geometry allows (re-score #2 FIXED-with-caveat). |
| 5 | Drifter "the only appendage is a pair of hair-fine filaments trailing off the REAR" | report lines 5, 45 | **OVERCLAIM** (at render time) | `EBERT_V4_ENEMY_VERDICT.md` §2: "only ONE rear filament visible vs report's claim of two". `fix_v2_actions.json`: inner filament comp11 moved to mirror of comp10. `EBERT_V4_RETUNE_RESCORE.md` #4: symmetry applied, "geometry confirmed both present", hero cam occludes the left one. | The v4 hero render shows one filament. The 2026-12-28 surgery moved the inner filament to the mirror position; both filaments are present in `BESTIARY_Drifter_v2.fbx` geometry, the left one occluded at hero cam. FIXED, vision-verified. |
| 6 | Contact-probe lines: "A value well below the surrounding floor confirms a real dark contact patch" (applied to all 4 grounded enemies) | report lines 23, 36, 61, 73 | **OVERCLAIM** | `EBERT_V4_ENEMY_VERDICT.md` §2: 700W reveal_cast spot clips the floor; pools wash contact areas on 4/5 subjects. | Raw probe luminance values do not by themselves confirm a readable contact patch; in the v4 renders the blown floor pools washed or erased them on Ratline/Bulwark/Harrower. |
| 7 | Harrower "glowing venom sac" / "venom glow" silhouette; manifest `has_emissive: true` | report lines 68-69; manifest Harrower entry | **OVERCLAIM** | `bestiary_manifest.json` Harrower: `emissive_px: 0`, `emissive_green_px: 0`, `emissive_cyan_px: 0`; the report's own emissive-proof line says "0 hot pixels in the hero render". | No measurable emissive pixels in the Harrower hero render. The venom-glow claim is unsupported by the probe; the 0-hot-pixel disclosure in the same report is honest and contradicts the silhouette blurb. |
| 8 | "The Drifter hovers 0.90 m above the floor" | report line 89 (known-limits 7d) | **OVERCLAIM** (internal inconsistency) | `bestiary_manifest.json` Drifter: `hover_clearance_m: 1.02`; report line 46 says 1.02 m. The 0.90 figure appears conflated with the head-pod vertex z=0.902 quoted at report line 5. | Drifter hover clearance is 1.02 m per the manifest. The 0.90 m line is wrong. |
| 9 | "No LODs, no collision meshes, no texture bakes, no import-ready UE assets are included" | report line 86 | **STALE** (as of 2026-12-28) | `CommandCenter/outputs/nightshift/bestiary_v4_import_20261228.log`: Interchange import of all 5 FBX from `out_bestiary_v4/` into `/Game/Enemies/BESTIARY_V4/`, packages saved, clean engine exit. `EBERT_V4_RETUNE_RESCORE.md` in-engine note + task ground truth: 5/5, 0 errors, 2026-12-28. | As of 2026-12-28 the v4 kit IS imported at `/Game/Enemies/BESTIARY_V4` (5/5, 0 errors). The shipping roster `/Game/Enemies/BESTIARY` is untouched; the in-game swap is a Commander decision — no document should imply the swap happened. LODs/collision/texture bakes remain out of scope. |
| 10 | (Silent) Rig retune outcome | — | **UNDERCLAIM** | `Tools/blender/out_bestiary_v4_rerender/rig_retune_manifest.json`: bottom5 clip 0.0000 all 5; bg top20 mean 87.6-122.2; floor means 152.3/152.3-193.3; 5/5 PASS the bar (clip<0.005 AND bg>=40 AND floor 20-200). `EBERT_V4_RETUNE_RESCORE.md` §2: 5/5 PASS, vision-verified all 5. | The 2026-12-28 Cycles retune (render-side only; geometry byte-identical) passed the exposure bar 5/5 and is the single largest measured win since the report was written. It is absent from the report. |
| 11 | (Silent) Drifter tab deletion + filament symmetry surgery | — | **UNDERCLAIM** | `fix_v2_actions.json` (magenta tab comp16 deleted, 8 verts; filament comp11 moved to mirror); `EBERT_V4_RETUNE_RESCORE.md` #4 FIXED, vision: "gone, clean leading edge"; outputs `out_bestiary_v4_fix/BESTIARY_Drifter_v2.fbx` + `BESTIARY_Drifter_v2_hero.png`. | The Drifter leading-edge tab defect (named in verdict §2/§3) is FIXED and vision-verified in the surgery derivative. Not mentioned in the report. |
| 12 | (Silent) Generator regen verification 2026-12-28 | — | **UNDERCLAIM** | Task ground truth: regen reproduced ALL 5 tri-counts exactly — Bulwark 5216 / Drifter 2184 / Graytide 7308 / Harrower 6252 / Ratline 5764, matching `bestiary_manifest.json`. Differing manifest keys between regen and original are render-probe stats only; FBX byte diffs are export metadata. | The report's tri-counts are reproducible from the generator. This verification record should be attached to the report. |
| 13 | (Silent) Surgery outcomes for Ratline/Harrower/Bulwark/Graytide | — | **UNDERCLAIM** | `fix_v3_actions.json` (Ratline snout knobs scaled 1.3x — failed attempt 3); `BESTIARY_Harrower_islandmap_key.json` (80 components); `EBERT_V4_RETUNE_RESCORE.md` #3 DEFERRED, #5 FAILED x2, #6 NOT FIXED, #8 NOT FIXED. | The report has no surgery/defect-outcome section. Four named defects remain open and two failed attempts are documented in the fix directory; neither is reflected in the report. |
| 14 | "Everything below is produced by the generator script - no hand-placed or hand-edited assets" | report line 9 | **TRUE** (scope note needed) | v4 FBX/renders in `out_bestiary_v4/` predate the fix directory. `EBERT_V4_RETUNE_RESCORE.md` regressions note: "surgery outputs are separate FBXs in out_bestiary_v4_fix/; staged BESTIARY_V4 in UE remains pure v4-original". | True for the v4 build itself. The 2026-12-28 surgery FBXs (`BESTIARY_Drifter_v2.fbx`, `BESTIARY_Ratline_v2/v3.fbx` in `out_bestiary_v4_fix/`) are script-surgery derivatives and are NOT what is staged in UE. |
| 15 | Triangle counts and dimensions per enemy (Graytide 7308 / Ratline 5764 / Drifter 2184 / Bulwark 5216 / Harrower 6252, with listed FBX sizes and extents) | report per-enemy sections | **TRUE** | `bestiary_manifest.json` matches every count and dimension quoted; 2026-12-28 regen verification reproduced all 5 counts exactly (ground truth); FBX byte sizes on disk match manifest `fbx_kb` (e.g. Graytide 191,388 B = 186.9 KB). | No correction. Note: the `CommandCenter/outputs/enemy_models/` copy of the report differs from the `out_bestiary_v4/` copy at exactly one byte-line (Graytide FBX size printed 186.8 vs 186.9 KB) — a rounding artifact between two report generations, not a data conflict. |
| 16 | Emissive proofs: Graytide 47 px, Ratline 14 px, Drifter 309 px (83 green / 226 cyan), Bulwark 32 px, with control renders | report per-enemy emissive lines | **TRUE** | `bestiary_manifest.json` matches all quoted values, including Bulwark's honest disclosure of 10 half-res control pixels and Drifter's empty contact-probe list. | No correction. (Ratline's 14 px is present-in-geometry-but-invisible-at-render-scale per verdict §3 — see row 3.) |
| 17 | "Blender 4.2.23, EEVEE Next" as the build environment | report line 11 | **TRUE as recorded / UNKNOWN as verified** | Report + manifest record EEVEE; `EBERT_V4_RETUNE_RESCORE.md` §1 records the retune renders as Cycles CPU 32 samples. No Blender run was performed in this pass. | The v4 build renders were EEVEE; the 2026-12-28 retune renders were Cycles CPU. The version string itself was not re-verified. |

**Correction counts:** OVERCLAIM 6 (rows 3,4,5,6,7,8) · STALE 4 (rows 1,2,9 + row 1's "generator missing" framing) · UNDERCLAIM 4 (rows 10,11,12,13) · TRUE-with-notes 4 (rows 14,15,16,17).

---

## (b) Clean truth-summary — kit state as of 2026-12-31

**Geometry (verified, reproducible):**
- 5 FBX + 20 renders + silhouette plates in `Tools/blender/out_bestiary_v4/`.
- Triangle counts: Bulwark 5216 · Drifter 2184 · Graytide 7308 · Harrower 6252 · Ratline 5764.
  Match `bestiary_manifest.json` exactly; reproduced exactly by generator regen 2026-12-28.
- Generator: `Tools/blender/bestiary_build.py`. The report's `bestiary_enemies_v2.py` name is
  stale (hardcoded at `bestiary_build.py:1605`). The generator is NOT missing.
- FBX are static meshes: no rig, no animation, no LODs, no collision, no texture bakes
  (procedural materials do not survive FBX — disclosed in report known-limits #1, still true).

**Rig / render status:**
- Original v4 EEVEE renders: blown floor pools + crushed blacks on 4-5 subjects
  (`EBERT_V4_ENEMY_VERDICT.md` §2-3); contact patches washed/absent on Ratline/Bulwark/Harrower.
- Retuned Cycles renders 2026-12-28 (`out_bestiary_v4_rerender/`, geometry byte-identical):
  **5/5 PASS** the bar — bottom5 clip 0.0000 all 5; bg top20 mean 87.6-122.2; floor means
  152.3-193.3; vision-verified all 5 (`rig_retune_manifest.json`, re-score §2).
- Caveat on the record: the FIRST retune probe run mis-read 0-1 floats against 0-255 thresholds
  (`nightshift/bestiary_v4_rig_retune_20261228.log` tail shows `bar_pass=***); the manifest's
  `probe_scale_fix` x255 correction supersedes it. Renders were never affected.
- Retune is render-side only; it does not change in-game appearance.

**Per-enemy delta status (re-score §3, rubric §4.9):**
| Enemy | Status | Evidence |
|---|---|---|
| Drifter | FIXED — leading-edge tab deleted, filaments mirrored; vision-verified | `fix_v2_actions.json`; re-score #4; `BESTIARY_Drifter_v2.fbx` |
| Ratline | NOT FIXED — eyes failed x2 (v2 scale/move, v3 knob emissive 1.3x); no eye geometry at readable position; head redesign needed | `fix_v3_actions.json`; re-score #5 |
| Harrower | DEFERRED — floating fragments; 80-island mesh, blind cutting risks legs/eyes | `BESTIARY_Harrower_islandmap_key.json` (80 comps); re-score #3 |
| Bulwark | NOT FIXED — chest panel flat (material); visor-vs-almond OPEN Commander judgment | re-score #6/#7 |
| Graytide | NOT FIXED — weapon-hand fusion | re-score #8 |
- Regressions: NONE. Surgery FBXs are separate derivatives in `out_bestiary_v4_fix/`;
  staged UE `BESTIARY_V4` remains pure v4-original.

**UE staging status:**
- `/Game/Enemies/BESTIARY_V4`: 5/5 imported, 0 errors, 2026-12-28
  (`nightshift/bestiary_v4_import_20261228.log`; task ground truth).
- Shipping roster `/Game/Enemies/BESTIARY`: untouched. In-game swap = Commander decision.
- The October UE import report (`CommandCenter/outputs/ue_import/bestiary_ue_import_report.md`)
  describes the v1-era kit (`out_bestiary/`, tris 2864/3712/1980/2520/2536 after engine-side
  reduction) — it is NOT the v4 import and must not be conflated with it.

**Score state:** 4.7/7 (verdict) → 5.1/7 (re-score, retune alone). Truthfulness axis 4.5 with
delta #10 open; this pass closes #10 (projected +0.5 Truth per re-score §5).

---

## (c) Explicitly NOT fixed / carried list

1. **Ratline eyes** — 2 failed surgery attempts; needs head-mesh redesign (real sockets +
   eyeballs); rides generator-lineage work. (re-score #5)
2. **Harrower floating fragments** — DEFERRED; 80-island mesh, FBX-vs-render spatial mapping
   inconclusive; documented, not guessed. (re-score #3)
3. **Bulwark chest panel** — flat plastic read; material rebind; not done. (re-score #6)
4. **Bulwark visor vs almond eyes** — OPEN, Commander judgment call. (re-score #7)
5. **Graytide weapon-hand fusion** — hands still read merged with held object. (re-score #8)
6. **Procedural materials do not survive FBX** — no texture bakes; FBX ships flat base
   colors/metalness/roughness. (report known-limits #1; still true)
7. **No rig/animation/LODs/collision in deliverables** — static meshes only. (report
   known-limits #2/#7; still true)
8. **Generator report line is stale** — `bestiary_build.py:1605` emits the
   `bestiary_enemies_v2.py` name; process fix pending. (row 1)
9. **In-game roster swap** — Commander decision; nothing staged or swapped beyond
   `/Game/Enemies/BESTIARY_V4`. (row 9)
10. **Ratline feet bright pool at hero cam** — measured clip 0.0000 (bar passes) but vision
    notes an edge-of-blowout; minor, next rig pass. (re-score surgery note)

## UNKNOWN (could not verify in this pass; not guessed)

- "Blender 4.2.23" version string (no Blender run permitted).
- Commit hash 89cec13 for `bestiary_build.py` (task ground truth; git not run per constraints).
- Original manifest render-probe pixel stats: regen reproduced tri-counts only; render-probe
  keys differ between regen and original manifest (ground truth) — treat original probe numbers
  as the original-run record, not re-verified.
- Harrower almond-eye readability in-frame (no independent verification found either way).
- Light-rig wattage/geometry details in report known-limits #4 (rig_params.json not re-read).
- Whether the imported UE `BESTIARY_V4` meshes still look like the hero renders (engine-side
  triangle reduction was proven for the v1-era import; not re-proven for v4 — flagged in the
  October report's own retraction and not re-tested here).
