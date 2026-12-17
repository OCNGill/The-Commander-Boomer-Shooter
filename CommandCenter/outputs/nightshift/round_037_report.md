# NIGHTSHIFT ROUND 037 REPORT (bot41 / pkg41b — 🏆 FIRST WIN IN GAME HISTORY)

- When: 2026-12-17T12:58-13:00 UTC · Log: `round_037_log.txt` · 8 shots: `round_037_shots/`

## THE HEADLINE

```
BOT SUMMARY: elapsed=39.2 shots=126 hits=115 kills=15 wave=3 health=70 won=1 lost=0
```

**won=1 — the win condition, never once exercised in rounds 001-036, FIRED.**
Full clear (3+5+7=15 kills) in 39.2 seconds at a **91.3% hit rate** (was 7.9%).

## HOW THE FIX LANDED

| Round | Hit rate | Why |
|---|---|---|
| 024-027 | 79-82% | stationary bot, no fallen enemies yet |
| 033-036 | 7.9-9.1% | void enemy: an enemy fell out of the world at -284,684uu, stayed "alive", aim locked onto the void, 92% of rays hit the floor at the bot's feet; wave never cleared |
| **037** | **91.3%** | Z-clamp (>-300uu → teleport home) + aim skip (<-200uu): enemies stay in the fight |

- Clamp fired **3 times** mid-run ("fell out of the world - clamped back") —
  enemies DO still fall (root cause = follow-up lane: thin-plane floor? wall
  pass-through? knockback?), but they come back and die. The game is winnable.
- AIM DIAG confirmed the aim was never broken (dot>0.9 on all 292 samples in
  round 036) — the trace fix rode control rotation correctly.

## THE SECOND FIND — THE GRAY DISTRICT ROOT CAUSE

The district rendered flat gray in EVERY package. Forensics this round:
- Editor probe: actor→dup→M_MAT_* chain 100% correct, zero overrides.
- Cook registry: M_MAT_road/wall_0/wall_1 + T_asphalt/brick/plaster all COOKED.
- **`fix_materials_mic.py:4` (pkg16 era): "M_MAT_* graphs built via
  create_material_expression FAILED shader compile at cook (Default Material
  will be used in game) -> white render."**
- **`import_fleet_assets.py:262`: the graphs were built with
  `MaterialExpressionTextureObject` (object-reference node — NO color output)
  instead of `MaterialExpressionTextureSample` (sampler — has RGB). The
  BaseColor connect failed silently → unconnected → shader compile fail →
  DefaultMaterial gray.**

**Fix shipped: `rebuild_mat_district.py` — in-place rebuild of all 7 M_MAT_*
with proper TextureSample nodes (diff→MP_BASE_COLOR 'RGB', rough→
MP_ROUGHNESS 'RGB'), recompiled + saved. Report: 7/7 OK** (road/wall_0/wall_1/
wall_2/ground/park/roof). In-place keeps every dup reference valid. Normal
skipped (5.8 python exposes no NormalMap class — diff+rough carry the look).
Tiling: UVs are 0-1 per mesh → each texture tiles once (asphalt across 40m =
fine grain, reads fine; brick = large-scale pattern — phase 2 UV-tile graph
if Ebert flags scale).

## NEXT

pkg42 (rebuilt materials) → round-038: **FIRST TEXTURED DISTRICT RENDER.**
Then Ebert zero-trust scoring on the textured district + win evidence.