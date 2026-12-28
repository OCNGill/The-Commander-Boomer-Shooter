# EVENING MISSION PLAN — 2026-12-28 (03:30 → 17:00)

**Commander order (03:29):** "Review where the project stands and make a list of stuff to do
this evening and while I work my last day at the hut... Work on character models, and stuff like
that - assets - music, storyline, level design - do it all. Don't stop, I should be home by 5pm.
When I get back, I can do the login stuff you wanted."

**Session:** local-87db2f34 (lane claimed; stale 12-18 EDI + 12-23 boomer lanes retired per protocol)

---

## 0. STATE REVIEW (where the project stands)

| Domain | State | Evidence |
|---|---|---|
| Gameplay | SHIP-QUALITY | 7 consecutive bot WINs (r037-043), ~89% hit, stable |
| Visuals | GRAYBOX, Ebert **3.54/7** vs **6.2** bar | PATH_TO_62_ASSESSMENT; isolated patches PROVEN EXHAUSTED |
| Bestiary | **v4 kit built, UNSCORED, uncommitted** | out_bestiary_v4 (5 FBX + 20 renders + manifest); v3 scored 4.85, v4 closes the 3 named deltas per build report |
| Crew | EDI v04 hand-bind committed; **HERMES/LIARA/GEORDI still v1 blockouts** (HERMES = 76 tris) | out_crew manifest; Track 8 gate = Ebert ≥8.5 |
| Materials | CC0 Leg A staged (22 slugs/374MB); `phase1_district_materials.py` written, **not run/committed** | MORNING_HANDOFF 12-27 Phase #1 |
| Exposure | C++ practical fixtures committed 12-23 (5 practicals w/ pole+head geometry); **phase3_exposure_fix.py DOES NOT EXIST** (handoff claimed it — false); round-044 capture gate open (needs repackage; laptop pkg = Oct 22, Main clone 6 behind) | CHANGELOG 12-23; find = empty |
| Geometry | Monoliths (BO_Platform_NE, BO_PillarStep_1/2/3, PU_Armor_Platform) = keep+anchor default per seed prompt; not yet anchored | PATH_TO_62 §3#2 |
| Water | Water plugin enabled in .uproject (uncommitted, integrity verified 9/9 plugins); no water surface placed yet | git diff |
| Plymouth identity | ZERO 3D identity assets; Leg B (Quixel/Fab) = **Commander login at ~17:00**; no-account fallback = Blender kitbash | IDENTITY_PASS_HANDOFF |
| Music | **ZERO.** Only Insults wavs + 4 SFX wavs; sound_design_list.md specced | Content/Audio |
| Story | SYSTEM_FRAMEWORK v0.2 + CREW_CHARACTERS specced; Commander owns story arch | Track 7/9 |
| Level design | Track 10 Plymouth BUILDING; OSM corridor done; district = M_Blockout01 graybox | tracks.md |

---

## 1. EVENING TASK LIST (executed autonomously, 03:30 → 17:00)

### LEG 0 — Secure the haul (FIRST, protects 172 uncommitted files)
- [x] Lane reclaim + claim
- [ ] Commit: v4 bestiary kit (17MB), EDI pass-2 stage renders + forensic PNGs + probes,
      12-23/12-27 fixture evidence + round_029, phase1/fix_plymouth material scripts,
      phase2 geometry report, Quixel shopping-list JSON, Content/Video SVGs, out_lighting_v4,
      MORNING_HANDOFF, .uproject Water plugin (separate commit), delete stray `nul`
- ESV-verse commits, author Stephen Gill, LOCAL ONLY (push HELD per repo doctrine)

### LEG 1 — Character models: bestiary v4 → Ebert verify → UE (direct, ~2.5h)
- [ ] Ebert-score v4 renders (5 heroes + turn/silh plates) vs the 3 v3 deltas
      (Ratline head-neck seam, Drifter underside lobes, blown whites) — rubric at
      OCNGill/Agents/Ebert/designs/zero_trust_likert_rubric.md; ≥5 screenshots mandatory
- [ ] Verdict → CommandCenter/outputs/ebert/EBERT_V4_ENEMY_VERDICT.md + LEDGER line
- [ ] Import v4 FBX → UE (laptop commandlet, proven spawn/import path), material re-bind
      (WorldGridMaterial regression class — re-bind from verification copies), map readback verify
- [ ] Graytide feet blowout (vision-flagged on hero render) → note for rig retune, do NOT chase tonight

### LEG 2 — Assets: district craft pass (direct, ~3h, laptop UE commandlets)
- [ ] Review + run `phase1_district_materials.py` (CC0 diff+rough onto district — proven ceiling)
- [ ] Monolith anchoring (keep+anchor default): support geometry/seawall bases + materials on
      BO_Platform_NE / BO_PillarStep_1/2/3 / PU_Armor_Platform — NO gameplay deletion
- [ ] Water: place harbor water surface (plugin now enabled) on the waterfront edge
- [ ] Floater black-triangle fix: shade undersides (shot_01 defect)
- [ ] Verify: actor-dump readback + fresh-process material verdict (two verdicts, never stale headline)

### LEG 3 — Assets: Plymouth identity fallback kitbash (Blender, ~2.5h)
- [ ] No-login fallback per IDENTITY_PASS_HANDOFF §2 Leg B: model harbor kit in Blender
      (laptop D:\Blender 4.2.23): lighthouse, dock/pier section, seawall + coping, fish shack,
      crates/barrels/lobster pots; skin with staged CC0 (brick/plaster/wood_planks/mossy_stone)
- [ ] Turnaround renders → vision verify → FBX export → queue for UE import
- [ ] When Commander lands + logs into Fab: swap/augment with Quixel assets (his call)

### LEG 4 — Music (DELEGATED subagent, ~1.5h background)
- [ ] Source CC0/public-domain music (Kenney audio packs / FreePD / OpenGameArt CC0-filter),
      NO login-gated sources; 4-6 tracks: ambient/menu, combat loop, boss, victory+defeat stings
- [ ] Stage in CommandCenter/outputs/music-1228/ + manifest (title, URL, license, duration, use)
- [ ] Commander reviews → I stage into Content/Audio/Music + wire integration spec (sound_design_list.md)
- [ ] Fallback if sourcing blocked: procedural dark-ambient stems (numpy synth) — flagged as placeholder

### LEG 5 — Storyline (DELEGATED subagent, ~1.5h background) — PROPOSALS ONLY
- [ ] Act 1 audio-log scripts (6, in-world, The System factions, Plymouth ground zero)
- [ ] Faction dossier expansion (shadow govt / corp-insurance cartel / AI corps / captured institutions)
- [ ] Choice-wheel intro dialogue beats + 5-act beat map
- [ ] Write to CommandCenter/outputs/story-1228/ — NEVER edit SYSTEM_FRAMEWORK.md (Commander owns arch)

### LEG 6 — Level design (DELEGATED subagent, ~1.5h background)
- [ ] Plymouth district level-design doc: encounter pacing, wave flow, identity-landmark placement
      plan (rides Leg 3 kitbash now, Leg B Quixel later), verticality graph for the monoliths,
      audio-log placement cross-ref, waterfront extension concept

### LEG 7 — Crew pass (direct, ~1h, after LEG 1)
- [ ] Ebert-score crew four renders (out_crew v1 blockouts vs EDI v04 benchmark)
- [ ] Per-character fixlists → CommandCenter/briefs/CREW_V2_FIXLIST.md (full rebuild = days; tonight = scored fixlists + quick wins only if time)

### LEG 8 — Handoff for Commander's 17:00 return (LAST, ~1h)
- [ ] EVENING_HANDOFF_2026-12-28.md: scores per leg, commit hashes (PUSH HELD), the login
      checklist (Fab/Quixel turnkey — Quixel_Fab_Assets_Morning_Login.json), decisions needed
      (normal-map path, monolith geometry confirm, music pick, interim-floor acceptance)
- [ ] conductor/tracks.md + setup_state.json refresh, root CHANGELOG entries, LEDGER lines

---

## 2. GATES & DOCTRINE (non-negotiable tonight)

- **Ebert 6.2 bar** — score after each phase; ≥5 screenshots + no rounding; any axis 1.0 = categorical fail
- **Window-owns-inference** — NEVER restart llama/strata anywhere; consume :8080 HTTP only
- **Main gaming guard** — re-check tasklist for launchers before ANY Main run (Main = free now, verified 03:33)
- **One UnrealEditor-Cmd / one Blender per node at a time**; exit codes are not verdicts — markers + disk are
- **HTPC RAM** — one Blender, flock, ≤3 models 720x900 EEVEE 48 samples (prefer laptop Blender tonight)
- **No config.yaml / cron / providers / model-routing touches** (Commander domain)
- **Commits: ESV verse + one-line rationale, author Stephen Gill, LOCAL ONLY — PUSH HELD**
- **Never declare victory** until Ebert ≥6.2 or Commander accepts interim floor
- **Story arch is the Commander's** — all story output = proposals, never framework edits
- **No destructive guesses** — monoliths anchored not deleted; anything ambiguous gets documented for morning

## 3. WHAT COMMANDER DOES AT 17:00 (the login stuff)

1. Fab/Quixel login (Epic account) → execute Leg B download from the staged shopping list
   (`Quixel_Fab_Assets_Morning_Login.json` + MORNING_HANDOFF §3)
2. Normal-map decision: (a) C++/editor path, (b) accept diff+rough ceiling, (c) Quixel baked normals
3. Monolith geometry confirmation (keep+anchor applied tonight — confirm or redirect)
4. Music track pick from the staged CC0 haul
5. Bar confirmation: 6.2 hard gate vs interim ship-quality floor
6. Review local File Explorer paths → then (and only then) push HOLD releases
