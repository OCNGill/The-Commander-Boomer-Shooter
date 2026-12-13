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
- **FIRE→HIT is unproven.** The bot (`-CommanderBotPlaytest`) exists to prove it.
  If a round shows shots>0, hits=0 → trace/aim is the TOP BUG. Candidates:
  ECC_Visibility vs pawn-capsule collision response, camera height vs capsule
  span, actor yaw not following control rotation.
- **No HUD.** Health/wave are engine on-screen debug messages only. A real player
  cannot see state without them.
- **No hit feedback.** No sound, no VFX, no hit flash — hits are log lines.
- **Pacing unknown.** Enemy speed 300 vs player ~531 uu/s — kiting may trivialize
  waves. Wave 1 = 3 enemies @ ~10 dmg/s each: a passive player dies in ~35s.
- **Bestiary never seen in-game.** Meshes imported 5/5 but zero in-engine
  screenshots exist. Visual parity unproven.
- **Contact patches HALF-CLOSED.** Ratline/Bulwark grounding still fails to read.
- **Ebert last score: 5.25/7.0** (bar 6.2) — visuals carry a 0.95 gap.
- **Corpses persist as actors** (collision dropped, IsDead true). Bot skips them;
  corpse cleanup is still TODO (they accumulate over waves).
- **Wave 2/3 + WIN state never exercised** (bot died in wave 1 in the first
  evidence run). Win path is code-reviewed only.

## Round Log (appended by nightshift_run.py)
| Round | When | Evidence | Verdict |
|---|---|---|---|
