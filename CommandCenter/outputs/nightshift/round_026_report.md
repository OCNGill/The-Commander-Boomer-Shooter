# NIGHTSHIFT ROUND 026 REPORT

- When: 2026-12-17T04:45 (pkg30 — Graytide fix cooked in)
- Raw log: `round_026_log.txt` · 3 screenshots (bot died before the 4th marker)

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 14.5s |
| Shots / Hits / Kills | 43 / 35 / 8 |
| Waves spawned | 1:3 (type0 x2, type1), 2:5 (type0, type1 x2, type2, type4) |
| Player | health 0, lost |
| Log errors | 0 |

Note: 3 wave-2 deaths logged `killer=None` simultaneously — wave-transition
cleanup or environmental, not bot kills; kills total still reconciles to 8.

## VERDICT — GRAYTAIDE FIX CONFIRMED; RATLINE EXPOSED AS THE SECOND WHITE

1. **Graytide renders COLORED in the package ✅** — shot_01's type-0 target
   at 1.5m: "dark olive/forest-green and brownish-gray chitin plating, red/
   oxblood block on upper back/shoulder, yellow trim, yellow-green emissive
   antenna tips + glowing blade." The Bulwark-MIC swap held through
   package+cook. shot_00's two foreground figures (wave-1 Graytides) read
   colored; NO white figures in that frame.
2. **Ratline is ALSO white ❌ — and round-025's white figure was IT, not
   Graytide.** Zoom-identified (round_026 shot_01 left foreground): boxy
   skull with SNOUT, stacked RIB plates on the back, rod+sphere-knob pistol,
   yellow accent at top = Ratline geometry signature, unmistakable. It was
   the corpse of type-1 ...371 (killed 3.7s pre-shot — corpses persist
   standing-ish). Round-025's "white figure = Graytide (only type-0 alive)"
   inference tracked the LIVE enemy but missed the standing Ratline corpse
   in frame. The zoom's geometry signatures (snout/ribs/pistol) corrected
   the record: the white set was {Graytide, Ratline}; Drifter (teal) and
   Harrower (tan) render colored (round-025 shot_02).
3. HUD de-wave holds ("HOSTILES 3 KILLS 0" / "HOSTILES … KILLS 2"). No
   player-body dome. Arena mechas colored.

## Fix applied (fix_ratline_materials.py, fresh-process verified)

Ratline's 5 slots (PLATE/CHITIN/PLATE_DARK/CHITIN_BONE/ACCENT_EMISSIVE)
re-pointed 1:1 onto the PROVEN COLORED Harrower MIC set (identical slot
names; Harrower's tan-chitin renders confirmed round-025 shot_02). Same
persistence pattern as graytide-v2 (resolved targets + set_material + forced
save); fresh probe reads Harrower paths off disk. Identity cost: Ratline
wears Harrower's tan palette — distinct from Graytide's Bulwark olive/
oxblood. Proper per-creature tints = follow-up job (cook-side root cause
still unproven; MIC vector values unreadable via python).

Predicted post-fix roster: Graytide=Bulwark olive/oxblood, Ratline=Harrower
tan/chitin, Drifter=teal, Harrower=tan, Bulwark=own MICs (same assets
Graytide now proves colored). Zero white enemies expected in round-027.

## Lesson logged (NOTES)

- Corpse persistence fooled identification twice: a standing white figure was
  a CORPSE, not a live enemy. Kill-timeline reconstruction must account for
  corpses, not just living counts.
- Vision GEOMETRY signatures (snout+ribs+pistol = Ratline; round cranium =
  Graytide) beat timeline-only inference. Zoom + signature-match is the
  identification protocol for figures in frames.

## Next

pkg31 (Ratline fix) -> bot31 -> round-027 -> confirm zero white figures ->
Ebert formal score dispatch.