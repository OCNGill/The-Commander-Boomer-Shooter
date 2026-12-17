# UE 5.8 Python API Cheat Sheet — The Commander Boomer Shooter

**Purpose:** the "engine guide" that steers future sessions/subagents (research
finding: docs steer model output like a model update). Every entry is a
battle-scar verified fact from this repo's night lanes, not theory.

**Run pattern:** `UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script=<abs path> -nullrhi -unattended -nosplash -NoSound -stdout -FullStdOutLogOutput -abslog=<abs log>` — ONE editor instance per project at a time; check `tasklist | findstr UnrealEditor` first.

---

## DEAD / NON-EXISTENT (calling these raises AttributeError)

| DEAD | LIVE replacement | Scar |
|---|---|---|
| `spawn_actor_from_object(...)` | `spawn_actor_from_class(StaticMeshActor, ...)` + `comp.set_static_mesh(mesh)` | Returns NULL for every input — silent total build failure |
| `actor.set_actor_scale_3d(v)` | `actor.set_actor_scale3d(v)` | v5 "megas" saved at scale 1.0 because the dead name was caught+logged and the report still claimed 3.0 |
| `comp.get_static_mesh()` | `comp.get_editor_property('static_mesh')` | Density-import readback |
| `actor.mark_package_dirty()` | nothing — `set_static_mesh` / level save dirties it | Not an actor method in 5.8 |
| `World.get_levels()` / `World.get_current_level()` | `EditorActorSubsystem.get_all_level_actors()` or `EditorLevelLibrary.get_all_level_actors()` | Entity-dump strategies C/D |
| `mesh.get_num_triangles` with no arg | `mesh.get_num_triangles(0)` (LOD index) | — |

## READ-ONLY / QUIRK

- `BoxSphereBounds.box_extent` — HALF extent; multiply ×2 for full size.
- `fog_density` — read-only on the volume.
- `UnrealEditor-Cmd` often exits 1 BENIGNLY on success — trust log markers (`*_DONE status=...`), never the exit code.
- `save_asset(path, only_if_is_dirty=False)` — forced save; struct mutations do NOT dirty an asset.
- `.bat` files MUST be true CRLF; `.sh` true LF.
- SSH `cmd /c` chains: no unix pipes (`head`/`tail` → "not recognized") — use `findstr`. Nested quotes in `git commit -m "..."` get mangled by the sshd wrapper — use `git commit -F <msgfile>` via a .bat.

## MATERIAL ASSIGNMENT — THE PERSISTENCE LAW (learned twice)

`set_editor_property('material_interface', target)` on entries of the
`static_materials` struct array, followed by writeback of the array, is a
**NO-OP ON DISK**. The only proven persistent path:

1. Load every target asset FIRST into a list (`resolved`).
2. `mesh.set_material(i, resolved[i])` per slot index.
3. `mesh.modify()` + `save_asset(..., only_if_is_dirty=False)`.
4. **Verify with a FRESH-PROCESS probe** — same-session `load_asset` after
   save is cache-stale and lies (graytide run-1 "verified" a fix that never
   hit disk; the fresh probe read the old names back).

Slot read: `mesh.get_editor_property('static_materials')` → entry →
`get_editor_property('material_interface')` → `get_name()` / `get_path_name()`.

MIC tint forensics are UNRELIABLE: parameter array attrs (`parameter_name`)
are unreadable via python; `get_vector_parameter_value(name)` needs exact
names you cannot enumerate. When a material renders white in a package but
reads healthy in the editor, DO NOT chase tints — swap the mesh's slots onto
a material set with proven in-package render (readback: packaged shot).

**MIC param-setter False return = ENGINE BUG, not a lock (source-verified,
enemy-pop round-041):** `SetMaterialInstanceVectorParameterValue` (UE 5.8
`MaterialEditingLibrary.cpp:1573-1582`) does `bool bResult=false;
SetVectorParameterValueEditorOnly(...); return bResult;` — `bResult` is NEVER
set true, so the False return is unconditional. The writes DO happen and persist
(a fresh getter reads them back), BUT per-instance overrides on
GlobalParameter-associated params are not render-reliable: the persisted
overrides still rendered charcoal in packaged rounds (040/041). The reliable
enemy-coloring path is the graph-bake: a fresh Material with the color baked
in (VectorParameter `BaseColor`->MP_BASE_COLOR, HDR EmissiveColor->MP_EMISSIVE_COLOR)
+ mesh-slot reassign + `set_material`/`modify()`/forced save + fresh-process
verify. DO NOT fight the MIC setter. (`MP_EMISSIVE_STRENGTH` does not exist in
the 5.8 MaterialProperty enum; HDR emissive colors 1.6-2.2 glow on their own.)

## SPAWN / LEVEL SCRIPT PATTERNS (proven)

- Read actors: `unreal.EditorLevelLibrary.get_all_level_actors()`; label via `a.get_actor_label()`.
- Component: `a.get_component_by_class(unreal.StaticMeshComponent)` (fallback `a.static_mesh_component`).
- Load map: `EditorLevelLibrary.load_level(path)`; save: `save_current_level()`.
- Scale readback: `a.get_actor_scale3d()` → `.x/.y/.z` (floats; round before compare).
- Destroy: `unreal.EditorLevelLibrary.destroy_actor(a)`.
- Reports: write JSON to `Docs/generated/` with a `status` gate (OK/PARTIAL/FAIL) computed from READBACK, never from call success.

## C++ movement scars (rounds 028-033)

| Call | Verdict | Ground truth |
|---|---|---|
| `APawn::AddMovementInput(dir, scale)` | ≡ AddInputVector | `Pawn.cpp:820`: pure passthrough to `MovementComponent->AddInputVector` — NOT a separate path |
| `MC->AddInputVector` on a TIMER (0.25s/0.05s) | CRAWL ~7uu/s | `PerformMovement` CONSUMES `PendingInputVector` EVERY frame — burst input decays between ticks; braking finishes it |
| `MC->AddInputVector` EVERY FRAME (Tick/PlayerTick) | FULL SPEED ✅ | the enemy chase pattern; enemies move 300-450uu/s this way |
| Bearing-flip orbit tangent | OSCILLATES | flip fires whenever enemy bearing crosses tangent — bot jitters ±50uu, net orbit zero (round-030) |
| Pure CCW orbit, every frame | WORKS ✅ | kiting v5 (PlayerTick, gated on bBotPlaytest); chord drift spirals inward ~450uu/60s |

**Rule: movement input must be added EVERY FRAME** — any timer-burst pattern
crawls. Human WASD is unaffected by bot code (flag-gated).

## C++ LIGHT / COMPONENT API scars (round-042, practical lights)

| Call | Verdict | Ground truth |
|---|---|---|
| `APointLight::GetLightComponent()` | returns the **BASE** `ULightComponent*` | NOT `UPointLightComponent*` — binding it to a derived pointer = C2440. |
| `SetAttenuationRadius` | lives on **`ULocalLightComponent`** | NOT on base `ULightComponent` (C2039). Hierarchy: `ULightComponent` → `ULocalLightComponent` (attenuation radius + setter) → `UPointLightComponent`. |
| practical-light bind pattern | `Cast<ULocalLightComponent>(PL->GetLightComponent())` | then SetMobility / SetAttenuationRadius / SetIntensity / SetLightColor all resolve (the latter three inherited from `ULightComponent`). |
| `UDirectionalLightComponent::SetSourceAngle` | **does NOT exist in 5.8** | C2039 — dropped the shadow-softening line (round-041, d073380). No such-named softening API. |
| `FActorSpawnParameters` + `World.SpawnActor<T>` | proven for runtime practicals | `Params.Name = FName(Tag)` for idempotent re-spawn guards (`FindByName(World, Tag)` skip-if-exists). |

## Material + hitscan scars (rounds 033-034)

| Law | Ground truth |
|---|---|
| **A MIC parameter is only real if the PARENT graph consumes it** | XCOM_Armor_Plate is TINT-ONLY (uasset FName scan: `DiffuseColorMap => -1`) — MIC texture overrides on it are ORPHANED (render flat white tint). Verify with a uasset string scan before trusting any parameter set. |
| The project's textured bases = `M_MAT_*` | M_MAT_road/wall_0/wall_1/wall_2/ground/park/roof — hardcoded texture-sample graphs wired to full PBR trios on disk (T_asphalt_03, T_patterned_brick_wall_03, T_plastered_wall_05, T_wood_planks, T_roof_tiles, T_grass_ground). Use these as material sources; don't fight orphaned MICs. |
| Unreferenced assets are NOT cooked | "SkipOnlyEditorOnly … unsolicited packages will not be cooked unless referenced" — a material swap must create the reference chain (map → mesh → material → texture) or the cook skips it. |
| Statues in the orbit band eat hitscan | Six 3x WRAITH07 megas (Z=100, ring around spawn) blocked 92% of the bot's rays (impacts at Z=100.00). Moved outside the walls (radius 2900, Z=0). **Keep showcase geometry OUT of play space.** |
| FireOnce traces CAMERA forward | `CommanderCamera->GetForwardVector()`, camera `bUsePawnControlRotation=true` → camera follows full 3D control rotation. Trace Start = camera component location. |
| Impact forensics beat guesswork | Log every `Fire: hit <actor> at <pos>`; cluster impacts by Z + radius to identify the blocking surface; identify actors by screenshot when internal names (StaticMeshActor_NN) don't match labels. |
| python Vector accessor = `.x` lowercase | `loc.X` raises AttributeError → swallowed probes report `<no-pos>` and look like actor corruption. It was the probe. |
| **`MaterialExpressionTextureObject` is NOT a texture sampler** | It's an object-reference node with NO color output. Building a base-color graph with it → `connect_material_property(..., MP_BASE_COLOR)` fails silently → unconnected BaseColor → **shader compile fails at cook → "Default Material will be used in game" → flat gray render**. Use `MaterialExpressionTextureSample` (has RGB/A outputs) and connect 'RGB' → MP_BASE_COLOR / MP_ROUGHNESS. This was the gray district since the plan era (import_fleet_assets.py:262). |
| Cook-fail fallback is SILENT in-package | A material that fails shader compile at cook still lands in the AssetRegistry (cooked as fallback) — registry presence ≠ working material. The game renders DefaultMaterial (gray) and the only clue is the cook log's "Default Material will be used in game". |
| `SetActorLocation` 5.8 signature | `(FVector, bool bSweep, FHitResult* OutHit, ETeleportType Teleport)` — arg 3 is a POINTER, arg 4 is the ENUM. `(loc, false, true)` = C2664. Teleport: `(loc, false, nullptr, ETeleportType::TeleportPhysics)`. |
| **Void enemies lock the aim forever** | An enemy that falls out of the world stays "alive" at -284,684uu; nearest-live-enemy aim locks onto it, dot=1.000 at the void, and 92% of rays hit the floor at the bot's feet (round-036). Fix: Z-clamp (>-300uu → teleport home) + aim skip (<-200uu). |

## BOT PLAYTEST LOOP (the night lane)

1. `Tools/ue/package_and_smoke_win64.bat` (build→cook→stage→package→smoke×2; `RESULT: PASS` / `PASS_BUT_MISSES_REMAIN` / `FAIL`; FATAL guards exit 5 with `_build.log`).
2. `Tools/ue/bot_playtest.ps1 -Seconds N -TimeoutSec M` → `_bot_run.log` (scp back as `round_NNN_log.txt`).
3. `Tools/ue/retrieve_shots.ps1 -SinceMinutes N` → lists `Saved/Screenshots/Windows/HighresScreenshot*.png`; scp into `CommandCenter/outputs/nightshift/round_NNN_shots/`.
4. Parse `BOT SUMMARY: elapsed= shots= hits= kills= wave= health= won= lost=` + `SpawnEnemyAt ... type=N` + `Enemy death ... type=N` lines — the type timeline reconstructs WHAT was on screen in each shot (this is how the round-025 Graytide-white figure was proven).
5. Ebert zero-trust gate: `Agents/Ebert/designs/zero_trust_likert_rubric.md` — ≥6.2 weighted, no rounding, ≥5 screenshots + console audit; Blender renders are inadmissible for the gate (in-engine frames only).

## MATERIAL IDENTITY MAP (what renders colored in-package, proven)

- WRAITH07 (Mesh + Density): BESTIARY_Bulwark_{CHITIN, PLATE, PLATE_DARK, PLATE_OXBLOOD, ACCENT_EMISSIVE} + MAT_backpack_yellow — round-024/025 shots.
- Enemies — proven COLORED in-package: Drifter (teal), Harrower (tan), WRAITH07 via Bulwark MICs. **Graytide was WHITE in-package** despite healthy editor MICs → swapped to Bulwark set, CONFIRMED colored round-026. **Ratline was ALSO white** (round-026 zoom: snout+ribs+pistol signature) → swapped to Harrower MIC set 1:1 (round-027 confirmation pending). Bulwark enemy = own MICs (same assets Graytide proves colored).
- White-set pattern: {Graytide, Ratline} white, {Drifter, Harrower} colored — same rebind origin, cook-side tint break; MIC vector values unreadable via python, so the proven workaround is swapping onto colored MIC sets, not tint archaeology.
- Player body: `/Engine/BasicShapes/Cylinder` = WHITE — hidden (SetVisibility false) since pkg29.
- `/Engine/BasicShapes/*` default = white blowout under map lighting — never ship visible BasicShapes geometry.
- Junk slots on imported meshes happen (density mesh carried MAT_ground + WorldGridMaterial) — probe slots after every import.

## FIGURE IDENTIFICATION PROTOCOL (round-025/026 scars)

- **Corpses persist** ("Corpse v1: stop moving, drop collision, tip over") —
  a standing white figure can be a CORPSE killed seconds ago. Kill-timeline
  reconstruction must account for corpses, not just living counts (round-025
  misattributed the white figure to the live Graytide; it was the standing
  Ratline corpse).
- **Zoom + geometry signatures beat timeline-only inference**: Ratline =
  boxy skull + SNOUT + rib plates + rod/sphere-knob pistol; Graytide = round
  cranium + crown emissive + slender limbs; Bulwark = rifle (body+barrel+
  coil sphere); Drifter = legless manta + cyan core; Harrower = insectoid +
  scythes. Crop the figure at full res and match signatures.

## MOVEMENT + EVIDENCE TIMING (round-028 scars)

- **`APawn::AddMovementInput` is a NO-OP in this build** — controller routing
  is documented-broken in the enemy chase code ("AddInputVector is
  unambiguous; the controller routing is not") and empirically confirmed:
  kiting v1 compiled, fired, moved nothing (distance profiles identical to
  baseline). Drive `GetCharacterMovement()->AddInputVector(dir, scale)`
  instead — the enemy-proven path. This also means the ORIGINAL bot strafe
  was a no-op every round it existed.
- **Bot orbit kiting**: pure retreat pins the bot against the wall it spawns
  near (spawn is 5m from the south wall). Orbit tangentially around arena
  center, biased away from the nearest enemy's bearing; bot speed 600 > max
  enemy 450 => chasers never connect. WIN state = orbit + sustained fire.
- **RETRIEVE SHOTS IMMEDIATELY AFTER A BOT ROUND** — `package_and_smoke`
  restages `TheCommander_Pkg\Win64` and WIPES `Saved\Screenshots`. Round-028
  lost 3 fired markers to a package started 5 min after the round. Sequence:
  bot round → retrieve shots → parse → THEN package.