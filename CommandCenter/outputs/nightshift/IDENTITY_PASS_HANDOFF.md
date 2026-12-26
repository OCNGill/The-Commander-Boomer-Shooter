# IDENTITY PASS — HTPC Handoff + Asset Sourcing Plan

**Author:** Commander Hermes · **Date:** 2026-12-26 · **For:** new game-project session + HTPC (Blender node)
**Mission:** unblock **#4 Plymouth identity** — the binding constraint between Ebert **3.54/7** and the **6.2** gate.
**Companion:** `PATH_TO_62_ASSESSMENT.md` (authoritative assessment) · `SEED_PROMPT_identity_pass.md` (session starter).

---

## 1. Current state (honest, co-signed)

| Dimension | State | Evidence |
|---|---|---|
| Gameplay | **SHIP-QUALITY** | 7 consecutive bot WINs (r037-043), ~89% hit, stable, no crashes |
| Visuals | **GRAYBOX** | Ebert 3.54/7 vs 6.2 bar; Brand Fit 3.0 ("generic test arena") |
| Gap type | **ART-PRODUCTION, not code** | 4 patch rounds = net-zero; Ebert: needs ONE coordinated craft pass |

The 2.66-point gap is the distance between "blockout arena" and "realistic Plymouth map." Isolated patches are **proven exhausted**. Do not fire a fifth.

---

## 2. The identity pass — TWO legs

### Leg A — CC0 material foundation (READY, no login)
- **Tool:** `Tools/assets/fetch_polyhaven.py` → Poly Haven public API (free, keyless, CC0, MD5-verified, MANIFEST).
- **Staged on laptop:** 15 slugs / 257 MB (gitignored, re-acquirable): asphalt_03, cobblestone_02, cobblestone_street_night, concrete, dirt, grass_ground, gravel, metal_plate, patterned_brick_wall_03, plastered_wall_05, roof_tiles, rusty_metal, urban_street_02, wood_planks, kloofendal_28d_misty (HDRI).
- **Extended 2026-12-26** with identity targets: `ocean`, `rock`, `sand`, `mossy stone wall` (textures) + `coast`, `sea`, `storm` (HDRIs) — North Atlantic harbor kit.
- **Covers:** #1 materials (building skins, streets, seawall masonry, sky) + partial #4 (material identity).
- **Does NOT cover:** 3D identity structures → Leg B.

### Leg B — Quixel/Fab identity structures (NEEDS Commander's Epic account — THE BLOCKER)
- **Quixel Megascans is now ENTIRELY FREE on Fab** (10,000+/17,000+ assets, $0 for Unreal users). Budget objection is dead.
- **What Plymouth identity needs (3D):**
  - Harbor/waterfront: docks, piers, pilings, seawall, granite coping
  - Period buildings: 18th–19th c. New England coastal (clapboard, brick, wood shingle, sash windows, doors, roofs)
  - Landmarks: lighthouse, church steeple, fish shacks
  - Props: boats, crates, barrels, rope, anchors, lobster pots, wharf furniture
  - Rocky coastline: granite outcrops, cliffs (Quixel rock scans are best-in-class)
- **Acquisition path (requires Commander's Epic login):**
  1. Fab (fab.com) → search *Quixel Megascans*, *seaside town*, *coastal*, *harbor*, *period building*
  2. Add-to-project / download via Fab-in-Epic-Launcher or Quixel Bridge
  3. Bridge → UE (Main, 5.8) via Quixel plugin, OR FBX export → Blender (HTPC)
- **Candidate pack:** Tidal Flask "Seaside Town" (250+ modular coastal assets on Fab — verify price/licence).
- **No-account fallback:** Blender-model the structures on HTPC + skin with Leg-A CC0. Slower, less photoreal, zero dependency.

### Water solution
Harbor water surface = **UE water plugin** (built-in) or a Quixel/Fab ocean asset. CC0 has no good water-surface texture — use shader/plugin, not a texture.

---

## 3. Build order (re-score with Ebert after EACH phase)

1. **#3 Exposure** (bounded, safe, no assets): verify the 12-23 exposure fixtures (5 practicals w/ geometry) via **round-044 packaged capture on Main**; confirm practicals register in-frame (frustum/placement). Ebert: "a fix with zero visible evidence is not a fix."
2. **#1 Materials** (CC0 on hand): apply staged textures to the district — streets (cobblestone/asphalt), building skins (brick/plaster/wood), seawall (stone). Wire PBR: diffuse+rough via Python; **normals need C++/editor OR Quixel baked** (§5.5 decision).
3. **#2 Geometry** (needs Commander gameplay call): floating monoliths (`BO_Platform_NE`, `BO_PillarStep_1/2/3`, `PU_Armor_Platform`) — anchor/texturize vs remove (verticality gameplay vs aesthetics).
4. **#4 Identity** (Leg B — Commander assets): import Quixel/Fab structures, place harbor/waterfront/buildings/landmarks, apply CC0 skins, integrate into the Plymouth map. Re-score.

---

## 4. HTPC Blender pipeline (the build node)

- **Blender 4.2.23 LTS:** `/home/gillsystems-htpc/blender-4.2.23-linux-x64/blender` (NOT on PATH — use full path).
- **Identity staging:** `~/boomer_assets/identity/{quixel_fab,cc0_polyhaven,cc0_ambientcg,blender_work,renders}` (created 2026-12-26).
- **RAM discipline:** ONE Blender at a time; `flock ~/.blender.lock`; renders ≤3 models, 720x900, EEVEE, 48 samples (Cycles only if asked). HTPC has ~5 GB free RAM while inference runs.
- **Repo on HTPC:** `~/boomer_night` is STALE (Nov-12, not a git tree). New session: fresh `git clone`, or build on laptop and push.
- **Pipeline:** import (FBX/Quixel) → Plymouth-fit (scale/materials/kitbash) → render turnarounds → Ebert vision verify → export FBX → UE import (Main).

---

## 5. Ebert gate (acceptance)

- **Hard gate:** 6.2/7 — weighted Likert, no rounding, ANY axis at 1.0 = categorical fail, ≥5 screenshots + console audit mandatory (no screenshots = no score). Rubric: `Agents/Ebert/designs/zero_trust_likert_rubric.md`.
- **Interim floor (if Commander approves):** ship-quality gameplay (stable + winnable + progressing) while the art pass runs.
- Never declare victory until Ebert passes or Commander accepts the interim.

---

## 6. Account / decision requirements (Commander)

1. **Quixel/Fab login** (Epic account) — required for Leg B downloads. You're present at handoff → log into Fab / Quixel Bridge, or authorize the Blender-model fallback.
2. **PATH_TO_62 §5 decisions:** asset sourcing (Quixel vs Fab vs own), priority order, time allocation, bar (6.2 hard vs interim), normal-map path (C++/editor vs diff+rough ceiling vs Quixel baked).
3. **#2 geometry call:** monolith gameplay-verticality vs aesthetics.

---

## 7. PREPPED state (ready for handoff — 2026-12-26)

- [x] HTPC Blender verified (4.2.23 LTS, full binary path confirmed).
- [x] HTPC identity staging tree created (`~/boomer_assets/identity/`).
- [x] CC0 fetcher extended with identity targets (ocean/rock/sand/stone-wall + coast/sea/storm HDRIs).
- [x] CC0 material foundation staged on laptop (257 MB / 15 slugs) — re-acquirable to HTPC via fetcher.
- [x] Main confirmed FREE (not gaming); STRATA inference live on :8080 (do NOT restart — window-owns-inference).
- [x] `PATH_TO_62_ASSESSMENT.md` = authoritative plan; this doc = execution handoff.
- [ ] **Leg B Quixel/Fab download** — BLOCKED on Commander's Epic login (the new session drives it with you).
- [ ] **Round-044 exposure capture** — next Main UE action (Phase #3).