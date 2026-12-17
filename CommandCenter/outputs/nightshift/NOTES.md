# NIGHTSHIFT NOTES — The Commander Boomer Shooter

The self-notes file for the night-iteration lane. **Every round: READ THIS FIRST,
then the latest `round_NNN_report.md`.** These notes are the lane's own harshest
review — written by whoever last touched the game, for whoever touches it next.
(Code Bear pattern: each round starts by reading the notes file; the notes are
the harshest review the game will ever get.)

## Fixed-order job board — ONE job per round, in order
1. **BUGS** — anything the last report proved broken
2. **LOOKS** — visual/mesh/lighting fixes (Ebert gates anything visual, bar 6.2)
3. **CONTENT** — new content only after 1–2 are clean
4. **FUN** — pacing/feel tuning with report evidence
5. **PLAYTHROUGH** — full bot round + human spot check

Rules:
- One job per round. No cherry-picking shiny work while a proven bug sits.
- Every round appends its row to the Round Log below + a line to `../LEDGER.md`
  (the driver does this automatically).
- Visual changes go through Ebert's zero-trust rubric
  (`Agents/Ebert/designs/zero_trust_likert_rubric.md`, ≥6.2, no rounding).
- The driver (`Tools/ue/nightshift_run.py`) is deterministic and zero-token;
  it never edits game code. Fixes happen in a session that reads these notes.
- MAIN is the Commander's first: the driver skips rounds when a game launcher is
  running or the node board says MAIN is off. NEVER override that guard.

## Current harshest self-review (seeded 2026-12-13, combat loop v1)
- **FIRE→HIT→KILL is PROVEN (round 003, 2026-12-13).** 46 shots / 38 hits /
  8 kills, wave 1 cleared, wave 2 spawned, lose-state + survivor sweep fired.
  Two bugs fixed to get here: (1) enemy capsule did not block ECC_Visibility -
  traces passed through; (2) FireOnce traced the ACTOR forward (yaw-only,
  bUseControllerRotationPitch=false) instead of the CAMERA forward - the
  crosshair lied. Bot aims full 3D now; human pitch-aim fixed as a side effect.
- **WIN state is still NEVER exercised.** The bot dies standing still (9
  attacks / 15.2s) before clearing wave 3. Either the bot kites (back off while
  firing) or wave 1 gets a difficulty pass - that is the FUN job, not a bug.
- **No HUD.** Health/wave are engine on-screen debug messages only. A real player
  cannot see state without them.
- **No hit feedback.** No sound, no VFX, no hit flash — hits are log lines.
- **Pacing measured, not guessed.** Round 003: standing bot dies in 15.2s to
  9 attacks (~90 dmg) while clearing waves 1-2. Kiting is mandatory to win.
  Enemy speed 300 vs player MaxWalkSpeed 600 - the gap exists; use it.
- **Bestiary never seen in-game.** Meshes imported 5/5 but zero in-engine
  screenshots exist. Visual parity unproven.
- **Contact patches HALF-CLOSED.** Ratline/Bulwark grounding still fails to read.
- **Ebert last score: 5.25/7.0** (bar 6.2) — visuals carry a 0.95 gap.
- **Corpses persist as actors** (collision dropped, IsDead true). Bot skips them;
  corpse cleanup is still TODO (they accumulate over waves).
- **Wave 2/3 + WIN state never exercised** (bot died in wave 1 in the first
  evidence run). Win path is code-reviewed only.

## ROUND 006 FINDINGS — THE BESTIARY WAS INVISIBLE (2026-12-14, LOOKS job)

The screenshot-capture tooling fired 4 HighResShots and pulled them back — first
time the game was ever SEEN from inside. The Ebert zero-trust passes on
`round_006_shots/shot_01/02/04.png`:

- **Enemies do not render.** At 138uu (shot_04) and 390uu (shot_02) there is no
  Graytide silhouette, no glowing eyes, no creature — only graybox geometry and
  floating orange pickup spheres. Visual Craft 1-2/10, First-Impression 1-2/10.
- **Root cause proven, not guessed:** the BESTIARY_*.uasset files EXIST in
  MAIN's Content (imported 12/13 05:44, 5/5 OK, tris 7308/5764/2184/5216/6252)
  but `Saved/Cooked` contains ZERO BESTIARY assets and the package log never
  mentions them. The cooker only follows references from cooked maps; enemies
  are runtime-spawned from C++, never placed → dropped from the pak → every
  FObjectFinder returns null → invisible enemies with live capsules.
- **Fix:** `+DirectoriesToAlwaysCook=(Path="/Game/Enemies")` +
  `(/Game/Weapons)` in DefaultGame.ini — commit `8f95a6c`, the same medicine
  this file's BasicShapes note already proved for the identical failure class.
- **Fresh Ebert read of the Blender render** (out_bestiary/BESTIARY_Graytide.png):
  3.85/7 FAIL — blown-out lower legs, muddy weapon/hand cluster, primitive
  segmentation, noise head texture, flat shadow decal. The meshes need a
  materials/lighting pass BEFORE in-engine visibility means much. That is the
  next LOOKS job after round 007 proves the meshes render at all.
- **Also proven absent in-engine:** HUD/crosshair (none), skybox (black void),
  hit feedback (none). All still on the board.
- **Housekeeping flag:** stale XCOM_* uassets (28 files) sit in
  Content/Enemies/BESTIARY next to the BESTIARY_* set — IP-name trace, now
  cooked into the pak by the directory rule. Delete after round 007 verifies.

## ROUNDS 008-009 — LOOKS PASS LANDED (2026-12-14)

- **Round 008** (87/69/15 kills, wave 3, 27.5s — best run yet): log-proven sky dome +
  real-time skylight + height fog (16 level fixes, was 12). Canvas HUD live in-engine:
  crosshair, health bar, WAVE/KILLS text. Ebert: VC 4/10, **FI 2 -> 5**. Creature reads
  as a shadow-silhouette on the lit wall — atmospheric but placeholder-grade.
- **Round 009** (56/44/8, wave 1, 17.8s): exposure tune verified — key light logged at
  **10.00 -> 7.00**, skylight 0.55, fog 0.15. Walls/floor no longer clipped; tonal range
  restored. Residual blow: foreground white geometry only. VC 4/10 FI 5/10 held.
- **Ceiling analysis:** what caps the score now is ART DIRECTION, not lighting — greybox
  walls, placeholder props, low-detail creature read at distance.
- **Next vector:** the meshes in UE are the **Oct-21 generation** (out_bestiary_new), but
  the **Dec-3 v4 generation** (out_bestiary_v4, built by the current bestiary_build.py:
  asymmetric shoulders, unequal deltoids, panel seams, AgX-era specs) was never imported.
  Re-import v4 via BESTIARY_FBX_DIR override (designed path, no file edits), repackage,
  round 010 re-score. Render-level art pass (chitin darkening, shin clip) queued after.
- **Compile-drift lesson:** the editor target can pass while the GAME target fails —
  ADirectionalLight::GetComponent() is WITH_EDITOR-only. Gate now builds the GAME target.

## COMMANDER DIRECTIVE — 2026-12-14 NIGHT (OVERRIDES PRIOR LOOKS PLAN)

Commander viewed rounds 007-010 shots. Verdict: "bushleague at best... an embarassment
realistically." New standing direction:

1. **NO MORE GREYBOX.** "Everything is simple blocks... looks straight out of 1992 with
   some AA strapped on." Realistic PBR textures EVERYWHERE — UE5 free textures, use them.
   "I wanted realistic mostly."
2. **QUALITY BAR:** Turbo Overkill graphics+gameplay x H1Z1 open structure, our own ideas.
   NOT waves-of-enemies arena defense. "Built on top of a realistic map of Plymouth - not
   'an arena'."
3. **FREE ASSETS FOR ENVIRONMENT:** "Don't make stuff you don't need. Grab free assets.
   Textures, trees, roads, buildings - I don't care." Research + plan acquisition THIS RUN;
   downloads into working folders NOW (Tools/assets/staging/, gitignored).
4. **CHARACTER MODELS GET OUR EFFORT:** reference = Commander's Cyberpunk_Armored_Operative_
   Showcase.png (modular layered armor, segmented helmet + red HUD visor, trench coat w/ red
   stripe, rusted pauldron, yellow backpack module, canisters/antenna, wet reflective ground,
   neon rim light, PBR edge wear/chipping/grime, 7.5-8 head proportions). Master prompt:
   WRAITH-07 // ARC-XCOM (attachment truncated at Phase 2 — phases 1-2 as written; standard
   AAA continuation after: blockout -> sculpt/detail -> hard-surface -> PBR -> bake -> rig).
5. **COMPUTE:** HTPC Blender 4.2.23 LTS (12c, RAM tight ~1.5GB free — light headless jobs,
   Cycles CPU modest samples) + Deck available. Main = Commander's (gaming + session
   inference) — NO heavy Main compute while he games (board rule).
6. **AUTONOMY:** "set yourself in motion to work on the game all night... Don't stop."
   Continuous execution authorized; hand off via NOTES when context ends.

Job board: A) WRAITH-07 program (Blender/HTPC) B) asset acquisition (Poly Haven CC0 API
no-key + ambientCG CC0 + Fab anonymous free downloads; Quixel/Megascans needs Commander
Epic account — browser channel when needed) C) texture pass plan D) Plymouth map design doc
E) gameplay direction doc.

## HANDOFF — STATE AT SESSION END (2026-12-14, lane b16104)

**Verified live (packaged build, pkg14 PASS, round 010, 0 errors):**
- Combat loop: spawn -> chase -> attack -> damage -> death -> lose-state, log-proven every round.
- Bestiary visible in-engine (cook fix 8f95a6c: DirectoriesToAlwaysCook /Game/Enemies+/Game/Weapons).
- Canvas HUD live: crosshair, health bar, WAVE/KILLS, win/lose banner (278d45a).
- Sky dome + real-time skylight + height fog + exposure tune (key light 10->7 LOGGED, skylight 0.55, fog 0.15).
- Ebert trajectory: FI 2 -> 5, VC 3 -> 4. Residual ceiling = ART DIRECTION, not lighting.
- v4 bestiary uassets COMMITTED (ef82cfa from MAIN; they were NEVER in git before — working-tree-only).

**Next jobs, fixed order:**
1. LOOKS: creature material pass. In-engine the FBX-authored materials are FLAT (procedural
   Blender nodes do not convert). Lever: darken Graytide chitin spec in bestiary_build.py
   (0.34,0.36,0.40) -> ~(0.24,0.26,0.30), rebuild FBX on MAIN Blender (F:\blender-4.2.23-windows-x64),
   re-import (BESTIARY_FBX_DIR env override + reimport_v4.bat pattern), repackage, re-score.
   Also: UE-side M_BESTIARY_Chitin normal/roughness detail if flat still reads placeholder.
2. LOOKS: arena art direction — greybox walls/floor are the biggest VC drag (round-009 read).
3. BUGS/content: WIN state never exercised — bot dies wave 1-2 every round. Options: bot
   accuracy/health tuning for a win run, or a -CommanderWinTest instrumentation flag.
4. CLEANUP: 40 XCOM_* legacy uassets (IP trace) still tracked — VERIFY no map reference before
   deleting (map is frozen; deletion of a referenced mesh breaks it).
5. LOW: PSO cache — -logpso records nothing, merge skips; game boots fine without it.

**Process lessons baked this session:**
- Compile gate must build the GAME target, not the editor: ADirectionalLight::GetComponent()
  is WITH_EDITOR-only — editor passed, game failed. gate_package.bat now builds TheCommanderGame.
- UWorld is a REFERENCE in ApplyFixesToWorld — TActorIterator needs &World.
- HasTag/SetTag are not AActor members — dim marker is the _CmdrDimmed name suffix via Rename.
- Blender out_* dirs are gitignored — v4 FBX had to be scp'd to MAIN before re-import.
- UE import report fbx_dir field proves WHICH generation imported — always read it, not the env var.
- .bat = CRLF written via Python; no inline chained cmd over ssh (write bat, scp, run, redirect).

**Ops state:** crons 315d7b9039fc + 45b270041289 PAUSED (manual-fire only, Commander order).
Model policy: Main/HTPC local only — no OpenRouter free. MAIN is Commander's gaming box —
night lane self-skips when he games. Laptop = control plane, no batch.

## Session status 2026-12-16 — ALL-NIGHT FLEET LANE (Commander asleep, working tomorrow)
**Directive:** "fleet and all nodes yours... make up plan for next 3 steps [with 2 crew].
Then do it up. execute sequentially, then repeat." HTPC usable (slow); Main switched in;
entire fleet granted. Main is FREE tonight (gaming done) = UE build window.

**WRAITH-07 character lane** (scripts: Tools/blender/wraith07_{blockout,detail,weather}.py;
artifacts HTPC ~/wraith07/ + CommandCenter/outputs/wraith07{,_detail,_weather}/):
- Blockout v1 4/5 → v2 7/6 → **v3 PRODUCTION-VIABLE (pass / side 8/10, 99 parts)**.
  V3 fix: weapon barrel matrix-aligned to receiver frame (the "floating cylinder" was
  radians(66)+WROT[0] instead of WROT[0]+90deg) + muzzle brake, waist taper, deltoids,
  helmet collar, pauldron overlap, ankles, narrower backpack.
- Detail pass: 18 boolean panel grooves + 12 corner bolts. First Cycles beauty 6/10.
- Weathering pass: pointiness edge-wear + grime + rust streaks + coat bump + 12 greebles
  (vents, chest box/knob, 2 cable runs, shoulder piston, shin tendons). Beauty **7/10**.
- **Ebert standing verdict: "still reads as a toy/LEGO figure" — the ceiling is now
  GEOMETRY (primitives), not texture. Path past it: real hard-surface density or sculpt.**

**Plymouth real-map lane** (Docs/plymouth_map_design.md):
- OSM extraction LIVE (Tools/assets/fetch_osm_plymouth.py; Overpass relation 135061
  verified; UA header required; kumi mirror fallback): **183 roads / 29.2km, 1410
  buildings, 5 water, 14 parks** -> Tools/assets/staging/osm_plymouth/plymouth_district.json.
- Massing built (Tools/blender/plymouth_layout.py; fixes: sun rotation on OBJECT not
  datablock; camera clip_end must be km-scale or render = world background).
- Textured Cycles pass (Tools/blender/plymouth_layout_textured.py; Poly Haven box-
  projected PBR + roof-tile tops + urban_street_02 HDRI world). Street view **4/10**:
  brick pattern visible, but junction noise band, sterile asphalt, no veg/props.
- **Verdict: massing = layout tool; real-town conversion happens IN UE with real assets.**

**Asset lane:** Poly Haven 268MB / 15 slugs staged (gitignored, MANIFEST.json md5s).
ambientCG v3 API probed (/api/v3/assets + /categories live; `search` param does NOT
filter as expected; download flow deferred). Fab/Quixel Megascans = needs Commander's
Epic account (browser channel) — **PENDING COMMANDER ACTION**, logged not blocking.

**UE lane (IN FLIGHT):** FBX staged on Main C:\Users\steph\ue_stage\ (plymouth_layout.fbx
3.5MB, WRAITH07_blockout.fbx 491KB). probe_ue.py (UE 5.8 Python import-API probe,
-nullrhi headless) running via UnrealEditor-Cmd on TheCommander.uproject; results ->
C:\Users\steph\ue_stage\probe_result.txt + probe_run.log. STRATA stays up (serves this
lane; -nullrhi probe needs no GPU). nvidia-smi NOT on Main PATH (NVSMI dir absent too) —
VRAM headroom unmeasured; CPU-only UE work is safe regardless.

**UE lane — ASSETS IN ENGINE (2026-12-16 ~10:15):**
- FBX relay HTPC->laptop->Main; textures (7 slugs, 19 files) on Main ue_stage.
- import_fleet_assets.py run 4: **imported=2/2** — Plymouth_Massing (41,700 tris,
  box-UV'd) + WRAITH07_Mesh (13,756 tris) at /Game/Plymouth + /Game/Characters/WRAITH07.
  ALL materials connected: 7/7 Plymouth PBR (Poly Haven diff+rough; normals skipped —
  5.8 Python has NO MaterialExpressionNormalMap class), 10/10 WRAITH identity
  (visor red + cyan LED emissive OK).
- **5.8 material API ground truth** (probe_matapi): connect_material_property takes a
  MaterialProperty ENUM (MP_BASE_COLOR...); connect_material_expressions is expr->expr
  ONLY; get_material_expression_output_names gives real pin names; recompile_material
  exists. imported_object_paths can return OBJECT refs (Texture2D nativize-fails
  LoadAsset) — use deterministic expected paths.
- spawn_showcase_actors.py: WRAITH07 @ PlayerStart+(250,0,0), Plymouth @ (0,150000,0)
  in M_Blockout01; spawn_actor_from_class+set_static_mesh (spawn_actor_from_object =
  NULL trap); idempotent label cleanup; Vector unpack fix.
- verify_spawn_mesh.py: **status OK — both meshes persisted** (read via
  get_editor_property('static_mesh'); the spawn readback's <none> was a reader bug).
- pkg15 IN FLIGHT: gate_package.bat (build+cook+package+smoke) -> bot round 90s ->
  retrieve_shots. First in-engine screenshots of textured Plymouth + WRAITH07.

**Crew sync:** EBERT (sa-0-7460a33f) + THEO (sa-1-3a5c75ad) dispatched with evidence —
next-3-steps plans pending. Execute their plan sequentially, then repeat (Commander order).
**UPDATE:** both children finished (delegate list count=0) but results NEVER delivered —
presumed lost. Crew sync RETRY planned after the material cycle lands, with fresh evidence.
Zero-trust rule applied: unverified child output = no plan.
**RETRY FAILED IDENTICALLY (deleg_191a1532, Ebert sa-0-f7dcb271 + Theo sa-1-a961e09f):**
both finished, count=0, results never delivered — second occurrence. DECISION: no third
dispatch (token burn for silence violates EFFICIENCY). Lane proceeds SOLO with an
evidence-based merged plan; if crew results ever land, merge them.

**SOLO NEXT-3-STEPS PLAN (Commander order: plan with 2 crew → execute sequentially → repeat):**
1. [IN FLIGHT] Colored in-engine WRAITH07 + textured Plymouth: micfix run-4
   (set_material PRIMARY — struct-array iface/writeback proven no-op; forced save for
   dirty-mark) → BP6 VERIFIED slots = MIC_W07_* → pkg19 → bot19 → shots. Acceptance:
   colored figure (rust pauldron / yellow backpack / red visor) + city textures packaged.
2. WRAITH-07 rigging (master-prompt phase 5): script Armature (hips/spine/chest/neck/head/
   arms/legs/weapon), per-part RIGID bone binding (correct for hard-surface, not
   auto-weights), skeletal import, idle pose. Acceptance: SkeletalMesh in UE + posed render.
3. Plymouth playable conversion phase 1: massing collision (complex-as-simple), PlayerStart
   into a city street, bot mobility round. Acceptance: packaged bot navigates city, no
   fall-through, skyline framing shots.

**MATERIAL WHITE-OUT DIAGNOSIS (rounds 011-013, 2026-12-16):**
- Round 011/012 packaged shots: NO colored WRAITH07, NO city. "Tall white blocky robot
  holding a blocky weapon" = WRAITH07 silhouette rendering WHITE.
- pkg16 cook log root cause: `Failed to compile Material for platform PCD3D_SM5/SM6,
  Default Material will be used in game` — ALL Python-built M_MAT_* graphs fail cook
  shader compile. Compiler healthy (21 workers, autogen OK, bestiary mats render).
- probe_matfix: proven XCOM bestiary materials are **MICs** with full params
  (DiffuseColorMap/DiffuseColor/EmissiveColor/tiling) — MIC route: proven parent +
  Poly Haven diffs into DiffuseColorMap + identity tints. fix_materials_mic.py:
  10 WRAITH MICs (visor/LED on ACCENT_EMISSIVE parent) + 8 Plymouth MICs.
- **micfix run-1 bug**: slot lookup keyed on FBX names (MAT_x), slots carried ASSIGNED
  names (M_MAT_x) -> all unmatched, MICs never assigned; weak gate masked it.
  bounds_probe3: slots still M_MAT_*. Round-013: figure STILL white — consistent.
- **run-2 fix (e33cfe3)**: normalized name matching + strict matched=N>0 gate.
  Chain in flight: micfix2 -> spawn ridge (Plymouth 150m N, +40m harbor ridge — 6.4m
  low-rise at 250m sat 1.5 deg above horizon, wall-occluded) -> pkg18 -> bot18 -> shots.
- LESSON: UE 5.8 Python create_material_expression graphs DON'T survive cook shader
  compile reliably — build MICs on proven parents. Verify assignment with a FRESH-LOAD
  probe; gate on matched counts, never on "operation returned ok".

**Commits this session:** bc8c2c4 (blockout V3 + OSM fix), 8e1d2c7 (massing + detail +
beauty 6/10), 3f5dd16 (textured pass + street 4/10). All pushed.

**MATERIAL PIPELINE — FULLY VERIFIED (2026-12-16 ~14:00, micfix run-6):**
- Bug lineage (4 stacked silent failures, each found by fresh-load probes):
  (1) Python graph materials fail cook shader compile -> DefaultMaterial white;
  (2) micfix run-1 slot-name mismatch (M_MAT_ vs MAT_ keys) -> matched=0 masked
  by weak gate; (3) iface+writeback on struct-array COPIES is a no-op — only
  mesh.set_material() persists; (4) save_asset() silently skips NON-DIRTY
  packages — struct mutation never dirties -> forced save only_if_is_dirty=False;
  (5) deleting+recreating MIC assets invalidates slot refs -> name readback
  fails -> INDEX-ORDER assignment (proven FBX slot order) is the robust path.
- Final state: 10 WRAITH MICs + 8 Plymouth MICs on FBXLegacyPhongSurfaceMaterial
  parents (probe_parent ground truth), explicit set_material_instance_parent,
  tints + Poly Haven textures + emissives ALL read back exact, BP7 fresh-load
  slots = MIC_W07_*/MIC_PLY_*, pkg21 cooking clean (zero compile failures).
- RIG COMPLETE: WRAITH07_skeletal.fbx — 20-bone armature, rigid per-part vertex
  groups (weight 1.0, hard-surface correct), 2804 verts joined, proof turntable
  clean (no bind distortion). CommandCenter/outputs/wraith07_rig/.
- City skyline CONFIRMED rendering in-engine (round-015/016: distinct dark mass
  on horizon, 8/10 skyline read) — ridge placement (150m N, +40m) works.
- Remaining ambiguity: bot first-person frames haven't caught a COLORED figure
  yet (spawn+2.5m instance reads 'pale' at distance; center instance missed the
  combat frames). pkg21/bot21/round-017 shots = next verification.
- **ROUND-018 RING VERDICT (decisive)**: 6-instance ring around spawn → TWO
  figures in frame, mesh renders in-game ✓, city skyline ✓ — but BOTH WHITE.
  Tints read back EXACT on the MICs (rb_diffuse per spec), so the vector-tint
  override is set yet visually dead. probe_func: Base Color ←
  MF_PhongToMetalRoughness(Ambient/Diffuse/Specular/Shininess).
- **v7 HYPOTHESIS (in flight)**: specular washout — bright sun + white
  SpecularColor + high Shininess blows dark tints to white. micfix v7:
  SpecularColor=black + Shininess=0.05 every MIC + 10 solid-color BMPs into
  DiffuseColorMap weight 1.0 (second lever). Chain: micfix7 → pkg23 → bot23.
- **v8 AMBIENT-KILL VERDICT (round-020): STILL WHITE.** Tint + solid-BMP +
  spec-kill + ambient-kill ALL dead except the yellow backpack slot. The
  MF_PhongToMetalRoughness parameter path is un-cooperative headless; every
  readback verifies EXACT yet renders white. STOP parameter debugging.
- **DECISION: raw proven-material fallback (assign_raw_fallback.py, bbcf58e).**
  Direct slot assignment of the XCOM bestiary materials that render in-game
  TODAY (chitin dark/mid brown, armor plate gray, accent, chryssalid emissive):
  undersuit/armor_dark/coat -> XCOM_Chitin_Dark; hose -> Chitin_Mid; metal ->
  Armor_Plate; armor_rust/stripe_red -> Armor_Accent; visor_red/cyan_led ->
  ACCENT_EMISSIVE; backpack KEEPS its working yellow MIC. Identity compromise
  accepted for tonight — identity-accurate materials need editor-GUI authoring
  (Commander session or later headless breakthrough). Chain: rawfb -> pkg25 ->
  bot25 -> round-021 shots.
- **ROUND-021/022 VERDICT — THE WHITE FIGURES ARE NOT OURS (or not only).**
  rawfb v1: pink/salmon accents + yellow backpack rendered (assignment WORKS)
  but body white — legacy XCOM_Chitin_Dark asset is broken/unused. probe_
  creature_mats: rendering creatures carry per-creature BESTIARY_<name>_* MICs.
  rawfb v2 (Bulwark set, proven renderers, 9 slots save=OK, pkg26 PASS):
  figures STILL white + yellow backpack. ROUND-022 shot 00003 shows a tall
  white mech HOLDING A RIFLE on a rounded base — NOT the WRAITH07 blockout
  (no rifle, no base) = an EXISTING arena entity. White mannequin figures
  appear since round 008 — BEFORE WRAITH07 existed. The ring figures may be
  the 'small beige figure near the pillar' sightings. MATERIAL PIPELINE IS
  FINE (pink/yellow/oxblood assignments all rendered); the SCORING TARGET has
  been ambiguous — existing white mechs dominate the frames.
- NEXT (morning): (1) identify/label existing entities — destroy-or-label pass
  so WRAITH07 frames are unambiguous; (2) re-shoot with ring figures isolated;
  (3) city collision/playability pass; (4) Ebert formal score on clean frames.
- Crew delivery failure x2 logged: children finish, results never surface.
  Solo plan adopted; no third dispatch (EFFICIENCY).

## CREW SYNC RESULTS (delivered async — children had finished hours before; delivery lag was the "failure")

### EBERT (zero-trust visual critic) — weighted 1-7 Likert, bar 6.2:
- **WRAITH-07 character: 3.9/7 — ITERATE.** Per-axis: Visual Craft 3.0 (all cubes/prisms, no bevels/panel lines, flat slab chest, T-pose), Truthfulness 4.0 (spec parts exist in code but DON'T READ — coat invisible as fabric, backpack merges into torso), Clarity 5.0, Technical 4.0 (weathering pass NOT visible on screen — claims unevidenced), Interaction 3.5, Brand 4.5, First-Impression 3.0 (toy/LEGO CONFIRMED). **The 7/10 self-score was inflated ~3 points.**
- **Plymouth environment: 3.6/7 — ITERATE.** Street: repetitive instanced brick, white decal windows, flat asphalt, NO cast shadows + no corner AO (lighting/setup failure — "buildings appear pasted"). Aerial: bare massing, parks not rendered (14 extracted), no roof articulation. "Grey-box massing with textures applied, not a city." 4/10 self-score roughly honest.
- **His 3 steps**: (1) HTPC character rebuild — bevel/chamfer every edge, panel lines, layered chest plates, coat as solidified draped panels, baked 2K texture sets (not procedural), asymmetric silhouette; acceptance = stranger calls it a worn operative, Commander >=6.2 VC. (2) HTPC hero-street block — LIGHTING FIX FIRST (shadows/AO), recessed window geometry, 3-4 material variants, street props, tiling jitter; acceptance = lived-in coastal town, >=5.5. (3) Main in-engine evidence — rubric requires GAME screenshots; Blender renders INADMISSIBLE for the 6.2 gate.

### THEO (strategist) — honest read:
- **One night will NOT produce Turbo Overkill quality.** Realistic best case: textured lit in-engine Plymouth corridor + WRAITH07 (~5/10 in-engine), character stays at geometry ceiling ("toy/LEGO persists — scripted detail hit its limit; real hard-surface/sculpt is a MULTI-NIGHT artisanal job"). Rigging/animation DEFERRED until geometry clears the ceiling (rigging now bakes in the ceiling).
- **His 3 steps**: (1) Main UE contact + asset landing (registry-dump verified); (2) Main in-engine textured Plymouth level (M_Plymouth.umap, instanced, HDRI+sun, prop pass, harbor corridor density over extent); (3) WRAITH07 in Plymouth + beauty set + honest packet. Rationale: Commander judges by in-engine screenshots; only lever that answers the "embarrassment" rejection.
- Verse: Colossians 3:23 — "work at it with all your heart, as working for the Lord."

### RECONCILIATION — crew plans vs what solo execution already landed tonight:
| Crew step | Status tonight |
|---|---|
| THEO-1 UE contact + asset landing | ✅ DONE (imports + registry-verified reports + BP7) |
| THEO-2 in-engine textured Plymouth | ✅ PARTIAL (massing + MIC textures + skyline confirmed; no prop pass/satellite ground/HDRI level) |
| THEO-3 WRAITH07 in scene + honest packet | ✅ PARTIAL (ring placed, shots captured, NOTES/LEDGER honest) |
| EBERT-3 in-engine evidence | ✅ DONE (rounds 015-022, in-game shots, honest scores logged) |
| EBERT-1 character geometry rebuild | ❌ NOT DONE — the big gap (3.9/7). HTPC multi-night artisanal. |
| EBERT-2 hero-street block + lighting fix | ❌ NOT DONE. HTPC. |
- **Morning priority per BOTH crew members: WRAITH-07 geometry rebuild (bevels/panel lines/baked textures/asymmetric silhouette) on HTPC — widest gap, Commander's effort concentration. Then hero-street lighting fix. In-engine re-shoot after each.**
- Note: tonight's ring/figure confusion (existing white mechs) means the NEXT in-engine capture must isolate WRAITH07 frames first.

## CREW BATCH 2 (deleg_191a1532, delivered post-wrap — sharper in-engine verdicts)

### EBERT batch 2 — IN-ENGINE scoring (the admissible surface):
- **Character 2.4/7 FAIL** — in-engine axis 2/7: "spawn shot reads as white
  featureless mannequin; MIC identity NOT verified visible; combat shot dark/
  unlit." Categorical-risk: in-engine axis near 1.0. Blender beauty 3/7 (weathering
  "dirt on a toy", off-vibe wood-grain shoulder). Geometry 2/7 = hard ceiling.
- **Environment 2.5/7 FAIL** — in-engine 2/7: ridge placement WORKS but skyline
  is "faint low-contrast smudge, not a legible city"; arena greybox w/ low-res
  line 'brick'; no PBR/atmosphere. Blender street 3/7. Massing structurally
  correct, visually placeholder.
- Verdict: "Commander's 'embarrassment' call is CORROBORATED. Do not present
  until character in-engine >=5 and skyline legible."
- His 3 steps: (1) HTPC detail+battle-damage pass (heavy rust/scuff/greebles,
  fix wood-grain shoulder); (2) Main MIC identity verification + lighting fix;
  (3) Main skyline legibility (contrast, fog cut, emissive windows, PBR facades).

### THEO batch 2 — strategic plan + NEW FINDING:
- **THE HUD READS "WAVE 1 / 3" IN EVERY PACKAGED SHOT** — a visible violation
  of the H1Z1 no-waves directive feeding the embarrassment read. NOT yet fixed.
  Fix = wave spawner -> encounter spawner reskin (gameplay_direction.md §3),
  objective ticker HUD. Defer-or-fix decision for Commander.
- His 3 steps: (1) Main Plymouth PLAYABLE conversion (harbor-district slice at
  true scale around PlayerStart: collision, Poly Haven via MIC-parent route,
  HDRI+SkyAtmosphere+height fog, street clutter; gated 15-min cycles; cap 1-2
  blocks); (2) HTPC scoped hard-surface density pass (helmet/chest/pauldrons/
  weapon only, <30k tris, partial pass acceptable — NOT full sculpt);
  (3) de-wave encounter lattice (laptop authoring -> Main test in gaps).
- Verdict: "One night is enough to flip the presentation verdict, not enough
  to ship the vision. Best case: lit textured Plymouth slice + colored denser
  WRAITH-07 + open-encounter combat log = 'no longer an embarrassment'."
- ESV: Proverbs 16:3 — "Commit to the LORD whatever you do, and your plans
  will succeed."

### THIS LANE'S RESPONSE (post-batch-2):
- THEO-1 acceptance REQUIRES a colored-character verification first — and the
  white-figure identity was still unresolved (existing entity vs our materials).
  Spawn v4 (4bd9207): diagnostic MEGA instance — 3x scale (~6m), 10m out,
  unmissable in spawn frame. Colored mega = materials render, white figures are
  existing entities; white mega = material problem real -> diagnose cook.
  Chain: spawn9 -> pkg27 -> bot27 -> round-023 shots. Mesh carries rawfb v2
  Bulwark proven materials + yellow backpack MIC.
- De-wave (THEO-3): gameplay-code refactor unattended = build-loop risk;
  RECOMMENDATION for Commander, not auto-executed.

### ROUND-023 + BP8 (post-batch-2 diagnostics):
- **BP8 GROUND TRUTH: mesh slots on disk = rawfb v2 EXACTLY** (slot0/1 Bulwark
  CHITIN, slot2 PLATE_DARK, slot3/5 ACCENT_EMISSIVE, slot4 PLATE, slot6 yellow
  backpack MIC, slot7/9 PLATE_OXBLOOD, slot8 PLATE_DARK). Assignments PERSIST.
- Round-023 (single 3x mega at angle 0): reviewer saw TWO distant white mechs
  on left/right platforms + a SMALL figure center — framing failed (mega likely
  behind camera) OR the white mechs are existing entities again. Inconclusive.
- **SPAWN v5 (8440ac5): ring of SIX 3x (~6m) megas at 10m radius** — unmissable
  in spawn frame regardless of facing. Chain: spawn10 -> pkg28 -> bot28.
  Verdict logic: colored megas = materials render, earlier white figures were
  EXISTING arena entities; white megas = material problem REAL -> next cycle =
  cook/DDC diagnosis (flush DDC for the mesh+materials, inspect cook log).
- THEO-3 de-wave (WAVE 1/3 HUD): gameplay refactor unattended = build-loop
  risk — RECOMMENDATION for Commander, NOT auto-executed. Confirmed still in
  round-023 HUD.

## Round Log (appended by nightshift_run.py)
| Round | When | Evidence | Verdict |
|---|---|---|---|
| 001 | 2026-12-13 18:33 | shots=? hits=? kills=? wave=? | BOT NEVER FIRED - no live target or aim code broken; TOP BUG |
| 002 | 2026-12-13 18:40 | shots=52 hits=0 kills=3 wave=0 | FIRE-HIT LINK BROKEN - shots land nowhere; trace channel/aim; TOP BUG |
| 003 | 2026-12-13 18:49 | shots=46 hits=38 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 15.2s survived |
| 004 | 2026-12-13 18:54 | shots=46 hits=37 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 15.2s survived |
| 005 | 2026-12-14 07:20 | shots=43 hits=35 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 14.5s survived |
| 006 | 2026-12-14 07:28 | shots=55 hits=43 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 17.5s survived |
| 007 | 2026-12-14 07:34 | shots=43 hits=35 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 14.5s survived |
| 008 | 2026-12-14 07:52 | shots=87 hits=69 kills=15 wave=2 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 2, 27.5s survived |
| 009 | 2026-12-14 08:02 | shots=56 hits=44 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 17.8s survived |
| 010 | 2026-12-14 08:10 | shots=42 hits=35 kills=8 wave=1 | FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1, 14.2s survived |

## ROUND 024 — THE WHITE-FIGURE SAGA IS SETTLED (2026-12-17, pkg28, clean v6 map)

- **Root cause of the inconclusive v5 diagnostic**: spawn v5 used
  `set_actor_scale_3d()` — that method does NOT exist in UE 5.8 python.
  The call raised, was caught+logged, and the report still CLAIMED scale 3.0.
  The six 'megas' were saved at scale 1.0. The proven API is
  `set_actor_scale3d()` (populate_encounters pattern; ENC-era scales persisted
  and read back fine). clean_and_spawn_v6.py uses the right API; readback
  verified 6/6 megas at scale [3.0, 3.0, 3.0] + meshes on every actor.
- **Contamination destroyed**: 14 legacy October proxies (ENC_ x9 incl. the
  Golem on the NE platform, WP_ x3, PU_Key x2) + stale showcase actors.
  clean=True (zero leftovers verified). The round-022 'white rifle mech on
  rounded base' was legacy-proxy contamination and/or player-body misreads.
- **MEGAS RENDER COLORED IN-ENGINE** (shot_00/01/02/03 vision reads): dark
  chitin bodies + red/orange shoulder accents + yellow backpack + red visor +
  green-olive emissive reads. The rawfb v2 Bulwark MIC pipeline WORKS in the
  packaged build. The rounds 011-023 'white body' problem was FRAME
  CONTAMINATION, not material failure. MATERIAL VERDICT: GREEN.
- **The persistent white dome/slab in the lower foreground of EVERY frame
  since round 008 = THE PLAYER BODY**: CommanderCharacter.cpp:50 uses
  /Engine/BasicShapes/Cylinder.Cylinder (default white engine primitive),
  scale (0.8,0.8,0.9) at z=8; first-person camera at z=64 looks down onto its
  own white cylinder. Source-confirmed. CommanderLevelFixSubsystem also
  spawns white BasicShapes at runtime (pit rims). FIX QUEUED pkg29: hide or
  darken CommanderBody + HUD reskin (WAVE violation, Theo batch 2).
- Combat unchanged: 46 shots / 37 hits / 8 kills, wave 1, died 15.2s
  (9 attacks). WIN state still never exercised — FUN job open.
- Density pass landed on HTPC (same night): wraith07_density.py, 124 parts
  beveled, 5,118 -> 23,634 tris (<30k budget), layered chest + asymmetric
  pauldron + crest/brow/vents. Blender triage: 2.4 -> 3.0 (marginal gain;
  wood-grain rust pauldron + raw limb bevels flagged -> v2 in flight).

## ROUND 025 — THREE FIXES VERIFIED + THE GRAYTAIDE WHITE FINDING (2026-12-17, pkg29b)

- **HUD de-wave ✅**: all four shots read "HOSTILES n / KILLS n" — zero WAVE
  text (Theo batch-2 violation cleared at the HUD layer).
- **Player body hidden ✅**: the white dome that contaminated every frame
  since round 008 is GONE (shot_00 vision confirms open view). The
  /Engine/BasicShapes/Cylinder placeholder no longer scores against us.
- **Density WRAITH07 in-engine ✅**: shot_00 shows beveled/chamfered, layered
  chest, asymmetric pauldrons, dark chitin + red/yellow accents. The HTPC
  density pass + Bulwark MIC name-map held through package+cook.
- **GRAYTAIDE RENDERS WHITE IN THE PACKAGE** (shots 01/02/03). Kill-timeline
  reconstruction proves the white figure = type 0 (Graytide): shot_01 KILLS 2
  leaves exactly one type-0 alive; shot_02/03 target type-0 at 1200/151cm.
  Teal Drifter + tan Ratline/Harrower render COLORED — Graytide is the only
  white one. Editor assets read healthy (probe); Bulwark's identical-structure
  MICs render colored in the SAME package → cook-side tint breakage on
  Graytide's specific MICs (rounds-018-020 failure class: "tint reads back
  EXACT but renders WHITE").
- **Fix**: Graytide's 5 slots re-pointed onto the PROVEN Bulwark MIC set
  (fix_graytide_v2.py). Run-1 FAILED persistence (struct-array writeback
  no-op — the documented lesson, re-learned the hard way: same-session verify
  is cache-stale; only fresh-process probes count). Run-2 used the
  density-import pattern (resolved targets + set_material per slot); fresh
  probe reads Bulwark paths off disk. Identity cost: Graytide wears Bulwark
  palette until proper tints are authored (follow-up job).
- Combat: 57/45/8 waves 1-2, died 18.0s. WIN still never exercised — FUN job
  open. Density mesh junk slots (MAT_ground #10, WorldGrid #11) noted for
  cleanup before the character's formal Ebert score.

## ROUND 026 — GRAYTAIDE FIX CONFIRMED; RATLINE EXPOSED (2026-12-17, pkg30)

- **Graytide colored in-package ✅** (shot_01 type-0 target @1.5m: dark
  olive chitin + oxblood back + yellow-green emissive). The Bulwark-MIC swap
  held through package+cook. shot_00: zero white figures.
- **Ratline ALSO white ❌** — round-025's "white figure = Graytide" was WRONG:
  zoom-identified geometry (boxy skull+SNOUT, rib plates, rod+sphere-knob
  pistol) = RATLINE, and it was the standing CORPSE of type-1 ...371 (killed
  3.7s pre-shot; corpses persist). The white set was {Graytide, Ratline};
  Drifter (teal) + Harrower (tan) render colored.
- **Fix**: Ratline 5 slots -> Harrower MIC set 1:1 (identical slot names;
  proven colored). Same persistence pattern (resolved targets + set_material +
  forced save); fresh-process probe reads Harrower paths off disk.
- **Lessons**: (1) corpse persistence fooled identification — kill-timeline
  reconstruction must account for corpses, not just living counts; (2) vision
  GEOMETRY signatures (snout/ribs/pistol) beat timeline-only inference —
  zoom+signature-match is the figure-ID protocol. Both baked into
  Docs/UE_58_PYTHON_CHEATSHEET.md.
- Combat: 43/35/8, died 14.5s; wave-2 trio logged killer=None (transition
  cleanup, kills reconcile to 8). WIN still never exercised — FUN job open.

## ROUND 027 — RATLINE CONFIRMED; WHITE FIGURE = WRAITH07-PROFILE (2026-12-17, pkg31)

- **Ratline colored in-package ✅** (shot_00 live type-1 target @8m, zero
  white figures in frame). Harrower-MIC swap held through cook.
- **White figure persists** (shot_01 left, shot_02 center): tight-zoom =
  sleek ~2m, asymmetric pauldron, layered chest, rifle w/ magazine, base
  platform, yellow head patch = **WRAITH07 profile, NOT a bestiary enemy**.
- **Map dump (48 actors) CLEAN** — no stray humanoids; showcase+6 megas all
  density+Bulwark mat0 visible. Corpses tip prone. Enemies all logged.
- **Prime suspect: WRAITH07_SHOWCASE** (2.5m from spawn, z=100 float =
  "base platform" read, dominates close frames). Action: removed via
  remove_showcase.py (megas remain the showcase; round-028 = diagnostic).
- **FUN job — bot kiting**: won=0 every round ever; bot stood and traded
  (9+ attacks, ~15s). KiteRange 600uu retreat-while-firing (speed 600 >
  max enemy 450). Round-028 = first win-state attempt.

## ROUND 028 — KITING v1 NO-OP EXPOSED; ROOT CAUSE = AddMovementInput ROUTING (2026-12-17, pkg32)

- Kiting v1 COMPILED (build log: [1/3] CommanderPlayerController.cpp), fired
  (dist<600 from t≈4s), moved NOTHING — heartbeat distance profiles identical
  to the no-kiting baseline (closing at enemy speed ~244/s).
- **Root cause documented in our own code**: enemy chase uses
  `MC->AddInputVector(Dir)` because "APawn::AddMovementInput controller
  routing is not [unambiguous]". The original bot strafe was ALSO a no-op
  every round it existed. Fix: kiting v2 (31552c8) — orbit tangent via
  AddInputVector, biased away from nearest enemy bearing (pure retreat pins
  the bot 5m from the south wall); strafe on the same proven path.
- **Round-028 shots LOST**: pkg33 restaging wiped Saved\Screenshots 5 min
  after the round. NEW SEQUENCE RULE: bot round → retrieve shots → parse →
  THEN package. Lesson + rule baked into cheat sheet.
- Showcase diagnostic deferred to round-029 frames (white figure gone =
  showcase; persists = triangulate).

## ROUND 030 — MOVEMENT PROVEN, ORBIT OSCILLATION FOUND, SHOWCASE SAGA CLOSED (2026-12-17, pkg34d)

- **BOT MOVE diag**: mode=1 Walking, ctrl=1, local=1, grounded=1, kite=1 —
  possession healthy; `MC->AddInputVector` MOVES the bot (pos changes).
  vel=0 at 2s samples = bursty 0.25s-timer input, not frozen.
- **v2 orbit OSCILLATES**: bearing-flip rule fires whenever the enemy bearing
  crosses the tangent — pos X jitters ±50uu around spawn, net orbit zero,
  died 14.8s. **v3 (134c188): pure CCW orbit, no flip** — pkg35/round-031.
- **SHOWCASE DIAGNOSTIC CLOSED**: shot_00 = zero white figures; the 008→027
  white-figure saga was WRAITH07_SHOWCASE all along (2m, z=100 float, 2.5m
  from spawn). Removed; 6 megas remain the showcase.
- **FLEET TOOLING SCAR — UNC paths hang the disk-cleanup plugin**: its
  pre_tool_call hook .exists()-probes path tokens from terminal commands;
  `//server/share` tokens block on SMB timeouts (2-9 min each) and the
  plugin serializes ALL tool calls. SIX hangs tonight, every one traced to
  a UNC probe. RULE: scp for node transfers; NEVER put UNC tokens in agent
  tool args. (Plugin itself is fine — it's an upstream hook quirk worth
  reporting to the Commander.)
- Plymouth texture haul staged on Main: ue_stage/plymouth_assets/ (10 PBR
  texture sets + 5 models, 234M). District pass = next LOOKS job.

## ROUNDS 031-032 — THE MOVEMENT ROOT CAUSE, FOUND IN ENGINE SOURCE (2026-12-17)

- BOTH rounds: ~7uu/s crawl (pos 0->+101/14s, 0->+84/12s), vel=0 at every
  sample, mode=Walking, grounded=1, ctrl/local=1 — kiting v3 (0.25s timer)
  AND v4 (0.05s timer) both failed identically.
- **ENGINE GROUND TRUTH (Pawn.cpp:820)**: `APawn::AddMovementInput` is a
  PURE PASSTHROUGH to `MC->AddInputVector` — v1 and v2-v4 were calling the
  same thing. `PerformMovement` CONSUMES PendingInputVector EVERY FRAME →
  timer bursts decay to ~7uu/s. Enemies move full speed because their Tick
  adds input EVERY FRAME. Four "failed" kiting versions = one bug.
- **FIX (kiting v5, 7d7cb96)**: `PlayerTick` override (every frame, gated on
  bBotPlaytest) drives the pure CCW orbit via AddInputVector. BotComplete
  clears the flag. Human WASD untouched. pkg37 = first test.
- **MOVEMENT IS SOLVED ON PAPER — round-033 verifies in-engine.**

## ROUND 033 — MOVEMENT SOLVED (150s survival), STALE AIM EXPOSED, DISTRICT RENDER GAP (2026-12-17)

- **FIRST SURVIVAL**: 150.0s full run, health 82/100, dist swing 525-1758uu =
  full-speed CCW orbit. Kiting v5 (PlayerTick every-frame input) WORKS.
  The 028→032 crawl saga CLOSED (engine source: Pawn.cpp:820 passthrough +
  per-frame input consumption).
- **8.9% hit rate** = new problem: 0.25s aim staleness (112uu) vs moving
  bot+enemy. kills=7, wave stuck 1. **Kiting v6 (0e3b28b): aim EVERY FRAME**
  (search + SetControlRotation in PlayerTick; BotTick keeps fire/shots).
- **DISTRICT PASS 1 RENDER FAILURE**: cook log proves textures built + map
  repointed, but game shows flat gray floors + CHECKERBOARD covers = engine
  default fallback → mesh-dup slot-0 material assignments didn't persist.
  Pass-1 probe never verified mesh→material slots (gap closed by
  repair_plymouth_mesh_mats.py + probe_plymouth_mesh_mats.py).
- **PASS 2 (walls)**: editor-verified OK (4 walls → Cube_PlyWall, tex_ok).
- Repair chain in flight; result gates pkg38 → round-034 = brick district +
  per-frame aim + WIN attempt.

## ROUND 034 — THE MEGAS WERE EATING THE LINE OF FIRE (2026-12-17)

- Kiting v6 (per-frame aim): hit rate UNCHANGED (8.9% -> 7.9%). Staleness
  was never the cause.
- **Impact forensics**: 544/585 shots hit StaticMeshActor_53/48/33/50 at
  exactly Z=100.00, arcs following the orbit band (radius 1150-1470).
- **Screenshot verdict**: a 6m BLACK statue (3x WRAITH07 mega, dark Bulwark
  mat) fills the crosshair; enemies beside it. The six floating megas (Z=100,
  ring around spawn) sit IN the orbit path — undersides eat every ray.
- **FIX (pass 3, 4a937dc)**: megas -> radius-2900 ring OUTSIDE the walls,
  grounded Z=0 (skyline monuments, out of play space).
- **District material root cause**: M_Ply_* MICs ORPHANED — XCOM_Armor_Plate
  parent is tint-only (uasset scan: DiffuseColorMap => -1). Project's OWN
  textured bases exist: M_MAT_road/wall_0/wall_1/wall_2/ground/park/roof
  (hardcoded texture graphs + full PBR trios on disk). Pass 3 swaps dup
  slot-0 onto M_MAT_road/wall_1/wall_0.
- **RULE**: a MIC parameter is only real if the PARENT graph consumes it —
  verify with uasset FName scan before trusting any parameter set.

## ROUND 035 — MOVEMENT BREAKS THE AIM (2026-12-17)

- Megas removed (pass 3) → Z=100 statue impacts GONE, but hit rate flat
  (8.9% -> 9.1%); 480/585 impacts now at Z=0 (floor).
- **THE PATTERN**: stationary bot rounds 024-027 = 80% hits; moving bot
  rounds 033-035 = 9%. MOVEMENT breaks the aim — not staleness.
- Screenshot: crosshair systematically OFF the enemy (same height, offset).
  Prime suspect: camera-COMPONENT transform lag vs per-frame SetControlRotation
  at 600uu/s orbit.
- **FIX (ae12e0f)**: trace from pawn eye (GetActorLocation()+64) along
  GetControlRotation().Vector() — authoritative, bypasses camera lag.
  AIM DIAG logs dot(camDir,toEnemy) + ctrlRot/actorRot — names the broken
  link in the same cycle.
- Floor STILL flat gray (M_MAT_road/asphalt swap not visibly rendering) —
  UV-stretch or cook-skip suspect; registry check queued for pkg40.

## ROUND 036 — THE 284-KM VOID ENEMY (2026-12-17)

- AIM DIAG: dot>0.9 on ALL 292 samples — aim was NEVER broken. Trace fix
  changed nothing (correctly).
- **CORRELATION CRACKED IT**: 269 geometry-hit pairs aimed at a "nearest
  enemy" **284,684uu = 284 KM below the map** — an enemy that fell out of
  the world and kept falling. Bot aimed at the void (dot=1.000), shot the
  floor at its feet. Wave never cleared: void enemy = alive + unkillable.
- **THE 80%→9% COLLAPSE EXPLAINED**: enemies started falling (thin-plane
  floor repoint era / pit / wall pass-through — root cause = follow-up);
  once one fell, aim locked onto it forever.
- **FIX (ffeff2d)**: enemy Z-clamp (>-300uu → teleport (0,-800,300) + stop +
  log) + bot aim skip (<-200uu) + DIAG mirror. pkg41 → round-037 = WIN
  attempt #5.
- Bonus: enemy impacts at Z=147-295 = enemies standing ON cover/steps
  (vertical combat real; clamp target is open floor).

## ROUND 037 — 🏆 FIRST WIN IN GAME HISTORY + GRAY-DISTRICT ROOT CAUSE (2026-12-17)

- **won=1**: elapsed=39.2s, shots=126, hits=115 (91.3%!), kills=15 (full
  clear 3+5+7), wave=3, health=70. The win condition fired for the FIRST
  time ever (001-036 all won=0).
- Z-clamp fired 3x mid-run — enemies still fall out of the world (root cause
  = follow-up), but they come back and die. Winnable.
- **GRAY DISTRICT ROOT CAUSE FOUND**: M_MAT_* graphs built with
  MaterialExpressionTextureObject (no color output) instead of
  MaterialExpressionTextureSample -> BaseColor unconnected -> shader compile
  FAILED at cook -> "Default Material will be used in game" -> gray.
  (fix_materials_mic.py:4 documented this since pkg16; import_fleet_assets.py
  :262 is the bug site.)
- **FIX: rebuild_mat_district.py — 7/7 M_MAT_* rebuilt in-place with proper
  TextureSample (diff->BaseColor RGB, rough->Roughness RGB), recompiled,
  saved. pkg42 -> round-038 = FIRST TEXTURED DISTRICT.**

## ROUNDS 038-039 — WIN STREAK + WALL TILING + FLOOR PLANE (2026-12-17)

- 038: won=1 (95.8% hit, full clear). 039: won=1 (90.6%, full clear). THREE
  straight wins — the game is stably winnable.
- **WALL TILING LANDED (039)**: zoom-verified brick tiles ~10x with mortar
  lines on the sunlit wall. TextureCoordinate->Multiply->UVs works
  (pin names: '' out for TexCoord/Multiply/Constant, 'UVs' in for TexSample).
- **FLOOR STILL FLAT (039)**: PLANE mesh doesn't tile (degenerate UVs) even
  with M_MAT_road applied+compiled+cooked. Walls (cube) tile, floor (plane)
  doesn't -> MESH issue. pkg43 cook log: fresh compile, no DefaultMaterial.
- **FIX (86f0d40)**: floor_cube_fix.py — 4 BO_Floor actors -> thin 2uu CUBE
  (Cube_PlyFloor, M_MAT_road). Cube UVs = proven tiling. 4/4 repointed,
  map-saved. pkg44 -> round-040 = first fully textured district.

## ROUND 040 — floor-cube landed, district still 3/10, EBERT DISPATCHED (2026-12-17)

- won=1 (4th straight: 42.2s, 83.3% hit, full 15/15 clear, health 55). Gameplay SOLID.
- Floor-cube fix landed (gray -> sandy-tan; M_MAT_road applied) but renders FLAT
  (no asphalt grain/tiling visible). Walls weakly brick. Enemies dark-gray blobs
  (distant/shadowed under harsh sun — colored in rounds 034/038, not a mat bug).
- **Material pipeline now correct end-to-end** (TextureSample compiles, tiling
  connects, floor on tiling cube, textures cooked) — yet reads 3/10. The gap is
  NOT graph plumbing; it's flat low-contrast textures + harsh tuned lighting +
  blocky geometry. More material-graph cycles won't close 3->6.2.
- Lighting rig (CommanderLevelFixSubsystem) is ALREADY tuned (half skylight,
  thin fog, sun dimmed 30% — rounds 006-008 anti-blowout balance). Not a quick win.
- **DECISION: stopped guessing, dispatched EBERT** (zero-trust likert) on round-040
  evidence for the authoritative score + ranked weakness roadmap; will fix his TOP
  weakness next, then re-score.
- Clamp XY-position diagnostic committed (root-cause the deterministic enemy fall).

## ROUND 041 (lighting-fix verification) — 2026-12-17
- **5th consecutive WIN** (037-041): 38.8s, 115/124 = 92.7% hit, 15/15 clear, health 70. Gameplay solid through the lighting change.
- **Lighting fix (#1) verified**: SkyLight 0.55->1.2, sun 0.7x->0.5x (10->5). shot_04 crush 63.7%->~35%; shadow detail recoverable; lit wall mid-gray; sky controlled. Still >25% target — AND the raised ambient FLATTENED contrast (enemies blend more). Balance needed, not just more ambient.
- **Clamp XY diagnostic named the fall root cause**: 4 falls all at MAP EDGES (north Y~2044-2243, east X~2299-2493) — enemies get PAST/THROUGH the perimeter walls and drop out. NOT floor clipping. Wall collision not blocking pawns = real defect (clamp mitigates).
- **Enemy pop (#2) recon**: 24 bestiary MICs; bodies near-black (CHITIN DiffuseColor ~0.04); ACCENT_EMISSIVE already glows (EmissiveColor 2.0+). BUT DiffuseColor/EmissiveColor params are `association: GlobalParameter` — per-instance setter returns False (no exception). Need mesh-slot reassignment to fresh vivid MICs OR parent-graph edit. HELD for Ebert round-041 re-score.
- **Ebert round-040: 3.45/7 FAIL** (VC 2.5, FI 2.5; capstone = harsh sun + zero ambient). Roadmap: lighting (#1 FIXED) -> enemy pop (#2) -> material detail (#3) -> dark frames (#4) -> Plymouth identity (#5). Round-041 re-score dispatched (deleg_8bdb57c3).

## ENEMY-POP RECON + DELEGATION — 2026-12-17 (round-041 lane)
- **Parent probe conclusive**: all 24 enemy MICs share ONE parent = `/InterchangeAssets/Materials/FBXLegacyPhongSurfaceMaterial` (UE 5.8 Interchange default FBX material). The "authored" chitin/plate sets were NEVER imported — Interchange replaced them with its Phong placeholder. DiffuseColor/EmissiveColor are GLOBAL parameters (locked per-instance; setter returns False, no exception). Body defaults near-black (CHITIN ~0.04) = the measured charcoal blob. ACCENT_EMISSIVE already glows (EmissiveColor 2.0-2.4).
- **Fix path**: fresh vivid Material assets baked into graph + reassign BESTIARY mesh slots (fallback if GlobalParameter lock unbreakable), OR break the association. Per-type hues: Graytide crimson / Ratline amber / Drifter teal / Bulwark rust / Harrower yellow-green.
- **DELEGATED** (deleg_0975f892, leaf): subagent investigates the lock, applies the fix to MAIN content assets, verifies via probe report. Told NOT to package (orchestrator handles rounds) + enemies ONLY (no district/WRAITH07/megas).
- **Ebert round-041 re-score** (deleg_8bdb57c3) running in parallel — arbitrates lighting-contrast flattening regression + confirms enemy-pop priority.

## ROUND 042 (enemy-pop + shadow-floor verification) — 2026-12-17
- **6th consecutive WIN** (037-042): 40.5s, 115/131 = 87.8% hit, 15/15 clear, health 42. Gameplay solid through both visual fixes.
- **Build chain**: pkg46/pkg46b FATAL on two C++ type errors in the practical-light bind — C2440 (`APointLight::GetLightComponent()` returns base `ULightComponent*`, not `UPointLightComponent*`) then C2039 (`SetAttenuationRadius` lives on `ULocalLightComponent`, the intermediate class, not the base). Fixed by `Cast<ULocalLightComponent>` (4bacec1); pkg46c PASS. **UE 5.8 light-API scar**: attenuation-radius setter is on ULocalLightComponent; GetLightComponent() returns ULightComponent*.
- **ENEMY-POP (#1) VERIFIED + ROBUST**: baked `M_ENEMY_<Type>_Body`/`_Glow` mats + mesh-slot reassign landed (subagent deleg_0975f892, 6cbb921/95c2f4d, merged 119a0fd). shot_04 = "vivid orange-red/amber figure … not a dark charcoal silhouette"; shot_02 (the 44%-crushed dark frame) = "vivid saturated GREEN insectoid … reads clearly, NOT lost in shadow." Enemies pop EVEN in dark framings. Ebert's capstone weakness is FIXED.
- **SHADOW-FLOOR (#2) PARTIAL**: SkyLight 1.2->2.0 + sun 0.5x + 5 practicals (3 streetlamps + 2 harbor floods, all live in-log). Pixel A/B (Rec.709 luma, crush<40/blow>=200): blown ELIMINATED (agg 9.6->5.1%, 0/8 >15%, shot_07 dual-clip blown 18.9->1.0); shot_04 crush 63.8->25.6. BUT agg crushed FLAT (24.6->24.2%) and 4/8 frames still >25% (shot_01 46.6, shot_02 44.4 REGRESSED from 6.0, shot_04 25.6, shot_07 31.3). shot_06 also regressed (2.9->19.2). The rebalance is framing-dependent — practicals are LOCALIZED, so dark framings outside their reach didn't lift; SkyLight 2.0 alone insufficient. Vision confirms those frames still LEGIBLE (dark zones retain texture) but the crush metric is above Ebert's bar.
- **Repo topology scar**: subagent committed enemy-pop from the LAPTOP (6cbb921) while I merged from MAIN (119a0fd) — laptop diverged; compile fixes had to be scp'd laptop->MAIN directly (MAIN is the package node). Laptop reset-to-origin deferred.
- **Remaining (pre-Ebert ranks)**: #1 crushed frames (4/8 >25%, need non-localized lift for dark framings), #2 floating disconnected monoliths/platforms overhead (vision-confirmed, placeholder cleanup), #3 Plymouth identity. Ebert re-score dispatched (deleg_e348c321).

## ROUND 043 (pillar/pit material-defect craft pass) — 2026-12-17
- **7th consecutive WIN** (037-043): 40.0s, 115/129 = 89.1% hit, 15/15 clear, health 62. pkg47 PASS + BOOTED.
- **CRAFT PASS step 1 — material-defect cleanup**: actor-dump recon (47 actors) found BO_Pillar_Center (the central cylinder the bot orbits) rendering `DefaultMaterial` (flat gray) + BO_PitFloor/5x BO_PitRim rendering `WorldGridMaterial` (checker). Assigned district-proven mats: pillar -> M_MAT_wall_0 (brick), pit -> M_MAT_road (asphalt). **Verified persisted via fresh-process readback** (pillar_pit_verify.json OK, 7/7) — the material-persistence law demanded it (same-session save reports lie).
- **Exposure flat**: pixel A/B r042->r043 — agg crush 24.2->25.7%, 4/8 frames >25% UNCHANGED (dark-frame issue is lighting, not material — this pass didn't touch it); worst-blown 12.5->26.6% (bot-run variance, a new blown frame).
- **Vision**: shot_00 brick wall + asphalt floor render with texture, mid-ground solids still flat gray. shot_04 central pillar reads as dark cross-hatch/lattice (brick UV-wrapped on a cylinder + shadow — NOT the gray defect, which is gone); floating disconnected slabs + cube still hang overhead (#2, unaddressed); enemies vivid.
- **Prop haul EMPTY**: the staged ph_models dirs (Barrel_01/02, Rockingchair, etc.) contain no model files — prop detail is not available this pass.
- **ZOMBIE-EDITOR LOCK scar**: `-run=pythonscript` commandlets that load the map do NOT reliably exit, even with `quit_editor()`. A zombie UnrealEditor-Cmd holds the .umap and blocks the next commandlet's save with `MoveFile Error 32` (sharing violation) — the fix script's FIRST save failed silently (report said saved=True but .umap mtime unchanged). Protocol: after every map-writing commandlet, taskkill the lingering UnrealEditor-Cmd by PID. Killed PIDs 14136, 18632, 7060.
- **Ebert re-score: 3.54/7 FAIL (net −0.06)** — verdict committed 9b98fac. Visual Craft +0.25 (pillar fix REAL+visible, shot_04 textured) but OFFSET by Technical −0.5 (exposure regression: worst-blown 12.5→26.6%, shot_01 black-triangle = floating-slab underside, shot_03 lower-third pure white) + Clarity −0.25. Ebert: **"the targeted-fix loop has hit its ceiling again... Reaching 6.2 demands a comprehensive craft pass (materials + geometry + exposure + identity as ONE coordinated effort), not isolated patches."** Gap to 6.2 = 2.66.
- **STRATEGIC PIVOT**: score trajectory 3.45→3.575→3.60→3.54 (FLAT/DECLINING over 4 rounds despite fixes). Round-040 already warned "more material graph cycles won't close 3→6.2." Remaining defects are deep/ambiguous/interconnected (greybox majority, floating climb structures that are intentional gameplay, emissive shard pickups, blown regions). NO clear safe single fix remains. The 6.2 bar requires a comprehensive ART PRODUCTION effort (real Plymouth assets, district-wide PBR, geometry polish, identity) that is a multi-session goal needing Commander direction on asset sourcing/priorities/time — NOT more overnight patches. See PATH_TO_62_ASSESSMENT.md.
