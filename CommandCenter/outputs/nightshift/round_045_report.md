# ROUND 045 — DISTRICT GROUND / WORLD-UV TILING LANE (rounds 2→4)

**Date:** 2027-01-02 (night mission, Commander at church — decision-free work order)
**Lane:** session local-8a2b6045… (boomer repo, Main build node)
**Status at report time:** R4 evidence complete; Ebert R4 verdict appended below on delivery.

---

## The arc in one paragraph

Round 2's 64x UVFix chain landed clean (WIRED×2, saved, verified) but the packaged
ground still read FLAT in 7/7 frames (Ebert REJECTED 3.40). A probe suite proved the
texture real and the samples wired — then hit the Python API wall: mesh UV *values*
are unreachable headless (VertexInstanceID structs can't be built). Branch A chosen:
**world-position-aligned UV tiling** — bypass the suspect mesh UV channel entirely.
R3 (0.016 scale) proved the fix REACHES the render (grain 3/8 frames, +0.90 score)
but showed linear streaks and ZERO tile seams. R4 raised the scale to 0.004 (2.5m
tiles — the tiling signature is now unmistakable if the chain reaches pixels) after a
five-iteration toolchain war (documented below). Package PASS, bot won=1 wave=3,
console audit CAPTURED (R3's evidence gap closed).

## Timeline & evidence

| Step | Result | Evidence |
|---|---|---|
| R2 verdict | REJECTED 3.40 — ground flat 0/7 | Ebert deleg_a747169a |
| Probe: material graph | texture real (T_dist_asphalt_03_diff/_rough), samples _2/_3 on UVFix chain | Docs/generated/mat_graph_dump2.json, probe_mat_basecolor*.json |
| Probe: floor actors | 10× M_MAT_road on Cube_PlyFloor (z≈0), walls/buildings separate | probe_floor_actors*.json |
| Probe: mesh UV values | UNREACHABLE — desc API needs VertexInstanceID structs (all ERR2); both Cube_PlyFloor + control Cube = 27 verts/144 instances | probe_floor_meshuv2.json |
| Branch A: WireWorldAlignedUVs | WorldPosition→ComponentMask(R,G)→Multiply(const)→Coordinates; header-verified classes (ComponentMask bitfields R/G/B/A, WorldPosition source node) | CommanderLevelFixLibrary.{h,cpp} |
| R3 (0.016) | WIRED×8 + SAVED; Ebert ITERATE **4.30** (+0.90) — grain 3/8 CONFIRMED, but streaks-not-asphalt, ZERO tile seams, exposure fail, console claim INADMISSIBLE (no capture) | Ebert deleg_9341d030; fix_road_worlduv.json |
| Scale raise 0.004 | TObjectIterator reuse landed: wired×8, SAVED, const R=0.0040 verified | Docs/generated/fix_road_worlduv.json |
| Package (5.8) | RESULT **PASS** | boomer_59/pkg/_smoke.log |
| Bot round | won=1, wave=3, kills=15, health=75, shots=145, hits=115, teleports=3, elapsed 44.0s (win-exit) | _bot_run_round4.log |
| Console audit | **0 `Error:` lines — CAPTURED** (199,620 bytes, attached to Ebert R4) | scratch/shots_worlduv2/_bot_run_round4.log |
| Pixel metrics | bar_pass FALSE — crush>25% 2/8 (was 3/8), blow>15% 6/8 (was 8/8), agg 16.6/26.2 (was 20.5/30.8), worst 47.2/35.3 | Docs/generated/pixel_metrics_district-worlduv2-round.json |
| R4 verdict | **PENDING — appended below** | Ebert deleg_25c55ddc |

## The toolchain war (five iterations, all logged)

1. **Fabricated build path** — `Tools\python\build_editor.bat` does not exist; the
   proven invocation is the engine's `Build.bat`. Chain died at the gate; marker caught it.
2. **Material path** — driver assumed `/Game/Arts/Materials/`; the ledger's own
   `mat_graph_dump2.json` carried the truth: `/Game/Plymouth/Materials/M_MAT_road`.
3. **Expression enumeration** — `material.get_expression_data()` does not exist;
   the proven accessor is `mel.get_material_expressions(material)` (fix_road_uv.py).
4. **`post_edit_change`** — no such Material attribute; crashed the run AFTER the
   save landed (verdict never set). Dropped; `save_asset(only_if_is_dirty=False)`
   is the proven persist step.
5. **Rename collision (FATAL)** — re-running the wire function created
   `UVWorldFix_Pos_0` then tried `Rename("UVWorldFix_Pos")` onto the saved node →
   `Obj.cpp:383` appError, hard editor crash. Two lookup attempts failed first:
   - `StaticObjectId(UClass*, Outer, Name)` (UObjectGlobals.h:373): C3861
     "identifier not found" ×4 despite the header-verified include. Cause
     unresolved — NOT chased (time discipline).
   - Python `unreal.load_asset` with the engine's internal `:SubObject` path form
     (the exact form the crash message prints): package-scoped, returns None.
   - **Landed:** C++ `TObjectIterator<T>` scan by `GetOuter()==Outer && GetFName()`
     BEFORE create+rename — prior-run nodes always found, collision
     structurally impossible (commit 4b94266).

## Toolchain fixes landed alongside

- **ue_paths association layer actually resolves now** (5729090): the mapping built
  tag `UE_5_8` (underscore) while every engine dir is `UE_5.8` (dot) — the lookup
  silently voided and fell through to a 5.9-first scan. Main-verified: root
  build/editor → `F:\Unreal_engine\UE_5.8` (5.8.4). The f1261dd "association-aware"
  claim was vacuous until this fix. Context: vendor-plugin C++ is version-locked
  (DLSS 4.5 Streamline fails 5.9), so a 5.9 package only "succeeds" while plugin
  trees are absent — with plugins installed, 5.8 is the only legal root.
- **Package bat pattern:** explicit engine arg (`package_and_smoke_win64.bat
  "F:\Unreal_engine\UE_5.8" <out>`) remains the deterministic lane.

## Lessons (fleet-durable)

1. Rename-on-top-of-existing = FATAL appError (Obj.cpp:383) — hard crash, no report.
   Any create-with-fixed-name lane needs a memory-wide lookup first (TObjectIterator).
2. `get_material_expressions` does NOT list NewObject'd inner nodes; Python
   `load_asset` is package-scoped (`:SubObject` form doesn't resolve). Inner-object
   reuse from Python is a dead end — do it in C++.
3. Node-clone workflow: never scp scripts into node clones — they become untracked
   files that abort later `git pull`s ("untracked working tree files would be
   overwritten"). Commit from the canonical repo; nodes pull. (Also: scp'ing a FIXED
   file to a node makes it locally-modified → pull aborts on tracked-file collision;
   `git checkout -- <file>` when the incoming commit carries identical content.)
4. `$env:VAR` never crosses bash→ssh→cmd — bash eats it. Absolute Windows paths only.
5. Evidence discipline: a console-audit claim without the capture is INADMISSIBLE
   (R3 lost Technical credit for it). Attach the log file with the frames.
6. Tail-piping ssh output hides abort reasons — full-output gates for merge/pull legs.

## Next vectors (post-R4 verdict)

- **Exposure lane** (open since NIGHT-045..048): bar still fails (2/8 crush, 6/8
  blow). v7 config is the measured best; further lighting moves = Commander's
  creative call (frozen). R4 metrics improved but did not pass.
- **Ground grain quality**: if R4 shows tiling but streak-not-asphalt reads, the
  texture content (T_dist_asphalt_03) is the next lever — higher-contrast asphalt
  source or normal-map relief lane (Ebert R2 lever #2).
- **If R4 shows NO tile structure at 2.5m**: the rendered ground is NOT sampling
  M_MAT_road → cook/package-side diagnosis (pak extraction / clean cook) or the
  visible surface is a different actor — Ebert's prescription (b).

---

## EBERT ROUND-4 VERDICT — ITERATE 4.40 (delivered 2027-01-02 ~14:10, deleg_25c55ddc)

**4.4/7** (R2 3.40 REJECTED → R3 4.30 → R4 4.40; bar 6.2). Axes: VC 4.0 / Truth 4.5 /
Clarity 5.0 / Technical 4.0 / Interaction 5.0 / Brand 5.0 / FirstImpression 3.5. No
categorical fail.

- **Evidence ADMISSIBLE this round**: 8 frames + full console log (199,620 B, 0 `Error:`
  lines, 12 benign warnings) — R3's inadmissible-audit defect FIXED. BOT SUMMARY
  (log line 1770) matches claimed stats exactly (won=1 wave=3 kills=15 health=75
  shots=145 hits=115 teleports=3 44.0s).
- **Acceptance criterion (a) FAILED**: 0/8 frames show tile repetition, seams, or grid
  at the 2.5m scale. Ground = flat tan/peach with faint NON-periodic linear streaks.
- **Acceptance criterion (b) TRIGGERED**: the only grain in the set is mottled concrete
  speckle on a curb/ledge in frame 4 (single noise field, not road tiling). Critic's
  plain verdict: **the rendered ground is NOT sampling M_MAT_road — cook/package-side
  defect or wrong surface.**
- **Exposure**: improved (crush fails 3/8→2/8, blow 8/8→6/8, agg 20.5/30.8→16.6/26.2)
  but bar_pass=*** — open lane, scored under Technical.
- **Critic's prioritized fix list**: (1) verify ground material assignment in the COOKED
  package — does the road plane's slot resolve to M_MAT_road or a fallback? check cook
  output + manifest (expected +1.0 VC, unblocks the lane; "fixed" = seams visible at
  ~2.5m in ≥2 frames); (2) if material correct, verify the world-position chain in the
  packaged build (editor-side fix may not have cooked); (3) exposure: sun intensity /
  tonemap headroom → 0/8 blow; (4) replace the linear-streak source once road lands.

### Post-verdict diagnostic (in flight at report close)

- Package-log facts: `_package.log` shows **0 M_MAT_road mentions**, BuildCookRun 34.43s
  (incremental — bat passes NO `-clean`); pak timestamps post-date the 0.004 material
  save (dir-clock +2min); UnrealPak -List on the iostore .pak returned nothing usable;
  no Saved/Cooked tree on Main. Game log: zero material-failure markers.
- Own vision read of frame 00003: ground carries texture content (radial streaks, fine
  grain, mottling — non-periodic), lit 3D surface, NOT a flat placeholder.
- **FLEECE TEST LAUNCHED**: SCALE=0.0 swatch (UV=(0,0) constant → single-texel sample).
  Flat solid ground = chain ACTIVE (texture-content lane next); unchanged streaks =
  chain INERT (clean-cook lane next). Chain: commandlet → material commit → package →
  bot → vision read. Restore-to-final-scale commit follows the read.