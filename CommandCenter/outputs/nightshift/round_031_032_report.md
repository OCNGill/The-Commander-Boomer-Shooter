# NIGHTSHIFT ROUNDS 031-032 REPORT (bot35/pkg35 + bot36/pkg36 — kiting v3/v4)

- When: 2026-12-17T07:00-07:35 · Logs: `round_031_log.txt`, `round_032_log.txt`

## Evidence

| Round | Build | Movement fix | Result |
|---|---|---|---|
| 031 | pkg35 | kiting v3 (pure CCW, 0.25s timer) | died 15.8s — pos 0→+101 over 14s (~7uu/s), vel=0 every sample |
| 032 | pkg36 | kiting v4 (0.05s timer) | died ~15s — pos 0→+84 over 12s (~7uu/s), vel=0 every sample |

Both rounds: kills=8 (waves 1+2 cleared), lost before wave 3. mode=1 Walking,
grounded=1, ctrl/local healthy.

## THE ROOT CAUSE (engine source, ground truth)

`Pawn.cpp:820` (UE 5.8): **`APawn::AddMovementInput` is a pure passthrough to
`MovementComponent->AddInputVector`** — v1 (AddMovementInput) and v2-v4
(MC->AddInputVector) were calling THE SAME THING. And
`UCharacterMovementComponent::PerformMovement` **consumes PendingInputVector
EVERY FRAME** — so any timer-driven burst (0.25s, 0.05s) decays to ~7uu/s:
input added, consumed next frame, zero for the remaining ~2-14 frames,
braking decay between bursts. The enemies move at full speed because their
Tick adds input EVERY FRAME. That was the whole mystery — four "failed"
kiting versions (028-032) were one bug seen four times.

## FIX SHIPPED — kiting v5 (7d7cb96)

`PlayerTick` override (runs every frame for the local controller), gated on
`bBotPlaytest`: pure CCW orbit via `MC->AddInputVector` — the enemy-proven
every-frame cadence. `BotComplete` clears the flag. Human WASD untouched.
BotMoveTick/0.05s timer removed (superseded).

## STATUS

pkg37 (kiting v5 + Plymouth textured district) in flight → round-033 = first
full-speed orbit + first textured ground. Win state finally reachable.