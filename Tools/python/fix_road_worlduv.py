"""fix_road_worlduv.py — world-aligned UV tiling for district floors (Branch A).

Root-cause lane: M_MAT_road renders FLAT in frames despite the verified graph
+ real T_ROAD_01 texture — prime suspect: Cube_PlyFloor UV0 missing/degenerate
(probe lane: probe_floor_meshuv*.json). This fix bypasses mesh UVs entirely:
WorldPosition -> ComponentMask(R,G) -> Multiply(Const2Vector 0.016 = 64 tiles
per 4000uu span) -> sample Coordinates.

Discovery note: UHT mangles WireWorldAlignedUVs to a name containing 'wire'
and 'world' but NOT 'express' — do not filter candidates on 'express'.

Reuse: nodes named UVWorldFix_* are passed back into the call so re-runs
rewire in place instead of stacking duplicates.

Report: Docs/generated/fix_road_worlduv.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'fix_road_worlduv.json')
MAP_PATH = '/Game/Maps/M_Blockout01'
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'
UV_INPUT_CANDIDATES = ('Coordinates', 'UV')
SCALE = 0.004  # 2.5m tiles (1 per 250uu): Ebert round-3 found no tile seams at
               # 0.016 (64 tiles/4000uu) — bigger tiles make the tiling signature
               # unmistakable: seams visible = path proven; still seam-less = the
               # rendered ground is NOT sampling this chain (cook-side lane).

out = {'steps': []}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    out['steps'].append('map loaded')

    material = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if material is None:
        out['steps'].append('ERROR: material not found')
    else:
        out['steps'].append('material loaded: %s' % MAT_PATH)
        mel = unreal.MaterialEditingLibrary
        expressions = mel.get_material_expressions(material)
        samples = [e for e in expressions if 'TextureSample' in type(e).__name__]
        out['samples_found'] = len(samples)
        lib = unreal.CommanderLevelFixLibrary
        lib_attrs = dir(lib)

        wire_cands = [a for a in lib_attrs if 'wire' in a.lower()]
        wire_name = next((a for a in wire_cands if 'world' in a.lower()), None)
        if wire_name is None:
            out['steps'].append('ERROR: wire-world function not found; candidates=%r' % (wire_cands,))
        else:
            desc_name = next((a for a in lib_attrs if 'describ' in a.lower()), None)
            before = None
            if desc_name is not None:
                try:
                    before = getattr(lib, desc_name)(list(samples), 'Coordinates')
                except Exception as e:
                    before = 'DESC-ERR %r' % (str(e)[:80],)
            out['before'] = before
            out['steps'].append('wire fn: %s' % wire_name)

            # Reuse prior-run chain nodes if present (idempotent re-runs)
            def find_expr(prefix):
                for e in expressions:
                    try:
                        if e.get_name().startswith(prefix):
                            return e
                    except Exception:
                        pass
                return None

            # Reuse prior-run chain nodes — TWO lookup paths:
            #  1. get_material_expressions (misses NewObject'd inner nodes)
            #  2. unreal.load_asset on the EXACT subobject path the engine's
            #     own rename-collision appError printed:
            #     /Game/Plymouth/Materials/M_MAT_road.M_MAT_road:UVWorldFix_Pos
            # (C++-side StaticObjectId reuse is unreachable in this module —
            # C3861 despite the header-verified include; pivot to the proven
            # Python surface.)
            def find_expr(prefix):
                for e in expressions:
                    try:
                        if e.get_name().startswith(prefix):
                            return e
                    except Exception:
                        pass
                return None

            def load_inner(name, class_name):
                try:
                    obj = unreal.load_asset(MAT_PATH + '.M_MAT_road:' + name)
                except Exception:
                    return None
                if obj is None:
                    return None
                try:
                    if obj.get_class().get_name() != class_name:
                        return None
                except Exception:
                    return None
                return obj

            wp = find_expr('UVWorldFix_Pos') or load_inner('UVWorldFix_Pos', 'MaterialExpressionWorldPosition')
            mask = find_expr('UVWorldFix_Mask') or load_inner('UVWorldFix_Mask', 'MaterialExpressionComponentMask')
            mul = find_expr('UVWorldFix_Mul') or load_inner('UVWorldFix_Mul', 'MaterialExpressionMultiply')
            const = find_expr('UVWorldFix_Const') or load_inner('UVWorldFix_Const', 'MaterialExpressionConstant2Vector')
            out['reuse'] = {'pos': bool(wp), 'mask': bool(mask), 'mul': bool(mul), 'const': bool(const)}

            missing = [k for k, v in out['reuse'].items() if not v]
            if missing:
                # Refuse the wire call: C++ create+rename onto an existing name
                # is a FATAL appError (Obj.cpp:383). Report, never crash.
                out['fatal'] = 'reuse nodes missing %r — wire call skipped (rename-collision guard)' % (missing,)
                out['steps'].append('GUARD: missing %r — skipping wire call' % (missing,))
            else:
                diag = getattr(lib, wire_name)(list(samples), 'Coordinates', SCALE, wp, mask, mul, const)
                out['diag'] = diag
                out['steps'].append('wire diag:\n%s' % diag)

                after = None
                if desc_name is not None:
                    try:
                        after = getattr(lib, desc_name)(list(samples), 'Coordinates')
                    except Exception as e:
                        after = 'DESC-ERR %r' % (str(e)[:80],)
                out['after'] = after

                if 'WIRED' not in diag:
                    out['verdict'] = 'NOT-WIRED'
                    out['steps'].append('verdict: NOT-WIRED — not saving')
                else:
                    save_ok = unreal.EditorAssetLibrary.save_asset(MAT_PATH, only_if_is_dirty=False)
                    out['steps'].append('save_asset: %r' % (save_ok,))
                    # NOTE: no post_edit_change — Material has no such Python
                    # attribute (AttributeError observed 2027-01-02); save_asset
                    # is the proven persist step, recomp happens at cook.
                    out['verdict'] = 'SAVED' if save_ok else 'SAVE-FAILED'
                    out['steps'].append('verdict: %s' % out['verdict'])
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[ROADWORLDUV] verdict=%s steps=%d' % (out.get('verdict'), len(out.get('steps', []))))
except Exception as e:
    unreal.log('[ROADWORLDUV] report write failed: %r' % (e,))
unreal.log('[ROADWORLDUV_DONE]')
