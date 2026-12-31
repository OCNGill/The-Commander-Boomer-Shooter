# NIGHT MISSION PLAN — 2026-12-31 (overnight, Commander asleep; wake ≈ midday)

**Commander order (~04:00):** "Execute tonights plans. I never got to game — you are working on
another session — but Strata can handle multiple. So ALL nodes are yours. Kill inference on HTPC
should you choose to use it for Blender, otherwise our current Strata stats are decent, 9B running
on Deck for small stuff. Delegate, follow 7D, conductor etc. Do it in steps so things don't time
out. Be aware HTPC is MUCH slower than Main. Keep working until I wake up and we work on E2D
project."

**Session:** local-07e8b9e35cde4c6b9edd4e2c559138 (lane claimed on board)

---

## 0. STATE REVIEW (evidence-first, 04:20)

| Domain | State | Evidence |
|---|---|---|
| Laptop UE 5.8 engine | **GONE** — D:\Unreal_Engine\UE_5.8\Engine\Binaries\Win64 holds only `Saved`; no UnrealEditor-Cmd.exe anywhere on laptop (full scan); dirs mtime 12-30 13:31; 12-28 package logs prove engine existed then | probe_engine2.py output; _package.log engine paths |
| Laptop Blender | INTACT — D:\Blender\blender-4.2.23-windows-x64\blender.exe | ls |
| Main | FREE (no game launchers; strata serving only — untouched per window-owns-inference). UE 5.8 at F:\Unreal_engine\UE_5.8. boomer_evening workspace exists (12-28). C: 36GB free, F: 719GB | tasklist + dir over SSH |
| HTPC | Sibling session local-d91efa64 ACTIVE researching it — **DO NOT TOUCH** (no inference kill, no Blender) | session DB + TEMPORAL_CHECK |
| Deck | 9B serving; no engine work needed | Commander order |
| District Ebert | 3.54/7 vs 6.2 bar; #1 weakness = exposure/flat lighting; round-044 gate OPEN (fixtures never captured in packaged round); v5 shots = 8/8 REAL_SCENE, bot WON | EBERT_ROUND043 verdict, EVENING_HANDOFF_12-28 |
| Bestiary v4 | 5.1/7 ITERATE; deltas #3 (Harrower fragments), #5 (Ratline eyes/head), #6 (Bulwark chest mat), #8 (Graytide fusion), #10 (report truthfulness, +0.5 Truth) open; generator FOUND+VERIFIED (bestiary_build.py @ 89cec13) | EBERT_V4_RETUNE_RESCORE.md |
| Map audit flags | (1332,726) pocket obstacle unidentified; cross-hatched cylinder (shot 00002) unidentified | EVENING_HANDOFF §5b |
| Crew | EDI v05 = finger 3-5 pose-fit off v04 canonical; HERMES/LIARA/GEORDI = full rebuilds (~1 session each) | CREW_V2_FIXLIST.md |
| Repo | main @ c34be37, clean, synced with origin (37 commits pushed 12-30 sweep) | git status |

**Node decisions:**
- ALL UE engine work → **Main** (proven package node; laptop engine dead). Laptop = Blender + docs + git.
- HTPC inference NOT killed: sibling lane is live-researching HTPC Strata right now — killing it
  would collide. Commander offered the option; doctrine says collision beats silence. Noted in handoff.
- Deck: untouched (9B serving).
- Laptop engine loss: flagged for Commander AM. No unattended reinstall (needs Epic login/GUI).

## 1. LEGS (executed in steps; each leg = commit + LEDGER + conductor touch)

### LEG 0 — Plan + lane (DONE)
- [x] Lane claimed; plan written; engine-loss finding recorded.

### LEG 1 — Baseline pixel measurement of v5 shots (laptop, quick)
- [ ] PIL crush/blow measurement of main_shots/v5_shots/*.png (Rec.709 luma, crush<40, blow>=200
      — round-042/043 metric vocabulary) → baseline table for exposure tuning.

### LEG 2 — Exposure/lighting pass (THE lever; Main build cycles)
- [ ] Diagnose: why v5 round reads flat despite fixtures+skylight2.0+practicals (fixtures spawned?
      intensities sane? fog eating light? exposure auto-adjust fighting us?)
- [ ] Tune CommanderLevelFixSubsystem lighting values from MEASURED pixels (not guesses):
      sky light, sun multiplier, practical intensities/radii, fog density, optional post-process
      exposure bias. Keep changes minimal + commented with round evidence.
- [ ] Main cycle per iteration: pull repo → BuildConfiguration package (or cook+package) →
      bot_playtest round (-CommanderBotPlaytest=90) → HighResShots → scp shots back → pixel A/B.
- [ ] Target: 0/8 frames >25% crushed AND 0/8 >15% blown (Ebert r041 bar); iterate max 3 cycles
      tonight; document every measurement.
- [ ] Verify fixtures visible in-frame (pole+head geometry) in the shots — round-044 gate closure.

### LEG 3 — Map audit (Main, read-only commandlet, parallel with LEG 2 builds)
- [ ] Actor dump with loc/mesh/material → identify actor(s) at (1332,726)±100uu (the pin pocket)
      and the cross-hatched cylinder from shot 00002 (right-of-frame, z mid).
- [ ] Verdict per flag: defect (fix next leg) / by-design (document). NO destructive changes.

### LEG 4 — Bestiary #10 report-truthfulness pass (DELEGATED subagent, laptop docs)
- [ ] Reconcile v4 build report + manifests against measured probe data + surgery outcomes;
      overclaims corrected, underclaims fixed; Truth axis target +0.5. Zero asset risk.

### LEG 5 — Bestiary geometry deltas via generator (laptop Blender, Cycles CPU; time-boxed)
- [ ] #3 Harrower fragments: add fragment geometry AT GENERATION time in bestiary_build.py
      (parametric — not blind cutting of the 80-island mesh). Regen → render → vision verify.
- [ ] #8 Graytide weapon-hand fusion: separate held weapon from hand mesh in generator.
- [ ] #5 Ratline eyes: ONLY via clean head-socket rebuild in generator if time remains; else
      document as carried (2 surgery failures already logged; no third blind attempt).
- [ ] Gate: tri-counts within budget, Cycles renders non-blank (manifest-probed), Ebert re-score
      dispatched only if deltas land.

### LEG 6 — Conductor sync + morning handoff (LAST)
- [ ] tracks.md + setup_state.json + CHANGELOG (ESV verse each) + LEDGER lines.
- [ ] NIGHT_HANDOFF_2026-12-31.md: engine-loss flag (AM action: reinstall UE or accept Main-only),
      exposure results, map audit verdicts, bestiary deltas, push status.
- [ ] Commits pushed to origin per fleet standing order (push-HOLD superseded 12-30 sweep).

## 2. GATES & DOCTRINE (non-negotiable)

- Window-owns-inference: ZERO inference restarts anywhere; Main strata consumed HTTP-only/never.
- Main gaming guard: tasklist re-checked before ANY Main run (Commander said no gaming tonight).
- One UnrealEditor-Cmd / one Blender per node at a time; exit codes are not verdicts — markers + disk.
- Cycles CPU for ALL headless renders (EEVEE-headless = proven blank-frame class).
- Ebert 6.2 bar: score after each phase; ≥5 screenshots; no rounding; builder self-assessment
  inadmissible. Never declare victory below bar.
- ESV-verse commits, author Stephen Gill, PUSH to origin (12-30 sweep order).
- Story arch untouched (Commander-owned). No config.yaml/cron/providers touches.
- HTPC + Deck: hands off (sibling lane / serving).
- Laptop engine loss: REPORT, do not attempt unattended reinstall.
- E2D: NOT tonight — Commander's morning project, together.

## 3. WHAT COMMANDER DOES AT WAKE

1. Review NIGHT_HANDOFF_2026-12-31.md (local paths).
2. **DECIDE: laptop UE engine** — reinstall via Epic Launcher (needs his login) or declare
   Main-only engine node permanently.
3. Review exposure iteration results + shots; accept/redirect lighting values.
4. Map audit verdicts (pocket obstacle, cross-hatch cylinder) — fix authorization if defects.
5. Bestiary delta review → Ebert re-score authorization.
6. Then: E2D project (his order).

---
*Plan written 04:30 EST 2026-12-31 by Commander Hermes (session local-07e8b9e3). 7D: this is the
Define+Deliver contract for the night; execution log lands in LEDGER + handoff.*