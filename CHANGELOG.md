# CHANGELOG — The Commander Boomer Shooter

*"For we are his workmanship, created in Christ Jesus for good works, which God prepared beforehand, that we should walk in them."* — Ephesians 2:10

---

## [2027-01-01] NIGHT MISSION — bestiary v6.2: Bulwark chest family-match (Ebert #6 follow-up)
> **Verse of the entry — 1 Corinthians 12:22 (ESV):** "Indeed, those members of the body which seem to be more feeble are necessary." *Why: the brighter chest plate reads as an outlier until its focal role is seen binding the set together — honor within unity, not uniformity.*

- **v6.1 (warm-copper brighten) did not land** — vision still read the chest as "a separate, mismatched matte panel," tonally disconnected from the cool armor family. **v6.2 = brightened cool-steel variant of the pauldron plate family** (base (0.180,0.190,0.205) vs plate (0.112,0.118,0.126); metal 0.85 / rough 0.28 kept as the glossiest armor piece).
- **Vision verdict:** hue problem FIXED — chest now "unambiguously cool and metallic" with a "clear two-tone effect within the cool family" (brighter glossy chest vs duller matte plates). Residual honest notes: chest reads lighter than the rest of the armor and lacks the family's green cast — retained as the deliberate focal two-tone (v3 design doctrine: "the chest plate is the focal point"); a green-cast/value micro-tune is queued as OPTIONAL polish, not chased tonight.
- **Rig ceiling documented:** metallic sheen is limited by the dark-navy world (metals reflect little) — the family match, not the metalness value, is what answers the craft complaint.
- **Gates:** probe 5/5 PASS (bg_top20 63.5, clip 0.0000, bottom5 max <= 188.0); tris exact-match baseline (Graytide 7308 / Ratline 6552 / Drifter 2184 / Bulwark 5216 / Harrower 6572); enemy_models republished as a consistent v6.2 set.

## [2027-01-01] NIGHT MISSION (fleet-optimization lane) — bestiary v6 character deltas (Ebert path #5/#6/#10)
> **Verse of the entry — Psalm 139:14 (ESV):** "I will praise you, for I am fearfully and wonderfully made; your works are wonderful, and that I know full well." *Why: the craft serves the wonder of the made thing — and the ledger names plainly what landed and what did not.*

- **Four deltas into the generator (leg C stage-1, 18 calls, scope discipline; parent ran the batch regen):**
  - **Ratline head/eye REDESIGN (lands):** dark socket cups + proud torus rims + larger eyeballs + emissive iris lenses + brow ridges (the failed v4-fix-v3 re-material approach explicitly NOT repeated). Tris 5764 -> 6552 (+788, as predicted). Vision-verified: "distinct bright lens-like disc seated in a dark socket with a visible rim — not a smear, not a blank knob, not fused geometry"; silhouette coherent.
  - **Graytide shin/heel (lands):** chitin_rough 0.66 / chitin_sss 0.20 overrides + ankle_r 0.036 (joint seats inside the shin volume). Vision-verified: no blown shins, ankle/heel connect cleanly, coherent chitin-sheathed limbs.
  - **Drifter grounding (PARTIAL — honest ledger):** dorsal blow killed (vision: spine ridge clean, no protruding lump) + 0.20 m drop + hover_offset shadow-centroid key. Vision still reads the hover shadow as detached/floating and the craft as high-hover — grounding NOT fully landed; next pass owns shadow alignment.
  - **Bulwark chest rebind (NOT LANDED — honest ledger):** generator claims a rebind from oxblood to a new BESTIARY_Bulwark_PLATE_CHEST (metalness 0.85 / roughness 0.28 / mottle 0.34 / wear 0.40), but vision reads the chest as flat matte rust — still the oxblood family, NOT the metallic family of the pauldrons/legs. The rebind did not take effect in the render; investigation queued (suspected silent fallback in the assignment path).
- **#10 report truthfulness (lands):** title derives from the OUT basename, hover line manifest-driven (~0.70 m), new "addendum — manifest truth" section (original text preserved per doctrine), Harrower glow overclaim replaced with a manifest-checked statement (emi=0 -> no-glow), #7 Bulwark visor-vs-almond carried as AWAITING COMMANDER JUDGMENT (not acted on).
- **Gates:** probe 5/5 PASS (bg_top20 63.5 >= 40, clip 0.0000, bottom5 max <= 188.0 — Bulwark highest). Tris: Ratline 6552 (delta), Graytide 7308 / Drifter 2184 / Bulwark 5216 / Harrower 6572 exact-match baseline. enemy_models republished as a consistent v6 set. Manifest + report + probe results in out_bestiary_v6/.
- **Next queued:** Bulwark chest rebind investigation + single-subject rebuild; Drifter shadow alignment; Ebert bestiary re-score on the fixed set.

## [2027-01-01] NIGHT MISSION (fleet-optimization lane) — bestiary v5.1 retuned-rig merge + district stage-2 material pass
> **Verse of the entry — Psalm 119:105 (ESV):** "Your word is a lamp to my feet and a light to my path." *Why: the retuned studio rig finally lights each creature the way the craft intends, and tonight's lamp work puts light into the district itself instead of leaning on the frozen sun.*

- **Bestiary v5.1 (closes critic item #1 — the ~+0.4 score lever):** the proven retuned rig (bestiary_v4_rig_retune.py) merged verbatim into Tools/blender/bestiary_build.py — navy world 1.0×(0.05,0.065,0.085), 3-light studio rig (AREA key 900W/3.2, AREA fill 320W/1.8, POINT under 45W z0.06 soft 0.35), `under`/`hover` params kept honest (no-op documented). Geometry untouched: tris exact-match the v5 baseline (Graytide 7308 / Ratline 5764 / Drifter 2184 / Bulwark 5216 / Harrower 6572). Full regen -> Tools/blender/out_bestiary_v5_1/ + manifest + build report; CommandCenter/outputs/enemy_models republished as a consistent v5.1 set. **Probe gate 5/5 PASS** (bg_top20 63.5 >= 40, clip 0.0000 < 0.005, bottom5 max <= 215 — Ratline 203.8 / Bulwark 204.5 highest, within bar). Subagent execution hit the iteration cap at ~95%; parent finished the leg directly (recovery doctrine).
- **District stage-2 material pass (commit 77471cf, Main clone):** flat-tan ground ROOT CAUSE = UE 5.8 headless Python cannot wire expression-to-expression (connect_material_expressions returns False headless) — refs were alive, 2K textures genuine; repair = texture-property swap on the a01e745 verified chain's original sample nodes (16x tile wiring kept) + connect_material_property reconnects; 10 ground actors re-pointed. Walls two_sided albedo>0 + new M_MAT_wall_concrete on BO_Wall_N/S/E/W. **WRAITH07 mega flag RESOLVED with fresh-reload evidence: the stray was slot 11 (WorldGridMaterial), NOT slot 0 as the 12-31 commandlet probe read** — slot 11 re-bound to BESTIARY_Bulwark_PLATE_DARK (6/6 actors), slot 10 MAT_ground kept, slots 0-9 untouched. 5 emissive lamp heads (map-side stand-ins at the section-6c fixture positions; the clean C++ fix is queued for a Commander nod). 3 identity actors (west harbor strip; (1332,726) kept clear for the bot unstuck ladder). Actors 65 -> 73, ZERO deletions (all four Ebert-flagged items = monolith-class KEEP+ANCHOR). Fresh-reload verify: all gates true, errors=[]. v7 lighting FROZEN (Commander creative call). Normal maps unwirable headless (documented ceiling — surface relief rides a future GUI/C++ pass).
- **Next queued:** v9 8-frame capture + pixel metrics (package+bot round running on Main), leg C character deltas (Ratline head redesign / Bulwark chest material / Drifter grounding / Graytide shin), Ebert re-score.

## [2026-12-31] NIGHT MISSION — exposure 3 cycles + matrix, map audit closed, bestiary truthfulness + v5 deltas landed
> **Verse of the entry — Proverbs 27:12 (ESV):** "A prudent person sees trouble and takes refuge, but the simple keep going and suffer for it." *Why: three measured cycles exposed both the unmet pixel bar and the dome-capture trap; prudence shipped the evidence-ranked best config and left the creative call with the Commander instead of claiming a victory the pixels never showed.*

- **Status:** all commits pushed to origin (12-30 sweep superseded the push-hold). Main = engine + shot node (4 package cycles, all smoke-PASS, Strata untouched — window-owns-inference honored). HTPC/Deck untouched (sibling lane / serving). Laptop = Blender + docs + git (engine GONE — reinstall-or-Main-only decision queued). E2D not started (Commander's morning project).
- **Exposure leg (THE lever) — 3 cycles, full matrix, best config shipped:** histogram AE PostProcessVolume (unbound, engine-default metering, SpeedUp/Down 3.0, brush collision OFF) + night atmosphere dome. Matrix (crush>25% / blow>15%, worst): v5 fixed-exp 2/8+4/8 (59.5/44.8) → v6 AE-default 1/8+5/8 (35.1/58.1) → **v7 night ×0.25+AE+SD3 3/8+5/8 (51.7/35.8) = SHIPPED** → v8 ×0.10+sun0.38x 6/8+6/8 (reverted). **LESSON (NIGHT-048): real-time-capture SkyLight ambient = intensity × dome brightness — darkening the scattering dome STARVES the shadow floor at any SkyLight value.** Round-044 fixture gate: fixtures captured in packaged frames ("32 changes" marker every round). Bot WON v7+v8 rounds (40.5s/41s, 15 kills, wave 3, 2 teleports). Bar (0/8+0/8) met by NO config — matrix + candidate levers (albedo pass, emissive lamp heads, decoupled skylight) queued for Commander. Evidence: main_shots/v{6,7,8}_*/ + 3 metrics JSONs; commits 5c4b6cd/986390e/4bcdf02/00764b9.
- **Map audit CLOSED (read-only, 65 actors, umap unchanged):** (1332,726) pocket = open floor beside BO_Platform_NE (zero actors within 150uu; v5 unstuck ladder already fixed the behavior). Cross-hatched cylinder = BO_Pillar_Center in brick M_MAT_wall_0 (UV-wrap reads as lattice; craft option flagged). **NEW FLAG:** 6 WRAITH07_MEGA read WorldGridMaterial (slot 0) — contradicts the 12-17 density report; mesh probe unreliable in commandlets; megas sit outside the perimeter; NO blind re-bind (Commander decision). Verdict: NIGHT_MAP_AUDIT_2026-12-31.md.
- **Bestiary truthfulness (delta #10) CLOSED:** EBERT_V4_REPORT_TRUTHFULNESS_2026-12-31.md — 17-row correction table (6 OVERCLAIM / 4 STALE / 4 UNDERCLAIM / 4 TRUE-with-notes), every row citing evidence; build report APPENDED, original preserved. Key corrections: generator is bestiary_build.py (stale-name myth dead); Harrower "venom glow" = 0 emissive px; Drifter hover 1.02 m; kit IS imported at /Game/Enemies/BESTIARY_V4 (swap = Commander call). Commit 60d1b1b.
- **Bestiary v5 geometry deltas LANDED (generator-level, vision-verified):** Harrower scythe chain CONTINUOUS (elbow+mid joint spheres, embedded roots — detached blade + mis-oriented plates GONE, zero floating fragments); Graytide hands FORWARD/OUTBOARD (clean negative space vs belly — fused midsection resolved; the "weapon" Ebert saw WAS the fused hand mass, has_weapon=false). Tri-counts: Harrower 6252→6572 (+320 = 4 joint spheres exactly), all others +0. Regen: out_bestiary_v5/ (Cycles CPU, 27 files), commit e9906ef; generator edits bcffe08 (report title/generator-name staleness fixed in the writer itself). #5 Ratline eyes CARRIED (head redesign — 2 surgery failures stand); #6/#7 open. Ebert v5 re-score dispatched → EBERT_V5_ENEMY_RESCORE.md.
- **Conductor:** tracks.md rows 10/11 + future-8 advanced; setup_state.json rewritten to night state; NIGHT_HANDOFF_2026-12-31.md = the morning read (engine-loss decision, exposure creative call, mega re-bind, v5 UE import swap).
- **Ledger:** NIGHT-045..049 rows (cycle 1, cycle 2, cycle 3+revert matrix, handoff/conductor, scores when Ebert lands).

---

## [2026-12-28] EVENING AUTONOMOUS PASS — harbor strip LIVE, package crash root-caused + fixed, surgery verdicts, crew evidence, staged content hauls
> **Verse of the entry — Luke 6:46 (ESV):** "Why do you call me 'Lord, Lord' and not do what I tell you?" *Why: the zero-trust audit caught the fix scripts committed while the load-bearing uassets sat unstaged — claiming the fix without shipping the bytes is exactly this verse, and a bundle cut from committed state would have re-shipped the crash to Main.*

- **Status:** 16+ local commits (push HELD per standing order), 0 victories claimed, 0 regressions. First Win64 package since Oct 22.
- **Bestiary v4 — surgery + re-score:** Ebert 4.7 → rig retune (blown pools killed 5/5, clip 0.0000, bg 87-122, floor 152-193) → **5.1 ITERATE** (bar 6.2, gap 1.1). Island-map color-keying + vision-named targets + DRY_RUN-first surgery: **Drifter tab DELETED + filament symmetry FIXED (vision-verified)**; **Ratline eyes FAILED ×2** (crown lenses were crest decor, not eyes; emissive snout-base knobs unreadable — no eye geometry at a readable position; head redesign needed); **Harrower fragments DEFERRED** (80-island mesh, blind cutting = asset-kill risk). Generator `bestiary_enemies_v2.py` still MISSING (laptop+HTPC searched) = the enabler for the remaining deltas; projected ceiling ~6.0-6.3 with all closed. v4 imported to `/Game/Enemies/BESTIARY_V4` (5/5, 0 errors; shipping roster + MIC bindings untouched — swap is the Commander's call).
- **District crash — root cause + fix (the big one):** packaged bot round #1 crashed the render thread (45× invalid-ShaderMap + ConstructItems callstack). NOT map actors (none_slot_actors=0), NOT engine noise (Dec 17 log: 0 occurrences). Cook log root cause: Phase-1 materials built with **MaterialExpressionTextureObject** (texture REFERENCE) wired into Base Color/Roughness → "Cannot force a cast between non-numeric types" → Default Material fallback → packaged renderer crash. **Editor never caught it: -nullrhi commandlets never compile shaders — the cook is the compile gate.** Fix: in-place graph surgery (actor refs survive), TextureSample rebuild RGB→BaseColor 14/14 + R→Roughness 14/14, re-cook **0 compile failures** (was 20). Bot round #2: gameplay healthy, **0 material errors**.
- **Laptop shot limitation (honest):** bot round #2 still dies at the t=3s opening `HighResShot 1280x720` — `RenderTargetPool.cpp:95 Texture` assert on the laptop's AMD iGPU (driver 31.0.21923). Basic DX12 rendering fine (smoke passes + 3s gameplay); the offscreen-RT shot path is not. DX11 dead end (5.8 packages DX12-only). Editor SceneCapture routes dead tonight (commandlets can't tick slate; GUI editor launch failed, Dec 27 "Global shader library missing" precedent). **In-engine screenshots routed to Main** (7900 XTX, proven Dec path) via fresh non-interfering clone — evening handoff §5b.
- **Harbor strip LIVE:** 9 identity-kitbash actors placed west (lighthouse, 3 docks, 2 seawalls, fish shack, props tray, shore pad) on CC0 district materials, fresh-process readback PASS, actors 47→65. West = INFERRED harbor side (Commander confirms vs plymouth_map_design). Monoliths ANCHORED not removed (keep+anchor doctrine): 6 corbels under pillar steps, platform plinth, west quay.
- **Crew:** blank-render failure class CONFIRMED + FIXED (old EEVEE-headless reveals blank; Cycles CPU re-render 8/8 real evidence, all 4 vision-verified). Fixlists: HERMES/LIARA/GEORDI = REBUILD from specs (LIARA v1 violates 2 lock clauses), EDI v1 = DEPRECATE (v04 canonical; finger 3-5 pose-fit = v05). Gate flag: setup_state "Ebert ≥8.5" impossible on the 1-7 rubric — Commander to confirm the real crew gate.
- **Staged content hauls (awaiting Commander review):** music — 6 CC0 tracks (magic-byte + granule verified, licenses verbatim, dead ends documented); story — 4 PROPOSAL docs ~8.3k words (SYSTEM_FRAMEWORK arch untouched, Commander-owned); level design — 4 docs grounded in measured node tables (pacing, identity-landmark plan, verticality graph, waterfront concept).
- **Generator NOT lost (correction):** the "missing `bestiary_enemies_v2.py`" was a stale filename in the v4 build report — the real v4 kit generator is **`Tools/blender/bestiary_build.py`** (VERSION 2 docstring, v4 deltas documented, committed 89cec13, laptop+Main). **VERIFIED: regen reproduced all 5 tri-counts exactly.** Kit deltas executable; no recovery needed.
- **Bot unstuck fix (4 iterations, telemetry-driven):** the void frames traced to the orbit's lack of obstacle avoidance — pinned in a collision pocket at (1332,726) for 80+s. v1 wrong vector + unreachable rung; v2 vel-blip resets; v3 orbit pullback re-pinned the same pocket; v4 repeat destination; **v5 escalating-step teleport-first VERIFIED: teleports 3@45/90/135°, vel=0 windows 40→2, and the bot WON the round twice (won=1, wave=3, kills=15, 70% hit, early exit at 48.5s) — first wins ever. 8/8 HighResShots REAL_SCENE (was 4/8); shot 00006 vision-verified real greybox arena frame (HUD matches telemetry, enemies + kill on ground, monoliths by design).** Evidence: `CommandCenter/outputs/nightshift/main_shots/v5_shots/` + `main_bot_run6.log`; commits 70daf5b..2a21df8.
- **Conductor:** tracks.md rebuilt (malformed row 16 split; tracks 6/7/8/10/11 advanced), setup_state.json rewritten to tonight's state, TEMPORAL_CHECK.md NOW-section updated (standing order).
- **Ledger:** EBERT-V4R, IDENT-01, CREW-EVID-01, SWARM-1228, KIT-SURG-01 rows added.

## [2026-12-23] — Exposure fixtures (Lane 2) + EDI hand bind (Lane 3)

### Added
- **Runtime practical fixtures** in `CommanderLevelFixSubsystem`: 5 practicals (3 streetlamps + 2 harbor floods) spawn pole/head geometry + real `SpotLight`s anchored to the map's existing lamp posts, giving the exposure pass physical sources instead of flat key lights. Spawning is idempotent (`FindByName` guards).
- **Editor verification hook** (flag-gated, `-CommanderLevelFixEditor`): `Initialize` applies fixes synchronously for editor worlds (production trigger remains `OnWorldBeginPlay`); `ShouldCreateSubsystem` extended to editor only under the flag. Normal editor sessions untouched.
- **Verification tooling**: `Tools/python/verify_fixtures.py` + `Tools/ue/verify_fixtures_run.py` (asserts on `LogCommanderLevelFix` evidence, since the Python script blocks the main thread and the world cannot tick during it), `Tools/blender/edi_hand_bind.py`, `Tools/blender/fbx_skin_check.py`.

### Changed
- **EDI v04 hand bind** (`CRW_EDI_BLACKICE_v04_handbind.blend/.fbx`): `EDI_Hand_R_New` (4,012 verts) skinned to wrist + metacarpal/finger1–2 chains via pose-bone-matrix segment binding in armature space; curl test 0 bad verts; FBX round-trip verified (9 groups, ARMATURE modifier). Root-cause fix: `Bone.head_local`/`head` are parent-relative in this rig — binding must use `pose.bones[].matrix` (armature space) and transform verts through `arm.matrix_world.inverted()`.
- **EDI v03 hair pass** (`CRW_EDI_BLACKICE_v03_hairpass`) committed as the v04 parent.

### Known gaps (honest)
- Right-hand fingers 3–5: **rest-pose/sculpt mismatch, not missing geometry** (diagnosed after v04). The sculpted `EDI_Hand_R_New` is a curled grip occupying x∈[-31.3,-22.3], y∈[-45.9,-38.1], z∈[131.5,143.3] in armature space, but the rig's metacarpal1/finger2 segments point away from that volume (metacarpal1 exits the bbox toward +x; finger2-1 head sits below y=-45.9). Proximity binding therefore skins only finger1 (segment passes through the mesh). The real fix is pose-fitting the finger chains to the sculpt, then re-binding — a visual-gate task, deferred until it can be reviewed. v04's finger1–2 groups are relative-proximity weights, not a fitted skin.
- Next-tick retry in the editor hook is best-effort; `UnrealEditor-Cmd` may exit ~2s after the Python script returns before any world tick. Fixture spawning itself is deterministically verified; anchor-dependent fixes (pit rim, pillar ledges) verified once at 31 changes via the deferred path.
- Live packaged-game capture of the fixtures is still the round-044 gate (MAIN-dependent).

### Verse
> "And whatever you do, work heartily, as for the Lord and not for men." — Colossians 3:23 (ESV)

> Chosen because tonight's work was invisible verification plumbing — hooks and harnesses nobody will ever see — done heartily anyway, because a fix you cannot prove is a fix you cannot trust.

---

## [2026-12-17] — History attribution purge + portfolio path fix

### Changed
- **Purged external-AI co-author trailers from repository history.** Two 2026-10-21 commits (boss audio bank; FSR upscaler profile) carried `Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>` trailers — false attribution written by a routed subagent model self-identifying, not actual Claude Code involvement. All file content in those commits is Gillsystems' own work. History rewritten message-only: trees byte-identical (`3308e499`), all 246 commits and 2 merges preserved. Commander directive 2026-12-17: "that shit is ours." Pre-purge history kept at `refs/backup/preclaudepurge-20261217` + local backup bundle.
- **Portfolio ROSTER path updated** for the sibling repo rename Gillsystems_games → Gillsystems_Deadwood.

### Verse
> "If we confess our sins, he is faithful and just to forgive us our sins and to cleanse us from all unrighteousness." — 1 John 1:9 (ESV)
>
> Chosen because this purge is a cleansing of the record: false credit that was never earned is removed, and the work stands under its own name.

---

## [2026-10-19c] — Encounter layout + horror lighting in M_Blockout01

### Added
- **18 encounter actors populated into M_Blockout01** (headless commandlet): 9 enemy encounter markers (3 Drones, 2 Zealots, Phantom, Brute in the pit, Golem on the platform, Nor-Easter Titan boss at north wall), 6 pickups/keycards (health+red keycard in pit risk/reward, armor on platform, 2 ammo, green keycard on pillar top), 3 weapon spawns (starter Puckle by PlayerStart, Mayflower mid-arena, Rocket guarded on platform)
- **Horror lighting beats** — 4 point lights (pit red, pillar key-green, boss cold blue, spawn warm) + exponential height fog actor, matching level1_bible.md's HORROR tier
- **Scale normalization** — every mesh auto-scaled to its per-type target height from real mesh bounds (drones 60uu … titan 300uu, pickups 40uu, weapons 60uu)
- **`Tools/python/spawn_probe.py`** — spawn-API diagnostic harness (isolated the spawn failure class in one engine boot)

### Fixed
- `spawn_actor_from_object` returns NULL for EVERY input in this engine build (proven by probe: engine cubes, FBX meshes, both APIs, fresh level) → populate now uses `spawn_actor_from_class(StaticMeshActor)` + `set_static_mesh()` (probe-proven, 18/18)
- `BoxSphereBounds.extent` doesn't exist from python → `box_extent` (half-extents, x2)
- `target_height` rules keyed on asset prefixes (`E_/P_/W_`) while labels use `ENC_/PU_/WP_` — every spawn had silently fallen through to the 100uu default; fixed to real label prefixes
- Actor-list dedup APIs all removed in this 5.8 build (`EditorLevelLibrary.get_all_actors_of_class`, `UnrealEditorSubsystem.get_all_level_actors`, `World.persistent_level` — all AttributeError) → documented pitfall: restore map from git for clean re-runs
- `fog_density` read-only from python → keep component default 0.02

### Verse
> *“So we built the wall... for the people had a mind to work.”* — Nehemiah 4:6
> Chosen because this leg was literally wall-building — placing encounters into the arena map at 2am with the fleet humming is the same unglamorous, wholehearted construction the verse celebrates.

## [2026-10-19e] — Audio + combat tuning docs + actor-listing API recovered

### Added
- **`Docs/generated/sound_design_list.md`** (7.1K) — 6-weapon SFX table (reload explicitly 'none — instant hold-refire per contract'), all-6 enemy vocal/telegraph table, per-beat ambient beds, 3 music cues (foghorn/ship bell/distorted accordion/timpani), gib audio pooling spec, Content/SFX naming convention + file tree
- **`Docs/generated/weapon_stats_table.md`** (5.7K) — tuned per-weapon stats (fire rate, hitscan/projectile, damage, spread, ammo economy), ammo math for full arena clear, TTK-per-enemy table with recommended weapons, boss phase-2 storm note, difficulty scalar knobs
- **`Tools/python/api_inventory_probe.py`** — dir() inventory harness for editor APIs

### Fixed
- **Actor-listing API name recovered** (apilist_run1): `EditorActorSubsystem.get_all_level_actors()` exists and works — my earlier chain called `get_all_actors_of_class` (exists nowhere), `UnrealEditorSubsystem.get_all_level_actors` (wrong class), and `World.persistent_level` (not python-exposed). populate_encounters.py dedup chain now uses the real names; earlier "APIs removed" note corrected
- sound_design_list.md token-cap truncation spliced + completed

### Verse
> *“Praise him with tambourine and dance... with strings and pipe!... with loud clashing cymbals!”* — Psalm 150:5-6
> Chosen because this commit is the audio kit — the sound doc literally specifies the cymbals, and the whole entry is about the orchestra of the thing.

## [2026-10-19d] — Design docs generated on local inference (Main Qwen3.8)

### Added
- **`Docs/generated/level1_bible.md`** (5.9K) — Plymouth Dark beat sheet, encounter rationale, 2 secret designs, verticality metrics, blockout checklist
- **`Docs/generated/blueprint_build_spec.md`** (19.8K) — node-by-node UE 5.8 build spec for tomorrow's editor session: BP_Player (600uu/s movement table), BP_Weapon base + 6 children (zero reload nodes, by contract), BP_Pickup, BP_Enemy + gib pooling, WBP_HUD, GameMode wiring, ordered Build Order Checklist + Definition of Done with acceptance criteria
- Generated entirely on Main's local Qwen3.8-27B (3 inference passes, zero cloud) — truncated passes spliced and completed, generic drift trimmed

### Verse
> *“By wisdom a house is built, and by understanding it is established; by knowledge the rooms are filled with all precious and pleasant riches.”* — Proverbs 24:3-4
> Chosen because these two documents ARE the house's blueprints — the level bible is the understanding, the build spec is the knowledge, and tomorrow's editor session fills the rooms.

## [2026-10-19b] — Blender→FBX→UE leg complete

### Added
- **14 Blender blockout meshes** (portable Blender 4.2.23 LTS, fully headless `-b`) — 3 weapons (Pilgrim Puckle, Mayflower Cannon, Harbor Wreck Rocket), 5 pickups/keycards (health cross, armor shard, ammo box, green+red keycards), 6 enemy proxies (one per weapons_enemies_v1.json enemy) — sources in `Tools/blender/out/`
- **26 UE assets imported headless** — `Tools/python/import_weapons_fbx.py` commandlet: 14 static meshes + 12 materials into `/Game/Weapons`, imported=14 failed=0, zero Python errors (verified against run log)

### Fixed
- `--out` argv parsing in both Blender scripts (flag was consumed as the output path; exports had landed in a stray `--out` directory — relocated and parser corrected)

### Verse
> *“And I am sure of this, that he who began a good work in you will bring it to completion.”* — Philippians 1:6
> Chosen because leg one (map) flowed straight into leg two (assets) with the same pipeline — the "good work started" here is literally the sovereign asset loop completing itself.

## [2026-10-19]

### Added
- **Headless UE 5.8 content pipeline LIVE** — `PythonScriptPlugin` + `EditorScriptingUtilities` enabled in `.uproject`; `Tools/python/blockout_map.py` ran via `UnrealEditor-Cmd -run=pythonscript` and produced **M_Blockout01.umap** (23 actors: arena floor, walls, pillar, 8 cover blocks, platform + ramp, hazard pit ring, PlayerStart, sun) — verified on disk, 11.6 KB
- **Sovereign local-inference content pass** — `Docs/generated/weapons_enemies_v1.json`: 6 escalating weapons (Pilgrim Puckle → Harbor Wreck Rocket) + 6 Plymouth-themed enemies (Barnacle Drone → Nor-Easter Titan), generated on Main's Qwen3.8-27B (no cloud)
- **Blender→FBX→UE pipeline scripts** — `Tools/blender/weapon_blockouts.py` (3 weapon blockout meshes, pure primitives) + `Tools/python/import_weapons_fbx.py` (headless FBX import commandlet)

### Fixed
- Reverted stale 2026-09-30 uncommitted edit to `The_Commander_Boomer_Shooter.md` (said "GoDot" + flipped the no-reload rule — both contradict the locked UE 5.8 design contract); diff preserved as patch in temp before revert

### Verse
> *“But as for you, be strong and not give up, for your work will be rewarded.”* — 2 Chronicles 15:7
> Chosen because this is the first all-night build of the sovereign game pipeline — the grind of tonight (headless commandlets, mirror hunting, plugin forensics) is exactly the "work" this verse promises is not wasted.

## [2026-09-22]

### Added
- **UE 5.8 Blueprint project initialized** — Project structure + design brief (commit cef143e)

### Verse
> *"Whatever you do, work at it with all your heart, as working for the Lord."* — Colossians 3:23
> Chosen because this is the Commander's personal project — every polygon, every blueprint node, is an offering.

## [2026-10-21] X-COM Enemy Pass + Command Center + Aux Vision Repair

- **Aux vision repaired.** `auxiliary.vision` in `%LOCALAPPDATA%\hermes\config.yaml` repointed
  from `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` to
  `minimax/minimax-m3.1-flash:free` (provider `custom:openrouter`) per Commander directive.
  Verified end-to-end: `vision_analyze` on a synthetic probe image returned an accurate
  description (red block upper-left, blue block lower-right). Ebert's eyes work again.
  Backup of the pre-patch config retained as `config.yaml.bak-2026-10-21-*`.
  Scope note: only `auxiliary.vision` was touched. The `delegation`, `providers`, `model.default`,
  and `compression` blocks belong to another lane and were not modified.
- **5 true-3D X-COM enemies built** (`Tools/blender/bestiary_enemies.py`, Blender 4.2.23 LTS, headless):
  Graytide, Ratline, Drifter, Bulwark, Harrower. Original 1994 *UFO: Enemy Unknown* roster,
  modernized (chitin/armor/plasma materials, emissive eyes + power cores, sane polycount
  1.9k-3.7k tris). Each ships with the "reveal" light rig that reproduces the 1994
  terror-mission reveal - hard cold key, colored alien rim, low under-glow.
  Output: `Tools/blender/out_bestiary/` - 5 FBX + 5 lit preview PNGs (720x900) + `bestiary_manifest.json`.
- **Command Center live** - `CommandCenter/serve_outputs.py` serves a single dashboard at
  `http://10.0.0.93:8899/` aggregating fleet node status, swarm ledger, task queue, agent
  output slots, renders, Blender kit, UE content inventory, design docs and git state.
- **Swarm harness** - `CommandCenter/SWARM_TASK_QUEUE.md` (8 tasks),
  `CommandCenter/SWARM_LAUNCH_PACKETS.md` (5 ready-to-paste window prompts, 2x HTPC + 3x Main),
  `Tools/blender/blender_turn_htpc.sh` (flock-serialized Blender turns - the HTPC has
  ~5GB free and a second concurrent Blender would OOM the node).
- **Ebert re-armed** with his own rubric (`Agents/Ebert/designs/zero_trust_likert_rubric.md`,
  7 weighted axes, 6.2 pass bar, screenshot-as-evidence, no rounding). Scoring the enemy
  kit and defining the bar for level design, background textures and lighting.

> Psalm 33:6 (ESV) - "By the word of the LORD were the heavens made; and all the host of them
> by the breath of his mouth." Chosen because every asset in this pass is made by command,
> and the swarm only executes what is spoken to it.

## [2026-10-21b] — Arena integrity: poisoned commit, missing floor hole, buried ramp

### Fixed
- **The arena was never actually restored.** Commit `0a2e558` enshrined a REVERTED map:
  the git blob for `Content/Maps/M_Blockout01.umap` is 50,181 bytes / 25 actors, not the
  80,624-byte / 46-actor level. Chain of custody, recovered from the logs: the restore did
  hit disk at 01:12:51 (`[LEVELDUMP] on-disk umap after: 80624 bytes`), and 18 seconds later
  a builder's `git checkout` destroyed it - and the commit then froze the destroyed file.
  **Rule adopted: the blob size inside the commit is now the only proof. A dump reads the
  editor's in-memory world and proves nothing about the file on disk.**
- **The floor had no hole at all.** `BO_Floor` was a single unbroken 40x40m plane at z=0, so
  the pit, its rim, `ENC_Brute_Pit`, `PU_KeyRed_Pit` and `PU_Health_Pit` sat *underneath* the
  floor surface - invisible and unreachable. The renders were cutting the floor open to
  depict a level the map did not contain.
- **The NE ramp was buried in the platform.** `BO_Ramp_NE` at (950,950) sits inside the
  platform footprint (800-1600), so it never reached the floor and the Golem encounter on
  the platform had no approach.
- **`Tools/python/fix_pit_and_ramp.py`** (new): derives the floor surface height `S` from the
  live mesh (plane -> `loc.z`, cube -> `loc.z + scale.z*50`), re-cuts the floor around the pit
  with the same mesh, drops the pit floor 100u below `S`, rebuilds the rim as 200u walls
  (100u proud of the floor), re-places `BO_Ramp_NE` clear of the platform footprint, and
  self-verifies the resulting ramp tilt from the actual transforms.
- **UE 5.8 commandlet pitfall: `-script=` needs FORWARD SLASHES.** With backslashes, `FParse`
  truncated the value at the first backslash run - `C:\Users\Gillsystems Laptop\source` -
  so every script load died with `Could not load Python file`, the run still printed `[DONE]`,
  and the map was never touched. Every historical success in this repo used forward slashes.
  `Tools/python/run_arena_fix.bat` now uses the forward-slash form verbatim, plus a
  pre-flight existence check and a `tasklist | findstr` guard (the guard had been calling
  MSYS `find`, which silently failed).
- **Own-vision pass caught a disqualifying defect before the critic did.** The v2 Drifter
  still shipped five legs each ending in a rounded glowing cyan orb - the exact defect
  named in round 1 - and the v2 lighting renders came back with rim 2/7 and under-glow 3/7
  against a rig whose own `verification.json` showed `under_energy` of 1.2W and a face-zone
  `p99_lum` of 1. Both were re-steered with hard numeric acceptance criteria before any
  scoring pass ran.

### Changed
- Level builder permanently hard-stopped from `UnrealEditor-Cmd`, commandlets, populate/apilist
  /dump scripts, git, `Content/Maps/**` and `Docs/generated/level_transforms.json`. Blender-only.
- The map and dump leg is assistant-owned. Builders do not commit.

### Verse
> *"But be doers of the word, and not hearers only, deceiving yourselves."* - James 1:22 (ESV)
> Chosen because this entry is entirely about the difference between hearing a report
> ("[DONE]", "TOTAL=46", "restored") and doing the thing (reading the file, checking the blob).

## [2026-10-21c] — The pit is real: floor cut open, ramp landed on the platform

The arena map said one thing and the renders said another. The renders showed a pit the map did not
contain, and a ramp buried inside the platform it was supposed to reach.

**Root cause (two separate defects, both confirmed against the live map, not against a stale JSON):**
1. `BO_Floor` was a single unbroken 40x40m plane at z=0 with no hole cut in it. The pit, its rim,
   `ENC_Brute_Pit`, `PU_KeyRed_Pit` and `PU_Health_Pit` all sat *under* the floor surface — invisible
   and unreachable. The pit was a drawing, not a place.
2. `BO_Ramp_NE` was at (950, 950) — inside the platform footprint (800..1600) — so it was buried in the
   platform and never reached the floor.

**Fix:** the floor is now four segments (N/S/E/W) around a real hole spanning x[-1525..-875] ×
y[-1525..-1075]; the pit floor sits 100 units below the arena floor at z=-100; the rim walls are 200
units tall (100 proud of the floor) with a 2m entrance gap in the east wall; the pit's three actors
were moved down onto the pit floor; and the ramp was rebuilt from the platform's own measured top
(z=500) and south edge (y=800) so its high end lands exactly on the platform lip and its low end
exactly on the arena floor (pitch 18.4 degrees, roll -18.435).

**Verified, not assumed:** the fix script reads every dimension from the live actors, and the run log
records `ramp roll=-18.4 high end z=500 (want 500) low end z=0 (want 0) ok=True`. The refreshed
transform dump shows 50 actors (floor 4 · wall 4 · cover 8 · pillar 1 · platform 1 · ramp 1 · pit 6 ·
ENC 9 · PU 6 · WP 3 · light 5 · fog 1 · playerstart 1) and the map grew 80,624 -> 86,437 bytes.
The blob size was verified inside the commit, because the last three "restores" of this map were
poisons.

*Proverbs 25:2 (ESV) — "It is the glory of God to conceal a matter: but the honour of kings is to
search out a matter." This mission was the search: three separate map states claimed the same arena,
and only reading the live geometry, not the intent, told us which one was real.*

## [2026-10-21d] — The green keycard is climbable, and the geometry is measured, not guessed

### Added
- **Pillar climb spiral** — 3 ledges (`BO_PillarStep_1/2/3`) spiralling up `BO_Pillar_Center` (top = 600uu) with walking surfaces at 200 / 390 / 580uu. Every rise is 200 / 190 / 190uu against the 250uu jump budget, so the green keycard on the pillar top is reachable. It was never a soft-lock (the bible's alternative reward is 200 health), but it was unjumpable as built.
- **World-space ramp endpoint probe** — `Tools/python/dump_level_transforms.py` now records `rec['ends']`, the two end points of every ramp measured from the live actor (right vector x half-extent x scale), instead of leaving the renderer to guess a roll sign.
- **Location-aware ramp verification** — the arena fix script now requires the platform ramp's high end to land within 150uu of the platform's south edge, not merely at the right height.

### Fixed
- **Renderer builds ramps from engine truth** — `Tools/blender/render_level.py` places each ramp at the midpoint of its measured ends, with the true slope length and a slope-aligned rotation (radians, metres), and draws the new ledges as cover blocks. The previous Euler guess could put a ramp metres from where it stands.
- **Pit exit ramp roll sign** — the first build put the deep end at z=0 and the floor end at z=-100; the script's own measurement caught it and the corrected build gives deep end z=-100 / floor end z=0.
- **Pillar lookup** — the climb step searched for a `BO_Pillar` actor that does not exist (the real actor is `BO_Pillar_Center`), so the ledges were never created and the map save silently no-op'd. The lookup is now a `BO_`-prefixed fuzzy match that cannot grab the keycard actor or its own ledges.

### Verified
- Engine-measured ramp ends in the refreshed dump: `BO_Ramp_NE` high end (1120, 800, 500) — exactly the platform's south edge — low end (1120, -700, 0) on the arena floor. `BO_Ramp_Pit` deep end (-1055, -1300, -100), floor end (-875, -1300, 0).
- The fix log records `ramp roll=-18.4 high end z=500 (want 500) low end z=0 (want 0) high y=800 (want 800) ok=True` and `pillar climb route OK - every rise is within the 2.5m jump`.
- Map grew 87,927 -> 92,202 bytes and now holds 54 actors (3 more than before: the climb ledges).

### Verse
> *"Test everything; hold fast what is good."* — 1 Thessalonians 5:21 (ESV)
> This leg replaced guessed geometry with measured geometry: the engine reports where each ramp actually ends, and the climb ships only because every rise was proven inside the jump budget.

### 2026-10-21e - Cameras re-aimed at the geometry the engine actually built

- The pit and platform frames were still aimed for the old guessed ramp positions. Once both ramps
  were rebuilt from engine-measured end points, the NE ramp's foot sat 15m from where the old
  eye-level camera stood, so the ramp fell out of frame and the platform read as unreachable.
- `CAM_PLAT` now stands behind the ramp's foot and looks up the slope; `CAM_PITRAMP` looks down the
  pit exit ramp from over the rim. Both landings are in frame in both shots.
- `gameplay_06_pitramp.png` is new: the pit exit ramp in close view, solid geometry with visible
  thickness and underside.
- Fixed the `ramp_geo` call site: the helper now returns a rotation, and the old one-line call was
  unpacking that rotation into the material slot, which aborted every gameplay frame with
  "sequence expected at dimension 1, not 'Material'".
- Verified by vision on the fresh renders: the pit is a genuine sunken recess with a flush exit ramp;
  the platform ramp is one continuous slope with both landings visible and no gap; the pit ramp shows
  real thickness with a solid landing at each end. All 9 frames are byte-verified against the copies
  the dashboard serves at `http://10.0.0.93:8899/file/CommandCenter/outputs/level/<name>`.

> *Psalm 119:105 (ESV) - "Your word is a lamp for my feet, a light on my path."* The camera had to be
> re-aimed at the path that was actually built, not the one we assumed.

### 2026-10-21f - Five X-COM enemies rebuilt, imported into UE 5.8, and the triangle claim retracted

- **Enemy v3 is live.** All five X-COM models rebuilt from scratch and published to the dashboard
  (`CommandCenter/outputs/enemy_models/`): hero shot, turnaround, human-scale reference and a
  shape-only silhouette plate per enemy.
- **The Drifter's five descending legs with glowing feet are gone.** The body is now one continuous
  swept manta planform from tip to tip, with a low segmented glowing dorsal core and two hair-fine
  filaments trailing off the rear. Verified two ways: a bottom-up orthographic silhouette render shows
  a single smooth planform, and the mesh's lowest vertex is one centred head pod at z = 0.902 - nothing
  hangs below the body.
- **All five FBX are imported into Unreal Engine 5.8** at `/Game/Enemies/BESTIARY/`, each verified by
  reloading the saved asset from disk in a separate read-only editor session. Collision is
  `Use Complex as Simple` on all five (written straight to `BodySetup.CollisionTraceFlag` - UE 5.8 has
  no `set_collision_complex_as_simple` helper). Import report:
  `Docs/generated/bestiary_ue_import_report.json`.
- **Triangle-count reconciliation - a claim is retracted.** A separate audit re-imported each exported
  FBX into Blender and counted triangles on the raw mesh: the FBX files are complete and match the
  Blender build manifest exactly (Graytide 7308, Ratline 5764, Drifter 2184, Bulwark 5216, Harrower 6252).
  UE 5.8's import retains only 39-91% of those triangles. The earlier statement that the imported
  counts "match the Blender manifest exactly" was **wrong** and is retracted. The Blender-side export
  is sound; the reduction happens in UE's import pass (degenerate/duplicate removal on geometry
  assembled from joined primitives). **In-engine visual parity against the approved hero renders is
  still unproven** and is the next gate.
- Disclosed limits from the build lane, carried forward deliberately: the contact shadow is a render
  rig (painted occlusion patch + a 700 W near-vertical spot), not baked geometry, so the engine needs
  its own shadow solution; procedural materials do not survive FBX and need texture bakes; LODs,
  collision meshes and import-ready gameplay assets are out of scope for this pass; the Graytide's lit
  shoulder caps still read as ball joints at 900 px and the Ratline's head/neck still shows a seam.

> *Deuteronomy 25:15 (ESV) - "You shall not have in your bag two differing weights."* One honest scale
> for the models and one for the engine: the numbers had to reconcile before anyone signed off.

### 2026-10-21g - The level finally wears its own materials

- **The level was wearing flat paint.** `Tools/blender/render_level.py` built every material as a flat
  Principled base colour with no image texture node anywhere in the file. Six finished procedural
  albedos - concrete, brick, rusted steel, trim sheet, wood planking - were sitting on disk, and the
  gameplay renders used none of them. Ebert caught it as the highest-leverage fix in the project.
- **Now wired.** All five gameplay materials load their albedo and normal map, projected in WORLD space
  with a box projection so a scaled box never stretches its texture, and the flat grade is multiplied
  over the albedo so the level keeps its deliberately dark grade instead of being washed out by the
  texture. One tile per metre instead of one per 4.5 m, so the grain actually resolves on screen.
- **Verified by looking, not by asserting.** The floor now reads as gritty wet concrete in the render
  (vision check on `level_perspective.png`). The mood is unchanged - still a dark tactical arena, deep
  shadows, localised green and pink light.
- **Honest limit, carried forward:** the low cover blocks, walls and platforms still read as flat
  shapes. That is a LIGHTING gap, not a mapping gap - their vertical faces are unlit, and unlit surface
  shows no material. A level fill-light pass is queued for the next level build, deliberately held
  until Ebert's level verdict is issued so the frames it is scoring are not rewritten underneath it.
- Also fixed: the ramp material lost its assignment during the re-grade and the render died on
  `KeyError: 'ramp'` - caught, repaired, and the full nine-frame set re-rendered clean. Cycles samples
  cut 24 -> 12 with denoising on, taking a nine-frame pass from about seven minutes to under three.
- The enemy manifest now records `weapon_visibility` per enemy. The Ratline and Bulwark weapons are real
  geometry in the FBX but do not read in the published hero render - a rig and framing defect, not
  missing geometry. The manifest no longer implies otherwise.

## 2026-10-21 - UE 5.8 API migration + compute relocation to MAIN

- **Fixed all 45 compile errors** that blocked the UE 5.8 build of `TheCommanderGame`:
  - `CommanderLevelFixValues.h` - 18 bare constants were missing type specifiers (`C4430`); every one is now `inline constexpr double`, which also cleared the cascade of undeclared-identifier errors in the subsystem.
  - `CommanderLevelFixSubsystem.cpp` - `GetLocalBounds()` in 5.8 takes `FVector& Min, FVector& Max` by reference instead of returning a box; call updated.
  - `CommanderPlayerController.cpp` - UE 5.8 API migration: `FInputModeGameOnly` exposes only `SetConsumeCaptureMouseDown` (cursor/mouse-lock moved to `UGameViewportClient`); `UInputSettings::AxisMappings`/`ActionMappings` are private, replaced with `GetAxisMappings()`/`GetActionMappings()`; `FInputKeyEventArgs` now requires the `CreateSimulated` factory; `FTimerManager::SetTimer` now takes a leading `FTimerHandle&`.
- **Upscaler plugin scoping corrected** in `TheCommander.uproject`: FSR, DLSS, StreamlineNGXCommon and XeSS now use `PlatformAllowList: ["Win64"]` (was `TargetAllowList`, which silently excluded them from packaged Win64 builds).
- **Compute relocated**: the build was moved off the Ryzen 5 4500U laptop onto the Ryzen 9 5900X at MAIN (12 cores / 24 threads), per the fleet compute-tier order MAIN -> HTPC -> DECK.
- "Test everything; hold fast what is good" (1 Thessalonians 5:21, ESV) - reason: every 5.8 API break had to be caught and verified against the real engine source before shipping a buildable package.

## [2026-10-22] — Doctrine amendment: the shipped runtime is UE5/C++, not Rust

### Changed
- **`Docs/generated/roster_bible.md` §9 and `Docs/generated/roster_bible.json` now describe a UE5 5.8 / C++ ship runtime** — Commander Gill's standing decision (2026-10-22, "nah, stay with C++ then - adjust specs"). The boundary table's logic column is C++ Unreal module code (damage math, AI state machines, encounter scripting, weapon stats, audio scheduling, taunt selection, difficulty scalars, score); the engine column stays UE5/Blender content (meshes, skeletons, materials, lighting, particles, audio assets).
- **`roster_bible.json` is still the ONLY interface** — reworded for a C++ consumer: the C++ runtime reads the numbers verbatim and a build-time generator emits the C++ stat tables from the JSON, so no value is ever re-typed by hand and the two can never drift.
- **`Docs/generated/roster_bible.json` `engine` / `portability` fields updated** — `engine` now reads "Unreal Engine 5.8 + Blender 4.2.23 (authoring); C++ / UE5 runtime (ship)"; `portability.logic` is "pure C++ (UE5 module code)"; `portability.contract` states the C++ runtime reads the numbers verbatim. Bible version bumped 1.1 → 1.2 (JSON `version`, `amended`, `generated`, and the MD header + Amendment 1.2 line).
- **New `Tools/python/gen_roster_bible.py`** — the generator that owns the boundary doctrine and renders both `roster_bible.md` and `roster_bible.json` from it. It is idempotent, refuses to write while any "rust" runtime wording survives, and `python Tools/python/gen_roster_bible.py --check` fails if either generated file drifts from the doctrine.
- **Linux portability note re-pointed at UE's platform-agnostic APIs** — the WAV read path is now `FFileHelper` / `IFileManager` plus a hand-rolled RIFF parser instead of a Rust `std::fs` reader.

### Verse
> *"Plans fail for lack of counsel, but with many advisers they succeed."* — Proverbs 15:22 (ESV)
> Chosen because this leg is the counsel landing: the Commander heard the options and chose C++, and the specs are now adjusted to match that advice instead of the plan failing for want of it.

## [2026-10-22b] — Standalone Win64 build: compiles, cooks, packages, and boots on AMD with FSR

### Added
- **`Tools/ue/package_and_smoke_win64.bat`** — the repeatable sovereign build lane: builds the standalone game target, cooks, stages, packages, archives, and then **boots the shipped `.exe` and checks it survives first frame**. "It compiles" is not "it plays"; this script proves both in one run and reports a machine-readable verdict (`BOOTED` / `FATAL_VIEWPORT` / `FAIL`) plus `FSR=ENGAGED` and `INPUT_AUDIT=OK`.
- **`Docs/generated/ZERO_TRUST_CONFIG_AUDIT.md`** — 9 findings, every one cited to a real file+line or a real engine log captured on MAIN. Verdict: **PASS WITH ONE FIX APPLIED**.

### Fixed
- **CRITICAL — the packaged standalone build died on the first frame.** XeSS Frame Generation (XeFG) hijacked the D3D12 swap chain and failed to create one: `LogXeFGSDK: Error: Failed to create swap chain: 0x887a0022` (`DXGI_ERROR_NOT_CURRENTLY_AVAILABLE`) → `LogXeFGRHI: Error: Failed to create XeFG swap chain, result: -17` → `LogD3D12RHI: Error: hr failed at WindowsD3D12Viewport.cpp:162` → `Fatal error: Failure creating: D3D12Viewport`.
  - **Not an FSR problem and not GPU-specific.** The same run logged `LogFSR: Successfully initialized FSR Upscaling provider using version '4.1.2 *'` — FSR initialised cleanly *before* the crash. XeFG is the Intel vendor path (`libxell.dll` 1.3.2) and it does not own the swap chain in an AMD-first build.
  - **Fix:** `r.XeFG.OverrideSwapChain=0` in `Config/DefaultEngine.ini` (line 114) — the project-level equivalent of the engine's `-XeFGOverrideSwapChainDisabled` switch, but **baked into the shipped `.exe`** so the crash cannot recur on any machine. XeSS *upscaling* (XeSS 3) is a separate module and is unaffected.
  - **Re-verified by re-packaging and re-smoking with no command-line workaround:** `LogConfig: Set CVar [[r.XeFG.OverrideSwapChain:0]]` → `LogXeFGRHI: Display: Override swap chain: 0` → map loads → clean exit.

### Verified (measured on MAIN — Ryzen 9 5900X, RX 7900 XTX, UE 5.8)
- Editor target compile: **218 actions, 108 s, 0 errors / 0 warnings**. Game target compile: **79.57 s**, `Result: Succeeded`.
- Cook: **543 packages**, 0 errors, 1 warning — and that single warning is the per-node device-profile gate *working as designed* (`r.Shadow.MaxCSMResolution` set by `SetByScalability` is correctly outranked by `SetByProjectSetting`).
- Package: **`BUILD SUCCESSFUL`**, `AutomationTool exiting with ExitCode=0`, 1.5 GB archive, 34.85 s `BuildCookRun`.
- Shipped `.exe` boots: `LoadMap: /Game/Maps/M_Blockout01` → `ACommanderGameMode::InitGame map=M_Blockout01 controller=CommanderPlayerController pawn=CommanderCharacter` → `PlayerController ... ready` → `Engine is initialized` → clean exit.
- **FSR is live on AMD: `LogFSR: Successfully initialized FSR Upscaling provider using version '4.1.2 *'`.** The UE plugin stays pinned at 4.1.1; **4.1.2 comes from the Adrenalin driver (26.10.1)** — driver-side, exactly as the FSR research concluded. **No 4.1.2 plugin pin added.**
- **The `-CommanderInputAudit` harness is WORKING, not broken** — it prints map, game mode, controller, pawn, `PlayerInput`, `InputComponent`, `PlayerStart` (`V(Y=-1500.00, Z=100.00)`), pawn location/rotation/velocity, plus all 8 axis and 5 action mappings, live in the packaged build. It fires on the tick *after* map load, so a harness that quits inside the same `ExecCmds` block exits before the audit prints.
- All three upscaler families compile and link: `FFXFSRApi`, `FFXFSRSettings`, `FFXFSRTemporalUpscaling` (FSR) plus the DLSS, XeSS and `StreamlineNGXCommon` modules. FSR primary; DLSS and XeSS retained for compatibility.
- The runtime level-fix subsystem executes correctly **in the packaged build**, not just the editor: 12 changes applied (pit rim × 5, ramp, pillar ledges × 3, cover blocks × 2, keycard beacon).

### Corrected
- The first `BUILD_EXIT=6` was **not** a bad target name — `TheCommanderGameEditor` is a real target (`Source/TheCommanderGameEditor.Target.cs`). The actual cause was `Unable to find plugin 'FSR' (referenced via TheCommander.uproject)`, because `Plugins/` is gitignored and a fresh clone carries no plugin payload. Provision with `python Tools/ue/fetch_upscaler_plugins.py` (SHA-256 verified, 0 downloads from a warm cache). A UBT exit code is not a diagnosis; the message above it is.

## [2026-10-22c] — Validation matrix: MAIN ✅, LAPTOP ✅, STEAM DECK ❌ (wrong artefact)

### Verified
- **MAIN (RX 7900 XTX, D3D12/SM6)** — boots, map loads, FSR 4.1.2 live, 16 input bindings, clean exit. *(unchanged from 2026-10-22b)*
- **LAPTOP (integrated AMD Radeon, no discrete GPU)** — **PASS**. The iGPU reports **Feature Level 12_1 / shader model 6.7** (binding tier 3, wave ops, atomic64), and the RHI makes the correct call: `LogRHI: RHI D3D12 with Feature Level SM6 is supported and will be used.` Map loads, `ACommanderGameMode::InitGame` → player spawned → `PlayerController ready`, FSR swapchain provider registered, DLSS correctly skipped (`kFeatureDLSS_G` — no NVIDIA GPU), **zero fatals**, clean exit. The XeFG fix is not MAIN-specific.

### Known gap (every target)
- **CORRECTED 2026-10-22:** this entry originally claimed the package ships no PSO cache and that
  this cost ~187 s on the laptop. **Both halves were wrong.** UE 5.8 already ships and loads the
  global shader library (8239 unique shaders, confirmed in the log), and the shipped build reaches
  playable — engine initialized, FSR live, input audit complete — in **11.1 s** on the laptop's CPU
  iGPU. The 187 s figure was the whole process lifetime, dominated by teardown after
  `ExecCmds="quit"` fired during init. The new build is **not** faster; the old measurement was
  wrong.

### Steam Deck — verdict
- 1.5 GB package transferred to `/home/deck/AI/TheCommander_Win64`; RDNA 2 Vulkan/RADV live; `Proton 11.0` and `GE-Proton7-28` present; X/Wayland solved (`DISPLAY=:0`, `WAYLAND_DISPLAY=wayland-0`, `XAUTHORITY=/run/user/1000/xauth_iabMRX`).
- **Three blockers, and the third is decisive:** (1) Proton 11.0-100 fails to build a fresh prefix — `Error while copying to ".../drive_c/windows/system32/amdxcffx64.dll": No such file or directory`; (2) the Deck has **~1,360 MB available with 4,866 MB already swapped** (llama-server holds 1.0 GB RSS); (3) **this artefact is D3D12**, and UE5 under Proton means **vkd3d-proton** — an experimental, unsupported path for UE5.
- **Therefore the Windows D3D12 build is not the Steam Deck deliverable.** The Deck needs a **native Linux/Vulkan build** of the same C++ project. That requires the UE 5.8 **Linux** engine (Epic login — a Commander action) and a Linux box with RAM headroom (killing the Deck inference window — a Commander action under window-owns-inference). The Linux cook/package/ship/verify half is fully Hermes-autonomous once those clear.

### Verse
> *"Do not love money or silver or gold or fine clothing or luxury clothing; but pursue righteousness and faithfulness and love, with the accompanying gifts of humility, righteousness, faith, and self-control."* — 1 Timothy 6:11–12 (ESV)
> Chosen because this leg is the discipline of wanting the right thing rather than the impressive thing: a Windows build that runs beautifully on a 7900 XTX and a 4500U iGPU is still the wrong artefact for a Steam Deck, and the honest move is to say so plainly rather than keep polishing a package the target hardware was never going to run. "Pursue righteousness and faithfulness and love" is the discipline of following the mission — Linux/Vulkan on the Deck — instead of the comfortable path.

## [2026-10-22d] — Correction: the "187 s startup" was a measurement error; the build lane now bounds its own smoke test

### Corrected
- **The "~187 s to start, fixed by shipping a PSO cache" claim was wrong, and it was mine.** Both the
  old and the new build load the same cooked global shader library (`Using IoDispatcher for shader
  code library Global. Total 8239 unique shaders`) and both miss exactly **16** PSOs at runtime.
  Measured like for like on the laptop's integrated AMD Radeon:
  - OLD build: launch → engine initialized **10.2 s**
  - NEW build: launch → engine initialized **9.7 s** · → FSR provider 10.3 s · → input audit complete 11.1 s
  - The 187 s was the **whole process lifetime**, dominated by ~3 minutes of **teardown** after
    `ExecCmds="quit"` fired during initialisation — and that quit also meant the input audit never
    printed, so the old run could not be compared on the same metric at all.
- **What the new config actually does:** `r.ShaderPipelineCache.Enabled=1` and
  `bShareMaterialShaderCode=True` make UE 5.8's existing shader-library behaviour **explicit and
  pinned** instead of dependent on an engine default, and `r.ShaderPipelineCache.ReportPSO=1` adds
  the PSO telemetry that made this correction measurable. It is **not** a 9x speedup and is not
  claimed as one.
- **FSR version is driver-dependent, not build-dependent:** the laptop reports provider **3.1.5**
  (older AMD driver), MAIN reports **4.1.2** (Adrenalin 26.10.1). The project supports FSR 3 and
  FSR 4; the number printed at runtime is the driver's, which is correct.

### Fixed
- **`Tools/ue/package_and_smoke_win64.bat` hung on its own smoke test.** The shipped `.exe` does not
  self-exit — the input audit is emitted once and the game keeps running — so the lane blocked
  forever on the process. The smoke step now starts the `.exe`, polls the log for
  `COMMANDER INPUT AUDIT END` (or `Fatal error`) with a **240 s bound**, then stops it. The verdict
  is still read from the log, never from the exit code.
- **The lane will never kill a game the Commander is playing.** If a `TheCommanderGame.exe` instance
  is already running, the smoke step prints `[SKIP]` and exits `RESULT: SKIPPED` without touching it.

### Verified
- MAIN, full lane, HEAD 57524ca: **build exit 0 · package exit 0 · `BUILD SUCCESSFUL` / `ExitCode=0`
  · boot verdict BOOTED · FSR provider ENGAGED · input audit OK · RESULT: PASS · LANE_EXIT=0**.
- Package carries the shader archives: `Save IoStoreShaderCodeArchive 'Global-PCD3D_SM6-PCD3D_SM6'`,
  `Save IoStoreShaderCodeArchive 'TheCommander-PCD3D_SM6-PCD3D_SM6'`, `63.07 MiB for 967 Global shaders`.
- Shipped `.exe` on MAIN: `Loaded Shared Shader Library Global — 8239 unique shaders`,
  `Loaded Shared Shader Library TheCommander — 2113 unique shaders`, `ShaderPipelineCache: Batching
  Resumed`, **no fatals**.
- Shipped `.exe` on the laptop: engine initialized, FSR live, input audit END, **no fatals**, ~10 s
  to playable.

### Verse
> *"The heart of the righteous studies to answer."* — Proverbs 24:23 (ESV)
> Chosen because this leg was exactly a wrong answer that had to be caught: a 187 s startup figure was
> published, then a 20 s figure was published as the fix, and only measuring both logs on the same
> metric showed that the first number measured teardown and the second measured nothing new.
> "Studies to answer" is the discipline of going back to the evidence and answering with what the
> evidence actually says — even when the honest answer retracts two of my own claims.

## [2026-10-22e] — Steam Deck: the game BOOTS under Proton; the blocker is a missing PSO cache, not the build

### The result
- **Correcting my own earlier claim: Proton IS installed on the Deck** — Experimental (11.0-100), 11.0,
  8.0, Hotfix, 7.0, plus **GE-Proton7-28** in `compatibilitytools.d`. My earlier probe looked in the
  wrong path and concluded "Proton not installed". The Deck also already holds the **fixed** build
  (`TheCommanderGame.exe` sha256 `ba51d650993ea82b`, byte-identical to the laptop's).
- **The `Proton 11.0-100` prefix failure is fixable.** `Error while copying to
  ".../drive_c/windows/system32/amdxcffx64.dll"` is a prefix-ordering bug — Proton copies that driver
  DLL before `drive_c/windows/system32` exists. **Pre-creating `pfx/drive_c/windows/system32` and
  `syswow64` before the first run makes the prefix build cleanly** (374 MB, no error).
- **GE-Proton7-28 takes the game to full gameplay state on the Deck:**
  - `RHI D3D12 with Feature Level SM6 is supported and will be used` (vkd3d-proton 2.6.0, build d00d035321c9f81)
  - `LogXeFGRHI: Display: Override swap chain: 0` → **the XeFG crash fix holds on the Deck too**
  - `LogFSR: Successfully initialized FSR Upscaling provider using version '3.1.5'`
  - `LogFFXFI: Successfully initialized FSR FrameInterpolation using version '3.1.6'`
  - `LogLoad: LoadMap: /Game/Maps/M_Blockout01` · `ACommanderGameMode::InitGame` ·
    `CommanderPlayerController ready: pawn=CommanderCharacter playerinput=EnhancedPlayerInput`
  - Full input audit: WASD **and** gamepad axis mappings, Fire / Jump / Dash action bindings,
    pawn at `V(Y=-1500.00, Z=90.15)`
  - DLSS correctly skipped (no NVIDIA); Streamline correctly unsupported for D3D12
- **Then it dies:** `Fatal error: [D3D12Util.cpp:1062] hr failed at D3D12CommandList.cpp:244 with
  error E_INVALIDARG`, ~0.5 s after `Encountered a new graphics PSO: 2110166719 (PSOPrecacheState: Missed)`.

### Root cause — single and precise
- **The package ships no PSO cache.** `Could not open FPipelineCacheFile:
  ../../../TheCommander/Content/PipelineCaches/Windows/TheCommander_PCD3D_SM6.stable.upipelinecache`
  on every target; **no `.upipelinecache` exists anywhere** on MAIN or the laptop.
- **14-15 PSOs are created at runtime on every target — the same set everywhere** (MAIN 15, Deck 13 of
  them before it died): 4026005998, 265281650, 1998208102, 2110166719, 1252366740, 45228890, 3228235678,
  3372292158, 1148996969, 1818476037, 4012981560, 1440837915, 544261722, 3809084492.
- Native D3D12 (MAIN, laptop) creates them fine → the game plays. **vkd3d-proton cannot create them →
  E_INVALIDARG → crash.** A vkd3d-proton capability gap, not a defect in our code.
- **Therefore "ship a PSO cache" was never a no-op.** My `[2026-10-22d]` correction was right about the
  **shader library** (8239 shaders, already cooked, already loaded — that part was genuinely a no-op)
  and wrong to generalise it to the **PSO cache**, which is a *different artifact* and **is** absent.
  On native D3D12 that absence costs 15 runtime compiles; on the Deck's vkd3d it is fatal.

### Proton version matrix (Deck, this build)
| Proton | Result |
|---|---|
| Experimental 11.0-100 | prefix created; D3D12 SM6 up; **Vulkan device lost (`VK_ERROR_DEVICE_LOST`)** ~49 s in |
| **GE-Proton7-28** | **map loaded, player spawned, input audit running → E_INVALIDARG on the first runtime PSO** |
| 11.0 / 8.0 / 7.0 / Hotfix | installed, not yet tried |

### Cleanup
- **The stale pre-fix build is removed from the Deck.** `/home/deck/AI/commander_build/` held the
  earlier `TheCommanderGame.exe` (sha256 `202919e8a4ce9b59…`, 344,876,032 B) — the binary that
  crashes in `FD3D12Viewport::Init` under the XeFG swapchain hijack. Keeping a second, older
  executable of the same game on a node is how a fixed build gets re-tested and re-failed. Deleted
  after the fixed binary (sha256 `ba51d650…`) was confirmed in place at
  `/home/deck/AI/TheCommander_Win64/`.

### Next leg — one cause, one fix
1. Make the game **exit gracefully** after the input audit so UE writes
   `Saved/PipelineCaches/Windows/TheCommander_PCD3D_SM6.stable.upipelinecache`. A forced kill writes
   nothing, which is why no cache has ever existed here. Small C++ change, rebuild on MAIN.
2. Ship that file in the package at `TheCommander/Content/PipelineCaches/Windows/`.
3. Re-run on the Deck — the 14 PSOs load from cache instead of being created at runtime, so vkd3d
   never has to create them.
4. Fallback if that is not enough: **native Linux/Vulkan build** (still needs the UE 5.8 Linux engine
   = Epic login, the one Commander action I cannot do).

### Verse
> *"Let all things be done decently and in order."* — 1 Corinthians 14:40 (ESV)
> Chosen because this leg was a chain of failures that had to be put in order before anything could be
> trusted: Proton "not installed" (wrong — it was installed, I probed the wrong path), a prefix bug (a
> directory that has to exist before Proton copies a DLL into it), a Vulkan device loss, and then the
> real cause sitting underneath all of it — 14 PSOs that must exist before the game can draw a frame
> on the Deck. Nothing here worked by brute force; it worked because the failures were separated,
> named, and put in order.

## [2026-10-22f] — Probe verdicts: the XeFG fix is confirmed in the shipped build, and `-nullrhi` is not a usable control for this project

### Probe A — packaged build, XeFG swapchain override
| Marker | Result |
|---|---|
| `LogXeFGRHI: Display: Override swap chain: 0` | **present** — the fix is baked into the package, not a command-line trick |
| `LogRHI: RHI D3D12 with Feature Level SM6 is supported and will be used` | ✅ |
| `Engine is initialized` | ✅ |
| `Custom swapchain provider: FXeFGDXGISwapChainProvider` | **absent** |
| `Failure creating: D3D12Viewport` | **absent** |
| `Fatal error` | **0** |
| `LogExit: Exiting.` → `Log file closed` | ✅ clean shutdown |

The `-XeFGOverrideSwapChainDisabled` switch on the command line was redundant — the
`r.XeFG.OverrideSwapChain=0` in `Config/DefaultEngine.ini` already carried it into the
package. **The shipped `.exe` is confirmed good on this path.**

### Probe B — `-nullrhi` control: a tool artifact, not a game defect
```
LogWindows: Error: Assertion failed: ViewportRHI
  ...Plugins\FSR\Source\FFXFrameInterpolation\Private\FFXFrameInterpolation.cpp:1304
  FFXFrameInterpolation::GetRHIViewport()            :1304
  FFXFrameInterpolation::GetRHIViewport()            :1339
  FFXFrameInterpolation::OnViewportCreatedHandler_SetCustomPresent() :265
  TMulticastDelegate<void>::Broadcast()
  UGameEngine::Init()
```
**`-nullrhi` gives the FSR frame-interpolation plugin no RHI viewport, and the plugin
hard-asserts on it.** Exit code 3. The assert fires inside `UGameEngine::Init()`, before
the engine reports "Engine is initialized" — it is the null RHI, not the game.

**This is not a defect in the shipped build, and the evidence is independent:** the same
plugin initialises cleanly on the real RHI on every target —
`Successfully initialized FSR FrameInterpolation using version '3.1.6'` on MAIN, on the
laptop, and on the Steam Deck under Proton.

**Lesson for anyone testing this project headlessly: `-nullrhi` is not a usable control.**
Either disable FSR frame interpolation first (and re-enable it for the visual pass), or
test the logic path with a real RHI. Do not read a `ViewportRHI` assertion as a game bug.

### Verse
> *"Let all things be done decently and in order."* — 1 Corinthians 14:40 (ESV)
> Chosen because a control that is itself broken produces a false accusation. Probe B
> failed loudly, and the failure looked like a defect in the game under test. It was
> instead a defect in the instrument. Telling the two apart — by checking whether the
> same code path succeeds on a real RHI elsewhere — is the whole discipline here, and
> it is the reason the conclusion is stated with evidence instead of with confidence.

---

## [2026-12-01a] — v3 enemy bestiary regenerated on HTPC + Ebert round-3 re-score

### Added
- **v3 enemy kit regenerated end-to-end on HTPC** (Blender 4.2.23 headless, deterministic generator `Tools/blender/bestiary_build.py`, Cycles 64-sample render pass): 5 enemies (Graytide, Ratline, Drifter, Bulwark, Harrower), 27 files, hash-verified laptop↔HTPC (`BESTIARY_Graytide.fbx` `fad9df71…` match). Stale 10-26 renders replaced; `out_bestiary/` + published gallery `CommandCenter/outputs/enemy_models/` now carry v3.
- **v3 deltas closed in source and render**: Graytide 22-deg forward hunch + enlarged clasped hands + alien almond eyes + no mouth (nasal slit/brow ridge/chin plate) + foot contact patches; Drifter rods+spheres **deleted** — single continuous manta planform, two rear filaments only; all five: alien almond eyes (socket/ball/iris, no chrome bezel), foot contact patches, metallic-ankle-ball artifact removed.
- **Ebert round-3 re-score** (`CommandCenter/outputs/ebert/EBERT_V3_ENEMY_VERDICT.md`): **4.85/7.0 ITERATE** — +1.525 over the 3.33 v1 baseline, gap 1.35 to the 6.2 bar, no categorical fail. Axis table: Visual Craft 5.0 / Truthfulness 4.5 / Clarity 5.0 / Technical 5.0 / Interaction 4.5 / Brand 5.5 / First-Impression 4.5. v1 delta reconciliation: silhouettes MOSTLY FIXED, renders FIXED, emissives FIXED, weapons PARTIAL (structure unresolved at hero resolution), detached parts **NOT FIXED** (Ratline head-neck seam), contact shadow PARTIAL.
- **13-criterion lighting rig re-measured on the v3 kit** (`Tools/blender/out_lighting_night/`): Graytide 9/13, Ratline 10/13, Bulwark 8/13, Harrower 7/13, Drifter 6/13 = **40/65** vs 42/65 on the v2-era live set (live gallery untouched — no regression shipped).

### Measured
- **Per-subject rig retune proved NEUTRAL**: Graytide rim 8000→7200 + under-aim 0.05→0.15 and Bulwark wash 0.9→0.7 + emissive 0.40→0.30 reproduced the identical 40/65 (same clips, same band). Per the publish rule, a tie is not an improvement — the retune was **not** shipped. The band criterion (`rim_band_mean ≥ 120`) fails on 4/5 enemies and is governed by the pool/under balance; the measured next lever is a pool/under **aim** sweep in the full rig, not per-subject energy knobs.
- **Ratline head-neck seam independently verified** (second vision pass, full-res turnaround): thin dark sliver of background through the head/neck junction in all three panels — head attached but not watertight. Confirmed as a v4 build task, not a critic artifact.

### v4 build targets (from the Ebert delta list)
1. Ratline: close the head-neck gap (watertight join, no background sliver in any turnaround panel).
2. Drifter: resolve the underside lobe breaking the body's bottom edge (reposition as in-plane front head pod or merge into the planform).
3. Set-wide: kill blown whites (Graytide shins, floor light pools) and make foot contact patches actually read in-frame on Ratline and Bulwark.

### Verse
> *"Test everything; hold fast what is good."* — 1 Thessalonians 5:21 (ESV)
> Chosen because this round's whole value was the testing: hash-verified kit transfer, a 13-criterion instrument that measured a tie and was refused promotion for it, and an independent second vision pass that confirmed the critic's lead finding before it was allowed to steer the next build.

---

## [2026-12-13a] — v4 bestiary state recovered from uncommitted tree; Ebert round-4 verdict committed; combat-loop build ordered

### Recovered
- **The 2026-12-03 v4 iteration was sitting uncommitted** (53 dirty files) when this session took the repo. It is now committed rather than lost: v4 FBX + renders in `Tools/blender/out_bestiary/` (generator canonical dir, `OUT` constant), v4 generator changes in `bestiary_build.py` header (Ratline neck buried into skull; Drifter head pod raised to in-plane front boss; render Standard → AgX + floor wash dimmed).
- **Ebert round-4 verdict committed** (`CommandCenter/outputs/ebert/EBERT_V4_ENEMY_VERDICT.md`): **5.25/7.0 ITERATE** (+0.40 over v3's 4.85; gap 0.95 to the 6.2 bar; no categorical fail). Of the three v3 named deltas: Ratline head-neck seam **CLOSED**, Drifter underside lobe **CLOSED**, blown whites **CLOSED**, contact patches **HALF** (Ratline/Bulwark still do not read in-frame; Harrower foot-1 patch lost per Ebert's own pixel probe — partial regression, 3 of 4 remain).

### Provenance gap (disclosed, not guessed)
- Ebert's round-4 pixel fingerprint for Graytide (**113 px ≥254 in one ~40×20 cluster at y 760–780, x 280–320**) matches **NEITHER** on-disk render dir — both `out_bestiary/` (12-03 18:27) and `out_bestiary_v4/` (12-03 21:10) measure **0 px ≥254** on `BESTIARY_Graytide.png`. The renders Ebert scored were most likely re-run after his review. The on-disk kits are identical in generation (same report text, same 7,308-tri Graytide, manifests differ only in trailing bytes) and are the **v5 scoring candidates**, not verified v4.
- `Tools/blender/out_bestiary_v4/` (27 files, 21:10) and `Tools/blender/out_lighting_v4/` (19 entries) are left **UNTRACKED** pending v5 disposition — the lighting dir is the parallel 13-criterion rig re-measure the verdict references. Neither blocks the combat loop.

### Ordered
- **Combat loop build STARTED** (Commander, 2026-12-13): the loop has never existed — `Source/` is 567 lines, `grep TakeDamage|Health|Damage` = 0 hits, no enemy AI, no spawning. Track 4 sat "READY TO BUILD" for a month on specs that were on disk all along (`Docs/generated/`: weapons_enemies_v1.json, weapon_stats_table.md, blueprint_build_spec.md, level1_bible.md — all verified present and valid). Next: v4 import → C++ loop (health/damage/AI/spawn/score/win-lose) → package → smoke → 10-min playtest on MAIN.

### Lane note
- Lanes 20261019_005823 / 20261021_055448 / 20261019_005400 verified dead in state.db (last activity 10-21/10-22); lane "reclaimed 12-01" last active 12-01/02. All marked SUPERSEDED; git ops reclaimed by the main session under direct Commander order.

### Verse
> *"Though the righteous fall seven times, they rise again."* — Proverbs 24:16 (ESV)
> Chosen because the v4 kit fell into an uncommitted tree and still rose: recovered, hashed, scored, and documented instead of lost — and because a fourth iteration round on the same five enemies is exactly the seven-times falling this verse is about.

---

## [2026-12-13b] — COMBAT LOOP v1 LIVE: packaged build plays (spawn → chase → attack → damage → death → lose-state, all log-proven)

### The milestone
- **The game has a combat loop for the first time.** Packaged Win64 build (`Tools\ue\package_and_smoke_win64.bat` → RESULT: PASS, BOOTED, FSR ENGAGED) ran a 75s unattended playtest whose log proves the full chain: Wave 1 spawns 3 enemies → they fall (vel Z=-490) → land → walk (mode 3→1) → chase (dist2d 1182→606→151) → stop in attack range (151uu < 160 threshold) → hit the player for 10 → player health 100→90→…→30→DIED → "PLAYER DOWN - run lost after 0 kills" → survivor sweep kills all 3 (99999 dmg, corpse path fires per enemy).
- **Not yet log-proven (playtest item):** player fire → enemy damage → kill counter → wave 2/3 → WIN state. The fire code compiles and the enemy-death path was exercised by the lose-state sweep; only the mouse-input hit registration needs a human hand.

### Root cause of the frozen enemies (4 diagnostic cycles, engine source confirmed)
- Symptom: enemies spawned but sat frozen — `mode=0` (MOVE_None), `vel=V(0)`, position static for 75s, while the PLAYER moved fine (input audit vel 531).
- **Engine gate** (`CharacterMovementComponent.cpp:1751`): `bShouldPerformControlledCharMove = IsLocallyControlled() || (!Controller && bRunPhysicsWithNoController) || (!Controller && IsPlayingRootMotion())`. Unpossessed enemies hit NONE of these → `ControlledCharacterMove` never runs → no gravity, no acceleration, forever. The flag exists precisely for AI characters.
- **Fix:** `bRunPhysicsWithNoController = true` in the enemy ctor; chase drives `MC->AddInputVector` directly (unambiguous for unpossessed pawns); BeginPlay force-Falling kept as a safety net.

### Fix chain that got there (each commit compiled clean on MAIN)
1. `8981383` — loop v1 code (health component, enemy class ×5 types, wave spawner 3/5/7, win/lose, hold-to-fire).
2. `6a9bd64` — UHT: `Instigator` param shadowing AActor → `DamageInstigator`.
3. C2039/C2440 round — `bRigidBodyPhysics` (not a member), `GetScale3D`→`GetRelativeScale3D`, `Cast<APlayerController>`.
4. `aaa9763` — **dead death delegates**: `AddDynamic` requires UFUNCTION; log proved "Unable to bind delegate to 'HandlePlayerDeath'". Fixed with UFUNCTION wrappers (`HandleDeathBound`/`HandlePlayerDeathBound`).
5. Packaging: `package_and_smoke_win64.bat` passed undeclared params to `smoke_win64.ps1` (smoke leg died at param binding before the game launched) — bat now passes only declared params.
6. `467ccf7` — **the root cause** above.

### Diagnostics kept
- Throttled (2s) enemy diag line (pos/dist2d/vel/mode) stays in the Tick — it is what proved the fix and will prove the playtest tuning. Remove or keep-permanent is a Commander call.

### Verse
> *"Blessed be the Lord, my rock, who trains my hands for war and my fingers for battle."* — Psalm 144:1 (ESV)
> Chosen because this is the loop's first blood: hands trained for war (enemies that chase, strike, and kill) and fingers trained for battle (the trigger that answers) — the first time this project's violence has a working pipeline from spawn to corpse.

## [2026-12-13c] Night-iteration lane + bot playtester: FIRE→KILL PROVEN in 3 rounds
- **Bot playtester** `-CommanderBotPlaytest[=seconds]`: autonomous aim (full 3D at
  nearest live enemy), fire (cooldown-gated), strafe, BOT SUMMARY line, graceful
  exit. Counters in Character; wave/kill state public in GameMode.
- **Night-shift lane**: `Tools/ue/bot_playtest.ps1` (round runner on MAIN) +
  `Tools/ue/nightshift_run.py` (zero-token driver: node-board guard, gaming
  guard, log retrieval, marker parse, round report, NOTES+LEDGER append) +
  `CommandCenter/outputs/nightshift/NOTES.md` (the lane's self-notes: fixed-order
  job board bugs→looks→content→fun→playthrough + harshest current review).
  Session lane registered in session_lanes.json before fleet roll-out.
- **Round 001** (evidence): param reached the process but `FParse::Param` does
  NOT match the `=value` form → arm via Param OR Value; early-complete on
  win/lose. Commit 187d84a.
- **Round 002** (evidence): 52 shots, 0 enemy hits, every trace hit a wall at
  constant Z=154.15 → (1) enemy capsule now explicitly blocks ECC_Visibility;
  (2) FireOnce traces the CAMERA forward, not the yaw-only actor forward -
  fixes human pitch-aim too; bot aims full 3D.
- **Round 003** (proof): 46 shots / 38 hits / 8 kills, wave 1 cleared, wave 2
  spawned, player death → lose-state → survivor sweep, graceful exit, 0 errors.
  The combat loop's last unproven link (fire→kill→wave progression) is now
  log-proven in the packaged build. WIN remains unexercised (bot dies standing).
- Verse: Proverbs 24:16 - "for the righteous falls seven times and rises
  again" - the lane fell twice (rounds 001/002) and the evidence made it rise.
