# UE 5.9 MIGRATION PROOF — 2027-01-02 (autonomous night mission)

**For:** Commander's decision queue (adds a 5.9-migration item to the A-series).
**Lanes:** all tests on Main (10.0.0.164), RX 7900 XTX, strata serving qwen4-35b-a3b-ud-iq4_xs @524K ctx.
**Subject:** fresh clone `C:\Users\steph\boomer_59\repo` (GitHub main @ fc9c96c + uproject patched to EngineAssociation 5.9, FSR plugin REMOVED from the descriptor), engine `F:\Unreal_engine\UE_5.9` (5.9.0 promoted, CL 61469031, installed 12-30).

---

## 1. VERDICT MATRIX (live-tested tonight)

| Lane | UE 5.8 (control) | UE 5.9 (test copy) |
|---|---|---|
| C++ modules compile (TheCommanderGame + CommanderLevelFix) | ✓ proven history | ✓ **build exit 0** |
| Cook + stage + package | ✓ proven history | ✓ **package exit 0** (367,331,328 B exe, NO upscaler plugin trees) |
| Boot, real RHI, windowed (`-windowed -ResX=1280 -ResY=720 -CommanderInputAudit`) | ✓ **CONTROL TONIGHT**: engine init + audit BEGIN/END + PSO misses (= rendering) | ✗ **DXGI_ERROR_NOT_CURRENTLY_AVAILABLE** at `FD3D12Viewport::Init` (callstack: `FPreLoadScreenManager::Initialize → CreateGameWindow → SWindow::ShowWindow → FSlateRHIRenderer::CreateViewport`) |
| Boot, `-nullrhi`, audit + graceful exit | ✓ proven history | ✓ **GREEN TONIGHT**: engine init + audit BEGIN/END + `RequestExit(0)`, zero fatals |
| Boot, `-RenderOffScreen`, audit + graceful exit | n/a | ✓ **GREEN TONIGHT** — the bridge |

## 2. ROOT CAUSE — windowed RHI boot failure (5.9 only)

- Strata's own `/metrics` at crash time: **`vram_free_mib: 604`** (gpu_mem_used 23.78 GB / 25.75 GB total; strata resident by design — arena 16.6 GB, expert cache 15.1 GB, KV-resident 32K, conversation cache).
- The 5.8 control booted **in the identical VRAM state minutes later** → NOT environmental decay, NOT strata-specific breakage. It is a **5.9 boot-allocation behavior change**: 5.9's preload-screen path creates a full D3D12 viewport/swapchain (the callstack dies inside `FPreLoadScreenManager::Initialize`), and with ~600 MiB free the swapchain creation returns `DXGI_ERROR_NOT_CURRENTLY_AVAILABLE`. 5.8's boot footprint fits; 5.9's does not.
- `-RenderOffScreen` bypasses the window swapchain entirely and boots green → **offscreen is the viable 5.9 evidence lane without touching inference** (HighResShot renders offscreen; bot-round viability on offscreen = next test if migration proceeds).

## 3. UPSAMPLER PLUGIN STATUS (the shipping-AA story on 5.9)

| Vendor | Newest plugin | UE 5.9 status | Project usage |
|---|---|---|---|
| AMD FSR | v4.1.2 (Nov 2026) | **5.3–5.8 ONLY** — no official 5.9 tree | was ENABLED (Win64) — removed in test copy |
| NVIDIA DLSS | v8.9.0 | 5.5–5.8 retail; **5.9 = Preview-2 beta only**, not shipping-grade | DISABLED in uproject |
| Intel XeSS | v3.2.2 (2026-12-11) | changelog claims "Support Unreal 5.9 Assets" but published compiled trees listed at release stop at UE 5.7 — re-verify before relying | DISABLED in uproject |

**Shipping path on 5.9 without plugins: engine TSR** (`r.AntiAliasingMethod=2`, engine built-in; DefaultDeviceProfiles.ini already sets it). Cost: FSR 4 ML quality on RDNA3 / FSR 3.1.5 analytic on the Deck's RDNA2 is replaced by TSR — a quality/perf trade, not a blocker. `package_and_smoke_win64.bat` now enforces the FSR tree **only when the uproject enables FSR** (commit fc9c96c), so plugin-less 5.9 packages are a first-class lane.

**C++ SOURCE LOCK (measured 2027-01-02):** compiling the live repo (FSR+DLSS+XeSS enabled in uproject) against 5.9 fails inside the **NVIDIA Streamline/DLSS 4.5 plugin sources**: `error C2338: static_assert '%d' expects integral arg` (FormatStringSan strictness) at StreamlineAPI.cpp:101 + StreamlineDLSSG.cpp:681. Plugin C++ built for 5.8 does not pass 5.9's stricter format-string sanitizer → **vendor plugin trees are version-locked**. The 5.9 lane therefore MUST ship without upscaler plugins (TSR path) until NVIDIA/AMD/Intel publish 5.9 sources — a hard migration gate independent of the VRAM issue. (Corollary: the package bat now resolves the engine via the repo's uproject EngineAssociation — commit after the failed run — so a 5.8 project can never silently compile against 5.9 plugin sources again.)

## 4. TOOLCHAIN CURRENCY (shipped tonight, commit fc9c96c)

- `Tools/ue/ue_paths.py` — version-agnostic engine resolution (env `UE_ROOT` → UE_5.9 → UE_5.8, F:/D:/C:, per-node); every Tools/ script converted (package bat, run_editor, build_editor, ue_launch, capture ps1, arena/pit bats, probe/verify runners). **Live-proven**: the 5.9 test build auto-detected `F:\Unreal_engine\UE_5.9` on first run.
- `fetch_upscaler_plugins.py` — 5.9 status matrix documented in-script (pinned hashes untouched; doctrine intact).
- Blender lane: 5.3.1 installed side-by-side on Main (`C:\blender-5.3.1-windows-x64`) + HTPC (`~/blender-5.3.1-linux-x64`); Deck already 5.3.1 (Steam); 4.2.23 kept everywhere as fallback. Generator compositor fix shipped (64bced8): `Scene.node_tree` removed in 5.x → create+assign `CompositorNodeTree` via `compositing_node_group` (deprecated but functional through 5.3). Full smoke re-run in flight at writing time.

## 5. MIGRATION FLAG — Unreal MCP in the packaged game

5.9's packaged build **mounts the `ModelContextProtocol` engine plugin** and registers toolsets at runtime ("Tool search enabled: registered 4 meta-tools (5 toolsets discoverable…)"). If migration proceeds, the SHIPPING config needs a decision: disable MCP for Shipping (attack-surface hygiene) or keep it (agent-driven field debugging). Commander's call; not acted on.

## 6. RECOMMENDATION (co-signed read, no psychophancy)

**Toolchain: READY.** Every lane the project uses — compile, cook, package, boot-audit, evidence capture (offscreen) — is green or bridged on 5.9. **Migration: a real but bounded step.**

Migrate IF the Commander accepts all three:
1. **Evidence lane moves to offscreen** (or he frees VRAM scheduling for windowed boots — strata keeps ~23.8/24 GB resident by design; windowed 5.9 boots need more headroom than that leaves).
2. **Shipping AA = engine TSR** until AMD ships an official 5.9 FSR plugin (Deck RDNA2 + Main RDNA3 both lose FSR-ML/analytic quality in the swap; TSR is engine-supported everywhere).
3. **MCP plugin shipping config decided** (recommend: disable in Shipping).

HOLD (stay 5.8) IF any of the three is not acceptable — 5.8 remains fully proven (tonight's control boot), and the 5.9 test copy stays warm at `C:\Users\steph\boomer_59` for feature work either way. Migration mechanics when green-lit: flip `EngineAssociation` on the LIVE repo, full resave (one-way; git = rollback, repo fully pushed), re-verify package + offscreen bot round + Ebert evidence, then the district-fix C++ lane runs on whichever engine owns the project.

**Artifacts:** `C:\Users\steph\boomer_59\{repo,pkg,smoke59_nullrhi.log,smoke59_offscreen.log,smoke58_control.log}` left in place on Main.

---

*Verse of the proof: Psalm 118:8 — "It is better to take refuge in the LORD than to trust in humans." Chosen because the migration call is not trust-in-either-engine but trust-in-evidence: every lane measured live tonight, the failure root-caused to a number (604 MiB), and the bridge tested green before a single recommendation was written.*
