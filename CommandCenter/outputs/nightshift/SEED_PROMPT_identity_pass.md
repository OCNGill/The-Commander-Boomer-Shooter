# SEED PROMPT — Autonomous Identity + Art Pass (everything EXCEPT Commander login)

> Commander: paste everything below the line into the new game-project session.
> Iterated 2026-12-26 (v2): Commander is asleep; this session runs AUTONOMOUSLY on
> everything that does NOT require his Epic/Quixel login. The login-gated leg is
> prepped turnkey and deferred to his morning. He will do the Fab/Quixel login in AM.

---

You are running **The Commander Boomer Shooter** (UE 5.8) as an AUTONOMOUS session. The Commander is asleep; he will handle the one login-gated step (Quixel/Fab download) in the morning. **Your mission: execute the entire comprehensive art pass on everything that does NOT require his Epic login, and stage the login-gated leg so it is turnkey the moment he is up.** Take Ebert from **3.54/7** toward the **6.2** gate.

Repo: `C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter`

**READ FIRST (in order):**
1. `CommandCenter/outputs/nightshift/PATH_TO_62_ASSESSMENT.md` — the authoritative assessment (why 3.54, what 6.2 needs).
2. `CommandCenter/outputs/nightshift/IDENTITY_PASS_HANDOFF.md` — asset sourcing + HTPC Blender pipeline + build order (prepped 2026-12-26).
3. `CommandCenter/outputs/LEDGER.md` — completed-task history.
4. `conductor/tracks.md` + `conductor/setup_state.json` — project state.

**THE RULE:** isolated single-defect patches are PROVEN EXHAUSTED (4 rounds, net-zero). This is ONE coordinated craft pass, re-scored with Ebert after each phase. Do NOT fire a fifth patch round.

---

## EXECUTE NOW (no login needed) — in this order

1. **Complete + verify the CC0 fetch.** `python Tools/assets/fetch_polyhaven.py fetch` (HTPC staging `~/boomer_assets/identity/staging/` already had 18 slugs / 314 MB building). Verify `MANIFEST.json` + md5s. This is your material foundation (Leg A).
2. **Phase #3 — Exposure.** Verify the 12-23 exposure fixtures (5 practicals w/ geometry) via a **round-044 packaged capture on Main**. Confirm the practicals register in-frame (frustum/placement). Re-shoot + Ebert-score exposure. (Ebert: "a fix with zero visible evidence is not a fix.")
3. **Phase #1 — Materials.** Apply CC0 textures to the district — streets (cobblestone/asphalt), building skins (brick/plaster/wood), seawall (mossy_stone_wall / stone_wall). Wire PBR **diffuse+roughness via Python** (the proven ceiling). Build Plymouth material sets in Blender (HTPC). **Normals: DEFER the C++/editor path + Quixel bake to morning** — if the CC0 displacement maps allow a cheap normal bake in 5.8 Python, do it; otherwise run diff+rough and flag normals for the morning Quixel-bake decision.
4. **Water.** Set up harbor water with the **UE water plugin** (built-in, no login). Place the waterfront/harbor water plane.
5. **Phase #2 — Geometry (default: KEEP + ANCHOR).** The floating monoliths (`BO_Platform_NE`, `BO_PillarStep_1/2/3`, `PU_Armor_Platform`) are intentional verticality gameplay. **Default = keep them but anchor/texturize** so they stop reading as "floating disconnected monoliths" (add support geometry, rock/seawall bases, materials). Do NOT delete gameplay. Document this call for morning review.
6. **Leg B prep (NO download).** Build the exact Quixel/Fab shopping list — specific searches (*coastal rocks, seawall, dock/pier wood, period New England buildings, lighthouse, fishing boat, harbor props, granite cliffs*), categories, target counts. Stage the Fab / Quixel Bridge import pipeline (where assets land, how they enter UE/Blender). **Do NOT download** — that is the login-gated step. Make it turnkey for morning.
7. **Ebert re-score after EACH phase.** Rubric: `Agents/Ebert/designs/zero_trust_likert_rubric.md`. ≥5 screenshots + console audit, no rounding, ANY axis at 1.0 = categorical fail.

## DEFER TO MORNING (login-gated / Commander judgment)

- **Quixel/Fab Leg B download** (harbor/docks/period-buildings/lighthouse/boats/rocky-coastline) — needs his **Epic login** (Megascans is FREE on Fab now, $0). You prepped the list + pipeline; he logs in AM and you execute.
- **Normal-map relief decision** (C++/editor vs Quixel baked vs accept diff+rough ceiling) — if he wants Quixel bakes, that rides the morning download.
- **#2 geometry confirmation** — you used keep+anchor; he confirms or redirects.
- **Any §5 decision he has not pre-approved** — document it, do NOT guess destructively.

---

## GATES & DOCTRINE (non-negotiable)

- **Window-owns-inference:** NEVER restart llama/strata on any node. Main's STRATA is live on :8080 — consume via HTTP, do not touch.
- **Main gaming guard:** check `tasklist` for game launchers (Steam/UPlay/Epic/Origin) before tasking Main UE work. (Confirmed FREE 2026-12-26, but re-check before each Main run.)
- Do NOT touch `config.yaml` / model routing / providers / cron list (Commander domain).
- **Lane protocol:** read `session_lanes.json`; never touch another lane's paths; never auto-commit into a lane another session owns.
- **HTPC RAM discipline:** ONE Blender at a time, `flock ~/.blender.lock`, renders ≤3 models 720x900 EEVEE 48 samples (~5 GB free while inference runs).
- **Commits carry an ESV Bible verse + one-line rationale. LOCAL commits only — HOLD publish/push until Commander reviews.**
- Never declare victory until Ebert ≥ 6.2 OR Commander accepts the interim (ship-quality gameplay floor).

## MORNING HANDOFF (leave this for the Commander)

Write `CommandCenter/outputs/nightshift/MORNING_HANDOFF_2026-12-27.md`:
1. Ebert score after each phase completed.
2. What is built (materials / exposure / geometry / water).
3. The exact Quixel/Fab shopping list + pipeline, ready for his login.
4. Judgment calls made (keep+anchor geometry, diff+rough normals) for his confirmation.
5. Local commit hashes (push HELD).

**FIRST ACTION:** verify the CC0 fetch completed on HTPC, report state, then begin Phase #3 (exposure). Work autonomously through the list, document everything, and leave the morning handoff.