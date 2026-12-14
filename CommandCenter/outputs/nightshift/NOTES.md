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
