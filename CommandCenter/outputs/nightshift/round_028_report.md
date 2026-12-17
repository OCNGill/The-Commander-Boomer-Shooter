# NIGHTSHIFT ROUND 028 REPORT

- When: 2026-12-17T05:37 (pkg32 — showcase removed + kiting v1)
- Raw log: `round_028_log.txt` · screenshots LOST (see below) — log carries the forensics

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 14.8s |
| Shots / Hits / Kills | 43 / 33 / 8 |
| Waves | 1:3 cleared, 2:5 cleared (8 total), died before/at wave 3 |
| Player | health 0, lost |
| Build | `[1/3] Compile CommanderPlayerController.cpp` — kiting v1 CONFIRMED compiled |

## VERDICT — KITING v1 WAS A COMPILED, EXECUTED, PERFECT NO-OP; ROOT CAUSE FOUND

1. **The bot never moved.** Heartbeat distance profiles are IDENTICAL to the
   no-kiting baseline (1128 → 528 → 151 → 154 → 597 → 139, closing at enemy
   speed ~244/s). Kiting v1 compiled (build log proves it), its conditions
   fired (dist < 600 from t≈4s), and `MyPawn->AddMovementInput(Away, 1.0f)`
   moved nothing.
2. **Root cause — the codebase already documented the scar.** Enemy chase
   (CommanderEnemy.cpp:233-240): *"AddInputVector is unambiguous for
   unpossessed characters; the APawn::AddMovementInput controller routing is
   not."* Enemies drive `MC->AddInputVector(Dir, 1.0f)` directly and move
   fine. `APawn::AddMovementInput` routes through the controller and is a
   NO-OP in this build — which also means the ORIGINAL random strafe (same
   call) was a no-op in EVERY round since it was written.
3. **Fix shipped: kiting v2 (31552c8)** — orbit the arena tangentially via
   `MC->AddInputVector`, biased away from the nearest enemy's bearing (pure
   retreat pins the bot against the south wall 5m from spawn); strafe
   fallback moved to the same proven path. pkg33 = first test (round-029).
4. **Showcase diagnostic: UNRESOLVED this round** — the screenshots were
   wiped by pkg33's staging before retrieval (lesson below). Round-029
   frames carry the diagnostic instead: white figure gone = showcase;
   persists = triangulate.

## Lesson logged (NOTES + cheat sheet)

- **RETRIEVE SHOTS IMMEDIATELY AFTER A BOT ROUND.** package_and_smoke
  restages `TheCommander_Pkg\Win64` and wipes `Saved\Screenshots`. Round-028
  shots (3 markers fired) were lost to a package started 5 minutes after the
  round. Sequence must be: bot round → retrieve shots → parse → THEN package.
- **APawn::AddMovementInput is a no-op in this build** — drive
  `GetCharacterMovement()->AddInputVector()` instead (the enemy-proven path).
  Any future bot/AI movement code uses AddInputVector; the controller routing
  is documented-broken and now empirically confirmed twice.

## Next

pkg33 (kiting v2) → bot33 → round-029: first REAL win attempt (orbit keeps
every chaser at a speed disadvantage: bot 600 > max enemy 450; 15 enemies ×
~48 dps ≈ 35s sustained fire < 120s bot duration). Then Ebert formal score
dispatch with round-029 (+027) evidence.