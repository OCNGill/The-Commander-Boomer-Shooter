# Track Registry — The Commander Boomer Shooter

## Active Tracks
| # | Name | Status | Phase | Description |
|---|------|--------|-------|-------------|
| 1 | UE5 Project Initialization | **COMPLETE** | **Deploy ✓** | UE 5.8 blueprint project + design brief (commit cef143e) |
| 2 | Headless content pipeline (UE commandlets) | **COMPLETE** | **Deploy ✓** | PythonScriptPlugin enabled; blockout_map.py generates M_Blockout01 (23 actors) via UnrealEditor-Cmd, verified on disk |
| 3 | Blender asset pipeline (blender -b, no MCP needed) | **COMPLETE** | **Deploy ✓** | 14 FBX blockouts (3 weapons, 5 pickups/keycards, 6 enemy proxies) → headless import into /Game/Weapons (14/14, 0 errors). Blender 4.2.23 portable at D:\Blender |
| 4 | Core combat loop | **READY TO BUILD** | Spec | weapons_enemies_v1.json + blueprint_build_spec.md + weapon_stats_table.md (tuned TTK/ammo math) + level1_bible.md — waiting on interactive editor session (Commander at keyboard) |
| 5 | Encounter layout (map population) | **COMPLETE** | **Deploy ✓** | 18 encounter actors + 4 horror lights + fog populated into M_Blockout01 (run5: 18/18, scaled from real bounds, 0 errors) |
| 6 | Audio design | **SPECED** | Spec | sound_design_list.md: weapon/enemy/ambient/music/gib tables + Content/SFX naming tree — ready for Wwise/FMOD integration |
| 7 | The System (story layer) | **SPECED** | Spec | SYSTEM_FRAMEWORK.md v0.2 — the real-world System (shadow govt, big corps/insurance, AI corps, captured institutions), factions, 5-act skeleton, RPG layers on top of the boomer core. Commander owns the story-arch. |
| 8 | Crew modeling (Blender→FBX→UE) | **SPECED** | Spec | CREW_CHARACTERS.md + CREW_PIPELINE.md + crew_build.py + 4 specs (HERMES, LIARA locked, GEORDI, EDI). Core four to build first. Ebert ≥8.5 gate. |
| 9 | Story mechanics (choices/crew/loyalty) | **SPECED** | Spec | Branching dialogue + choice wheel, audio logs, augments (capabilities not stats), loyalty missions — the Deus Ex / Bioshock / Mass Effect layers on top of the boomer core. |
| 10 | Plymouth MA level (real GPS) | **BUILDING** | Build |
| 11 | Enemy bestiary (Ebert gate) | **BUILDING** | Build | v3 kit regenerated 2026-12-01 on HTPC (5 enemies, hash-verified). Lighting rig 13-criterion: 40/65 on v3 (vs 42/65 v2-era live set); targeted retune in progress. Ebert v3 rescore pending. Then UE import to /Game/Characters/Enemies/. | OSM house→Lobster Hut corridor (1260×1884m) as 3D level: real map-textured ground, road ribbons, harbor water, building boxes, gold route line + beacons. 3 ortho views + hero persp + UE-ready FBX (501KB). Blender 4.2.23 on HTPC (Cycles CPU; EEVEE_NEXT black-frames headless). |

## Future Tracks
| # | Name | Description |
|---|------|-------------|
| 1 | Blender asset pipeline (blender-mcp) | Weapons, enemies, levels via blender-mcp |
| 2 | Core combat loop | Movement, shooting, enemy AI |
| 3 | Level design | Plymouth MA themed levels |
| 4 | Local AI integration | Qwen4-35B-A3B for Blueprint assist |
| 5 | itch.io/Steam release | Sovereign deployment |
