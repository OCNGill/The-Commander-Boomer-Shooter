# NIGHT MISSION PLAN — 2027-01-02 (autonomous window)

**Order of record (Commander, 2027-01-02 ~04:00):** "make a list of stuff you can work on here
that doesn't need my decisions — then execute that list until I say stop tomorrow afternoon.
Before starting work on the game, have Liara do a youtube search (transcript grabs) of videos
this week on model releases. I just watched one on Grok 5, and it's game design is crazy. Make
sure we have up to date scripts for UE 5.9 and Blender and we're using the most cutting edge
stuff. Also, we use Ebert as a critic — and that is good, playtester too — one size fits all
for that I guess. All nodes are yours, sleep and Youtube for me — church in the morning and
I'll be back after. Keep working, warm room and all that."

**Session:** local-8a2b60458ac302017fb30a1ed99f96b596cf72d8b50ae09ac8b4549025e0334c
**Window:** 2027-01-02 ~04:00 → Commander says stop tomorrow afternoon (≈01-03 PM).
**Nodes:** ALL released to this mission (Commander). Gaming guard re-checked before each Main run.

---

## GATES — NOT TOUCHED (Commander's 23-item decision queue, delivered 01-01 ~04:10)

- **A1-A6** boomer creative calls: exposure direction, bestiary re-score authorization,
  Ratline head (landed v6 anyway), Bulwark chest (landed v6.2), laptop engine reinstall
  (needs his Epic login), WorldGrid mega re-bind (NOTE: stage-2 already re-bound slot 11
  on 6/6 WRAITH07 actors 01-01 — A6 likely MOOT; verify read-only and report, no mutation).
- **B7-B14** fleet/inference: cron re-pins, DHCP, dflash2, guardian autostart, openrouter,
  camofox, SMB gfsync, fleet-ledger. → config.yaml routing/providers, cron list, node
  inference state, guardian scripts = OFF LIMITS.
- **C15-C18** money/health: RX 6600 XT listing, ConnectorCare, E2D (his morning, together),
  MassHealth dental.
- **D19-D23** carried: HTPC dual checkout, Strata 9B comparison, Geordi caveat, Alex install,
  BOND build-out.
- **Standing:** no publish to public surfaces (HOLD), memory/context never committed,
  window-owns-inference (no llama-server/strata start-stop anywhere; zero-token /health +
  /metrics observation only — NEVER completion probes to live servers).

---

## WAVE 1 — Liara YouTube research (DISPATCHED, deleg_a3804701)

- Scope: model-release videos 2026-12-26 → 2027-01-02; Grok 5 deep-dive (game-design claims,
  VERIFIED vs UNVERIFIED); other releases in window; UE 5.9 / Blender 5.x videos if any.
- Method: channel-transcript-research skill; ytsearchdate enumeration; transcript grabs
  (youtube-transcript-api → yt-dlp fallback → description corroboration).
- Deliverable: `Gillsystems-Commanders-Hermes/research/model-releases-week-2026-12-26_to_2027-01-02.md`
- Game work starts only after this lands (Commander ordering).

## WAVE 2 — UE 5.9 + Blender currency ("most cutting edge stuff")

**UE 5.9 (released 2026-12-10):**
- [x] Recon: Main ALREADY has F:\Unreal_engine\UE_5.9 (layout present; Build.properties probe
      failed — integrity check in flight: Engine\Build listing, UnrealEditor-Cmd.exe, ToolComplete.txt).
- [x] Integrity verdict: **COMPLETE promoted build 5.9.0 (CL 61469031, installed 12-30)** —
      UnrealEditor-Cmd.exe + full DLL set verified on Main.
- [x] **5.9 PROOF EXECUTED** (see UE59_MIGRATION_PROOF_2027-01-02.md): compile ✓, package ✓
      (no plugin trees), nullrhi boot ✓, **-RenderOffScreen boot ✓ (the bridge)**; windowed
      RHI boot ✗ = DXGI_ERROR_NOT_CURRENTLY_AVAILABLE @ 604 MiB VRAM free (strata resident;
      5.8 control boots in identical state → 5.9 preload-viewport allocation change, not decay).
      Migration recommendation documented for Commander's decision queue.
- [ ] 5.9 headlines relevant to us: expanded Python APIs (incl. MATERIALS), Unreal MCP
      (experimental, auto-launches with editor, agent viewport screenshots + scene render +
      perf profiling), Unreal Assistant, Unreal Canvas, Gaussian Splats, Web export, new EULA.
      → potential headless breakthrough on the district UV-wiring ceiling (5.8 Python cannot
      connect_material_expressions; 5.9 materials API may).
- [ ] Script currency: Tools/ue + Tools/python hardcode D:\Unreal_Engine\UE_5.8 (laptop — GONE)
      and F:\Unreal_engine\UE_5.8 (Main). Make engine resolution version-agnostic + auto-detect
      (env UE_ROOT → UE_5.9 → UE_5.8, per-node paths). Deliverable: updated scripts, tested.
- [ ] Migration proof (go/no-go): fresh COPY of project on Main → upgrade copy to 5.9 →
      package + bot round + capture. Live repo migration ONLY if copy proof fully green;
      git = safety net (repo fully pushed as of this writing). Decision documented either way.

**Blender (fleet runs 4.2.23-era; current stable = 5.3.1 (2026-12-08), LTS = 5.2.6):**
- [x] Inventory live installs: Deck = Steam Blender **5.3.1** (already current); HTPC = 4.2.23
      (~/blender-4.2.23-linux-x64, not on PATH); Main = 4.2.23 (C:\); Laptop = none.
- [x] Source fix: download.blender.org = 403 bot-wall (both nodes, browser UA too) →
      **mirror.clarkson.edu** verified 200 (linux 405,880,728 B / windows 425,321,584 B).
      Downloads + side-by-side extract running (Main → C:\blender-5.3.1-windows-x64,
      HTPC → ~/blender-5.3.1-linux-x64). Old versions kept as fallback.
- [x] Repo script currency AUDIT (2027-01-02): main generator bestiary_build.py =
      Cycles + standard bpy.ops surface (stable across 4.2→5.3). Known fix-points:
      (1) `bpy.ops.preferences.addon_enable(module='io_scene_fbx')` @ bestiary_build.py:1904 —
      addons moved to the Extensions platform in 5.x; guard or verify default-enabled at
      smoke test. (2) one legacy `render.engine = 'BLENDER_EEVEE'` assignment in a secondary
      script (paired with a BLENDER_EEVEE_NEXT conditional — likely already guarded).
      No grease-pencil surface; text_add/curve ops stable.
- [ ] Smoke test on 5.3.1 once installs land: bestiary_build.py headless → scratch out dir →
      FBX tri counts vs v6.2 manifest; fix any API breaks; update version docstrings.

## WAVE 3 — Boomer Shooter iteration (starts after Wave 1 digest lands)

State at handoff: repo @ ee969a3 (clean, pushed). v6.2 bestiary (Ratline head + Graytide shin +
Bulwark chest family-match landed). District: Ebert REJECTED 3.35 (NIGHT-054) — ground reads
FLAT because BaseColor-feeding TextureSample UV inputs are unconnected/degenerate (cube per-face
UV stretch, 2.5m/tile). Fix spec: DISTRICT_FIX_SPEC_GUI_LANE.md. Headless 5.8 ceiling confirmed.

- [ ] **District ground fix (Ebert lever #1, NOT gated — materials, not lighting):**
      Lane A: UE 5.9 Python materials API test (if 5.9 proven) — connect TextureSample UVs headless.
      Lane B: C++ commandlet (CommanderLevelFix module) — wire TexCoord→Mul(16..128)→UVs on
      M_MAT_road TextureSample_2/_3, delete orphans (TextureSample_4..7), raise tile, compile, save.
      Lane C (last resort): editor GUI lane — needs live desktop session on Main (gated by
      SSH-crash + Commander presence).
      Then: repackage (package_and_smoke_win64.bat) + bot round + 8-frame capture + pixel metrics
      + Ebert district round-2 re-score (acceptance per spec: ground textured in ≥2 frames;
      Ebert = sanctioned critic per Commander "one size fits all").
- [ ] Bestiary/crew: continue v6-path items with probe gates (Drifter grounding, Graytide shin
      verify) — geometry/asset work only; NO gated creative calls. Ebert re-scores on NEW work
      are critic-lane routine (Commander endorsed Ebert as the single critic+playtester).
- [ ] Evidence doctrine: packaged-game frames via Main (proven pattern: boomer_evening clone →
      package bat → bot_playtest.ps1 → retrieve_shots.ps1 → scp back), night_pixel_metrics.py,
      honest counts, no fabrication.
- [ ] Grok-5/game-design read: fold Liara's digest implications into a design memo (docs only;
      no arch mutation — story is Commander-owned).

## WAVE 4 — Fleet hygiene (background, throughout)

- [ ] Zero-token node health (/health + /metrics only) at each milestone; board rules respected.
- [ ] TEMPORAL_CHECK.md refresh at mission close (standing order).
- [ ] Lessons file: append any new scars (ML-2027-01-02-xxx) to the ACTIVE mistakes JSON.
- [ ] Decision-queue prep (read-only): re-verify state of gated items so his answers execute in
      one pass tomorrow (stale cron errors, A6 moot-check, disk space, etc.).
- [ ] Wiki/repo sync cron 0ea8b0a1ca17: observe only (ran 15 */12; verify last run ok, no edits).

---

## Verification doctrine

Zero-trust on every artifact; Ebert gates on visual claims; ESV verse on every commit
(standing order); CHANGELOG + conductor synced at each milestone; local file paths (not LAN
links) for Commander review; push to private game repo OK (established night-lane practice),
public surfaces HOLD.

**Verse of the watch:** Proverbs 16:3 — "Commit to the LORD whatever you do, and he will
establish your plans." Chosen because the whole window is delegated authority inside hard
gates: work the plan, commit the work, leave the decisions to the Commander alone.
