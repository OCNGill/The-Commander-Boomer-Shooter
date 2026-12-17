# NIGHTSHIFT ROUND 030 REPORT (bot34 / pkg34d — movement diag)

- When: 2026-12-17T06:52 · Log: `round_030_log.txt` · 3 shots: `round_030_shots/`

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 14.8s | Shots/Hits/Kills | 44 / 33 / 8 |
| Result | health 0, lost (wave 3 never reached) |
| BOT MOVE diag | pos X: -0.1 → +50.1 → +49.9 → +24.5 → -0.2 (oscillation!) |
| State | mode=1 Walking, ctrl=1, local=1, grounded=1, kite=1, vel=0 at samples |

## VERDICT — MOVEMENT FIXED (AddInputVector), ORBIT LOGIC BROKEN (flip oscillation), SHOWCASE CONFIRMED GONE

1. **The bot MOVES now.** `MC->AddInputVector` (the enemy-proven path) works:
   position changes across samples. Possession state healthy: Walking,
   locally controlled, grounded. `vel=0` at 2s samples = bursty input
   (0.25s timer), not frozen.
2. **But v2's orbit oscillates.** The bearing-flip rule (`if Dot(Tangent,
   ToE) > 0: Tangent = -Tangent`) fires every time the enemy bearing crosses
   the orbit tangent — pos X jitters ±50uu around spawn, net orbit ZERO.
   Enemies still closed at their own speed; died 14.8s.
3. **Fix shipped: kiting v3 (134c188)** — PURE CCW orbit, no flip. Chord
   drift spirals inward ~450uu/60s: stays clear of center pillar (200uu)
   and pit (1700uu). pkg35 = first test → round-031.
4. **Showcase diagnostic CLOSED: white figure = the showcase statue.**
   shot_00 (showcase removed in this build): "No white or plain humanoid
   figure anywhere in frame. The old 2m rifle-like showcase statue is
   absent." Both visible figures COLORED (Bulwark palette = fixed Graytide).
   The 008→027 white-figure saga ends here: it was WRAITH07_SHOWCASE
   (2m, floating z=100, 2.5m from spawn) contaminating close frames. The
   six 3x megas remain the WRAITH-07 showcase.

## Environment note (LOOKS feed)

Floor reads "uniform very-light/white flat plane" — graybox BO_Floor is
untextured. The Plymouth texture haul (10 PBR sets on Main at
`ue_stage/plymouth_assets/`) is staged for the district pass: asphalt
roads, concrete, beach/sand = Truthfulness + Visual Craft axes.

## Lesson logged

- **UNC paths in tool args hang the disk-cleanup plugin** (see NOTES): the
  pre_tool_call hook `.exists()`-probes extracted path tokens; `//server/`
  tokens block on SMB timeouts (2-9 min), serializing ALL tools. Six hangs
  tonight, every one traced to a UNC probe. Rule: scp for node transfers;
  never UNC tokens in agent tool args.