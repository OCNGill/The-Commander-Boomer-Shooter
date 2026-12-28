# Track Registry — The Commander Boomer Shooter

## Active Tracks
| # | Name | Status | Phase | Description |
|---|------|--------|-------|-------------|
| 1 | UE5 Project Initialization | **COMPLETE** | **Deploy ✓** | UE 5.8 blueprint project + design brief (commit cef143e) |
| 2 | Headless content pipeline (UE commandlets) | **COMPLETE** | **Deploy ✓** | PythonScriptPlugin enabled; blockout_map.py generates M_Blockout01 via UnrealEditor-Cmd, verified on disk. **Lesson 2026-12-28:** editor-side validation (-nullrhi) is NOT package validation — shader compilation only happens at cook; the Phase-1 TextureObject bug passed editor checks and crashed the packaged render thread (fixed: TextureSample rebuild, cook 0 failures). |
| 3 | Blender asset pipeline (blender -b, no MCP needed) | **COMPLETE** | **Deploy ✓** | FBX blockouts → headless import. **Fleet rule 2026-12-28:** Cycles CPU for ALL headless character/asset renders — EEVEE-headless is a proven blank-frame class on this fleet (crew v1 renders were blank; Cycles re-render 8/8 non-blank). Blender 4.2.23 portable at D:\Blender. |
| 4 | Core combat loop | **READY TO BUILD** | Spec | weapons_enemies_v1.json + blueprint_build_spec.md + weapon_stats_table.md + level1_bible.md — waiting on interactive editor session (Commander at keyboard) |
| 5 | Encounter layout (map population) | **COMPLETE** | **Deploy ✓** | 18 encounter actors + 4 horror lights + fog populated into M_Blockout01 (run5: 18/18, 0 errors) |
| 6 | Audio design | **SPECED + STAGED** | Spec | sound_design_list.md tables + Content/SFX naming tree. **2026-12-28:** 6 CC0 music tracks staged in outputs/music-1228/ (menu/combat/boss/victory/defeat/harbor-ambience; licenses verbatim, magic-byte verified) — awaiting Commander pick, then Content/Audio/Music wiring. |
| 7 | The System (story layer) | **SPECED + PROPOSALS** | Spec | SYSTEM_FRAMEWORK.md v0.2 (Commander owns arch). **2026-12-28:** 4 PROPOSAL docs in outputs/story-1228/ (~8.3k words: 6 Act-1 audio-log scripts, faction dossiers, choice-wheel intro beats, 5-act beat map) — awaiting Commander approval. |
| 8 | Crew modeling (Blender→FBX→UE) | **EVIDENCE + FIXLIST** | Build | **2026-12-28:** blank-render failure class CONFIRMED+FIXED (old EEVEE reveals blank; Cycles re-render 8/8 real evidence, all 4 vision-verified). Fixlists in CommandCenter/briefs/CREW_V2_FIXLIST.md: HERMES/LIARA/GEORDI = REBUILD from crew_specs (Tools/blender/crew_specs/, LIARA v1 violates 2 lock clauses), EDI v1 = DEPRECATE (v04 canonical, finger 3-5 pose-fit = v05). **Gate flag:** setup_state "Ebert >= 8.5" impossible on 1-7 rubric — Commander to confirm real gate. Rebuild sequencing recommended: EDI v05 → HERMES → LIARA → GEORDI. |
| 9 | Story mechanics (choices/crew/loyalty) | **SPECED** | Spec | Branching dialogue + choice wheel, audio logs, augments, loyalty missions — Deus Ex / Bioshock / Mass Effect layers on the boomer core. |
| 10 | Plymouth MA level (real GPS) | **BUILDING — HARBOR LIVE** | Build | OSM house→Lobster Hut corridor as 3D level. **2026-12-28 evening:** district palette WIRED (14 CC0 PBR materials, TextureSample-fixed, cook-clean); monoliths ANCHORED not removed (6 corbels under pillar steps, platform plinth, west quay — KEEP doctrine); harbor water plane (M_MAT_water, west = INFERRED side); **identity fallback kit LIVE** (lighthouse/dock×3/seawall×2/fish-shack/props/shore-pad = 9 actors west strip, readback PASS, actors 47→65); 4 level-design docs in outputs/level-1228/ (pacing, landmark plan, verticality graph, waterfront concept). First Win64 package since Oct 22 built (cook 0 errors); bot-round evidence pending. Fab/Quixel login (Commander) swaps/augments kitbash fallback. |
| 11 | Enemy bestiary (Ebert gate) | **BUILDING — v4 STAGED** | Build | v4 kit (5 enemies) Ebert-scored 4.7 ITERATE → **rig retune** (blown pools killed 5/5, clip 0.0000, bg 87-122) → re-score **5.1 ITERATE** (bar 6.2). Imported to /Game/Enemies/BESTIARY_V4 (5/5, 0 errors; shipping roster + MIC bindings untouched — swap = Commander call). Surgery: Drifter tab DELETED + filament symmetry (FIXED); Ratline eyes FAILED ×2 (no eye geometry at readable position — head redesign needed); Harrower fragments DEFERRED (80-island mesh, blind cutting risky). Remaining path to 6.2 needs **generator recovery** (bestiary_enemies_v2.py missing laptop+HTPC — enabler for #3/#5/#8) or hand-editing. Verdicts: EBERT_V4_ENEMY_VERDICT.md + EBERT_V4_RETUNE_RESCORE.md. |

## Future Tracks
| # | Name | Description |
|---|------|-------------|
| 1 | Blender asset pipeline (blender-mcp) | Weapons, enemies, levels via blender-mcp |
| 2 | Core combat loop | Movement, shooting, enemy AI |
| 3 | Level design | Plymouth MA themed levels |
| 4 | Local AI integration | Qwen4-35B-A3B for Blueprint assist |
| 5 | itch.io/Steam release | Sovereign deployment |
| 6 | Crew v2 rebuilds | HERMES/LIARA/GEORDI from specs (EDI v05 first) — ~1 session each at EDI v04 pace |
| 7 | Bestiary generator recovery | Recover or rewrite bestiary_enemies_v2.py → unlocks Harrower fragments, Ratline head redesign, Graytide fusion (kit 5.1 → ~6.0-6.3) |
