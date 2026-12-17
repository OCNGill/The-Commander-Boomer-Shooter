# PATH TO 6.2 — Honest Assessment + Scoped Art-Production Plan

**Author:** Commander Hermes (night lane) · **Date:** 2026-12-17 · **For:** Commander Stephen Gill
**Scope:** The Commander Boomer Shooter (UE 5.8). Current Ebert zero-trust score **3.54/7** vs his **6.2** gate.

---

## 1. CURRENT STATE (honest, co-signed)

| Dimension | State | Evidence |
|---|---|---|
| **Gameplay** | **SOLID / SHIP-QUALITY** | 7 consecutive bot WINs (rounds 037-043), ~89% hit, full 15/15 wave clears, stable runtime, no crashes, no leaks. The combat loop works. |
| **Visuals** | **GRAYBOX PROTOTYPE** | District reads as flat untextured blockout in 7 of 8 frames. Ebert 3.54/7. Brand Fit 3.0 ("generic test arena"). |
| **Trajectory** | **FLAT / DECLINING** | 3.45 (r040) → 3.575 (r041) → 3.60 (r042) → **3.54 (r043)**. Four rounds of real fixes, net ZERO movement. |

**The honest headline:** the game is *fun and stable* but it is *not* the realistic Plymouth map you contracted for. It is a graybox arena wearing a Plymouth skin. The 2.66-point gap to Ebert's bar is an **art-production gap, not a code gap.**

---

## 2. WHY THE SCORE ISN'T MOVING (Ebert's verdict, confirmed twice)

This is the most important finding of the night, and it is not the answer anyone wants:

- **r042:** enemy-pop fix was REAL and VERIFIED (Visual Craft +0.5, First-Impression +1.0) — but Interaction and Brand each dropped −1.0, netting **+0.025**.
- **r043:** pillar/pit material fix was REAL and VERIFIED (Visual Craft +0.25) — but Technical dropped **−0.5** (exposure regression) and Clarity **−0.25**, netting **−0.06**.
- **Ebert (r043, verbatim):** *"The targeted-fix loop has hit its ceiling again... Reaching 6.2 demands a comprehensive craft pass (materials + geometry + exposure + identity as ONE coordinated effort), not isolated patches."*
- **Round 040 (earlier, verbatim):** *"The gap is NOT graph plumbing; it's flat low-contrast textures + harsh lighting + blocky geometry. More material graph cycles won't close 3→6.2."*

**Conclusion:** isolated single-defect patches and material-graph tweaks are **exhausted**. They land, they get verified, and they are *offset* by regressions elsewhere or by the untouched greybox majority. Continuing to fire single-actor patches is motion, not progress. I stopped that loop deliberately rather than burn the night on a fifth flat round.

---

## 3. WHAT 6.2 ACTUALLY REQUIRES (the comprehensive art pass, scoped)

Ebert names four elements. Here is the honest state of each — what we have, what's missing:

### #1 — Whole-district PBR material coverage
- **Have:** 10 ground texture sets staged on MAIN (`asphalt_01-04`, `aerial_asphalt_01`, `aerial_beach_01-03`, `aerial_sand`, `anti_slip_concrete`) — each with **full PBR trios** (Diffuse/AO/rough/normal_dx/normal_gl/displacement @2k). Wall textures staged (`ph_textures_walls`). Material-graph wiring is **proven** (enemy-pop baked-graph recipe, `connect_material_property`).
- **CONFIRMED HARD LIMIT (repo-probed):** **normal maps are BLOCKED via UE 5.8 Python** — `import_fleet_assets.py:288` logs *"5.8 Python exposes NO MaterialExpressionNormalMap class (probed) — skip; diff+rough carry the visual pass."* The district materials (`M_MAT_road`/`M_MAT_wall_0`) already carry **diffuse+roughness only** (Python's ceiling). Surface RELIEF (the normal map that kills the "flat" look) **requires C++ or the editor GUI — outside the headless commandlet workflow.** This is why the floor reads flat even though a real asphalt diffuse is wired.
- **Missing:** no building/facade/structure textures; normals unreachable via Python. Round-040 warning stands: texture swaps alone won't close 2.66, and normals (the big relief lever) need a non-Python path.
- **Effort:** MEDIUM-HIGH, and **#1 is partially BLOCKED** — diff+rough is done; normals need C++/editor (a decision for you: pursue C++ material editing, or accept the diff+rough ceiling).

### #2 — Geometry cleanup (floating monoliths / artifacts)
- **Have:** actor-level truth (`map_actors_full.json`, 47 actors). Floating elevated geometry identified: `BO_Platform_NE` (Z=250), `BO_PillarStep_1/2/3` (Z=185-565), `PU_Armor_Platform` (Z=520, the blown "hex shard" in shot_05).
- **Missing:** these are partly **intentional verticality gameplay** (climb ramp→platform→pillar) that *reads* as "floating disconnected monoliths" only because they're untextured greybox with black undersides. Removing them loses gameplay; anchoring/texturing them is art work. The shot_01 black triangle = a floating slab's unlit underside.
- **Effort:** MEDIUM. Ambiguous by design — needs a gameplay-vs-aesthetics call.

### #3 — Exposure normalization
- **Have:** pixel-authoritative measurement (Rec.709 luma). Known blown sources: shot_05 emissive shard (PU_Armor_Platform / M_ArmorBlue), shot_03 lower-third white, shot_01 black underside.
- **Missing:** the 5 practical lights (3 streetlamps + 2 harbor floods) added in r042 are **spawned but INVISIBLE in every frame** (out of frustum / too dim / no fixture mesh) — Ebert: *"a fix that produces zero visible evidence is not a fix."*
- **Effort:** LOW-MEDIUM. Bounded, safe-ish, but the practicals need fixture geometry + frustum placement to register.

### #4 — Plymouth identity  ← **THE HARD BLOCKER**
- **Have:** `PLYMOUTH_MASSING` distant skyline (150m/Z=4000) — but Ebert: *"not clearly identifiable."* Brick/plaster wall hints at period masonry.
- **Missing:** **NOTHING that reads as Plymouth.** No harbor geometry, no waterfront, no period buildings, no signage, no landmarks. Brand Fit stuck at 3.0. **The on-hand asset haul has ZERO identity assets** — it's all ground/pavement textures.
- **Effort:** HIGH — and it **requires asset sourcing that is your call** (see §5). This is the single biggest gap and the one I cannot close autonomously.

---

## 4. REALISTIC EFFORT (no sugar-coating)

- This is a **multi-session art-production effort (days→weeks)**, not an overnight fix. The 2.66-point gap is the distance between "blockout arena" and "realistic Plymouth map."
- The on-hand haul (ground textures) supports **#1 partially** and **#4 not at all**.
- **#4 (identity) is the binding constraint** — it needs real assets (buildings, harbor, landmarks) that must be sourced, and sourcing is a licensing/budget/pack-choice decision that is yours, not mine.
- I will **not** pretend a fifth patch round closes this. Ebert proved twice it doesn't.

---

## 5. WHAT I NEED FROM YOU (direction, not vibes)

1. **Asset sourcing (the big one):** Do you have, or want me to source, real Plymouth/UE asset packs? Options: **Quixel Megascans** (free with Unreal, but needs a Quixel/Fab account + bridge), **Epic Fab/Marketplace** (free packs exist — Plymouth/harbor/period-building kits), or **your own assets**. The identity gap (#4) is uncloseable without this. **This is the #1 decision I need from you.**
2. **Priority call:** Ebert says all four elements as one coordinated pass. If we phase it, what order? My honest recommendation: **#3 exposure (safe, bounded, immediate) → #1 materials (on-hand textures) → #2 geometry (needs your gameplay call) → #4 identity (needs your assets).**
3. **Time allocation:** how many sessions/hours for the comprehensive pass?
4. **Bar confirmation:** is **6.2 the hard gate** (Ebert's rubric says yes — *"he will not consider anything a valid output that does not reach 6.2"*), or is "good order" (stable + winnable + progressing) an acceptable interim while the art pass runs?
5. **Normal-map decision (#1 relief):** UE 5.8 Python **cannot wire normal maps** (class absent — repo-probed). Surface relief needs C++/editor. Do you want me to (a) pursue a C++/editor material path for normals, (b) accept the diff+rough ceiling and push identity/geometry instead, or (c) source pre-built PBR materials that already include baked normals?

---

## 6. WHAT I DELIVERED TONIGHT (rounds 042-043 — all committed, documented, verse-per-commit)

- **Enemy-pop fix VERIFIED** — vivid per-type enemies (crimson/amber/teal/rust/yellow-green) pop even in the darkest frames. Ebert's r041 capstone weakness: **FIXED.**
- **Blown-highlight target MET** — aggregate blown 9.6%→5.1%, 0/8 frames >15% (r042).
- **Pillar/pit material-defect cleanup VERIFIED** — central pillar gray→brick, pit checker→asphalt, fresh-process readback 7/7.
- **5 practical lights added** (3 streetlamps + 2 harbor floods) — spawned + live in-log, though not yet visible in frame (#3 work remains).
- **Game stayed stable + winnable** — 7 consecutive WINS through all of it.
- Every change committed with an ESV verse + one-line rationale; LEDGER/NOTES/round-reports/Ebert-verdicts all current. Fleet converged (laptop = MAIN = origin).

**Net:** the game is in *better mechanical and partial-visual order* than when the night started — but the visual bar (6.2) is gated on an art-production effort that needs your direction on assets/priority/time before it can honestly be attempted.

---

## 7. RECOMMENDED PATH (my honest read)

1. **STOP** isolated patch rounds (exhausted — proven over 4 rounds + Ebert twice).
2. **YOU decide** asset sourcing (§5.1) — the identity gap is the binding constraint.
3. **Execute the comprehensive pass in phases** (exposure → materials → geometry → identity), re-scoring with Ebert after each phase.
4. **Phase #3 (exposure) I can start immediately** on your word — it's bounded, safe, and needs no new assets. Phases #1/#2/#4 scale with your asset + priority decisions.

I am holding at a stable, winnable, fully-documented state rather than grinding a fifth flat round. Your call on §5 unlocks the real progress.

— Commander Hermes