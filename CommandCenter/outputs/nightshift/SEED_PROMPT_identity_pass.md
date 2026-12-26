# SEED PROMPT — new game-project session (Plymouth identity + comprehensive art pass)

> Commander: paste everything below the line into the new session under the game project.

---

You are continuing **The Commander Boomer Shooter** (UE 5.8). Your mission: the **Plymouth identity + comprehensive art pass** — take Ebert from **3.54/7** toward the **6.2** gate. Repo: `C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter`.

**READ FIRST (in order):**
1. `CommandCenter/outputs/nightshift/PATH_TO_62_ASSESSMENT.md` — the authoritative assessment (why 3.54, what 6.2 needs, the 5 decisions).
2. `CommandCenter/outputs/nightshift/IDENTITY_PASS_HANDOFF.md` — asset sourcing + HTPC Blender pipeline + build order (prepped 2026-12-26).
3. `CommandCenter/outputs/LEDGER.md` — completed-task history.
4. `conductor/tracks.md` + `conductor/setup_state.json` — project state.

**THE RULE:** isolated single-defect patches are PROVEN EXHAUSTED (4 rounds, net-zero). 6.2 requires ONE coordinated craft pass (materials + geometry + exposure + identity together), re-scored with Ebert after each phase. Do not fire a fifth patch round.

**PREPPED FOR YOU:**
- **CC0 material leg (no login):** `Tools/assets/fetch_polyhaven.py` (Poly Haven API, free/keyless). Run `python fetch_polyhaven.py fetch` to stage textures+HDRIs — identity targets (ocean/rock/sand/mossy-stone-wall + coast/sea/storm HDRIs) were added 2026-12-26. Laptop staging already holds 15 slugs / 257 MB; re-fetch to HTPC.
- **HTPC Blender node:** Blender 4.2.23 at `/home/gillsystems-htpc/blender-4.2.23-linux-x64/blender`; identity staging at `~/boomer_assets/identity/`. RAM discipline: ONE Blender at a time, `flock ~/.blender.lock`, renders ≤3 models 720x900 EEVEE 48 samples.
- **Main node:** UE 5.8 for packaging/commandlets. Confirmed FREE 2026-12-26 (not gaming); STRATA inference live on :8080 — **do NOT restart it** (window-owns-inference). Check game launchers (tasklist) before tasking Main.

**IDENTITY = TWO LEGS:**
- **Leg A — CC0 materials (ready):** fetch_polyhaven.py → building skins, streets, seawall, sky. Covers #1 + partial #4.
- **Leg B — Quixel/Fab structures (NEEDS Commander's Epic account; Megascans is FREE on Fab now):** harbor/docks/period-buildings/lighthouse/boats/water/rocky-coastline. This is the #4 hard blocker. Commander is present at handoff → have him log into Fab / Quixel Bridge, OR use the Blender-model + CC0-skin fallback (no account).

**BUILD ORDER (re-score Ebert after each):** #3 exposure (verify the 12-23 fixtures via round-044 packaged capture on Main) → #1 materials (apply CC0 to district; normals need C++/editor or Quixel baked) → #2 geometry (Commander call: monolith gameplay-vs-aesthetics) → #4 identity (Leg B structures + CC0 skins → Plymouth map).

**GATES & DOCTRINE:**
- Ebert ≥ 6.2 (hard) OR Commander-approved interim (ship-quality gameplay). Rubric: `Agents/Ebert/designs/zero_trust_likert_rubric.md`. Screenshots mandatory; never declare victory until it passes.
- Window-owns-inference: NEVER restart llama/strata on any node.
- Do NOT touch config.yaml / model routing / providers / cron list (Commander domain).
- Lane protocol: read `session_lanes.json`; never touch another lane's paths.
- Commits carry an ESV Bible verse + one-line rationale. **Local commits only — HOLD publish/push until Commander reviews local files.**

**FIRST ACTION:** Report current state, then confirm the Commander's PATH_TO_62 §5 decisions (asset sourcing, priority, time, bar, normal-map path) + the #2 geometry call. If he pre-approves the defaults — Quixel/Fab sourcing, order exposure→materials→geometry→identity, 6.2 gate with a ship-quality interim floor, Quixel baked normals — start **Phase #3 (exposure)** immediately and queue the identity legs behind it.