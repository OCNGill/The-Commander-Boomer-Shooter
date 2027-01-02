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
SCALE = 0.004  # TEXTURE-SWAP TEST (post-registration fleece follow-up): 2.5m tiles.
               # The property-feed probe proved BaseColor <- Sample_2 and
               # Roughness <- Sample_3 (the wired lane). The 0.0 fleece was
               # AMBIGUOUS (2/7 flat crops + color shift = maybe active; the
               # rest object-contaminated). Unambiguous test: swap the feed
               # samples to CONCRETE (gray, unmistakable vs off-white) at a
               # visible tile scale — gray 2.5m tiles = chain ACTIVE;
               # off-white streaks = inert (deeper cook lane).
SWAP_TEXTURES = [
    '/Game/Plymouth/Materials/T_patterned_brick_wall_03_diff',
    '/Game/Plymouth/Textures/T_PLY_brick_wall_02_diff',
]
SWAP_SAMPLES = ('MaterialExpressionTextureSample_2', 'MaterialExpressionTextureSample_3')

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

            # Round-045 pivot: chain nodes are created through the ENGINE's own
            # registration path (mel.create_material_expression) so the graph
            # model AND the cook see them. C++ NewObject'd nodes were unregistered
            # subobjects — invisible to mel.get_material_expressions, cooked as
            # nothing (the round-045 root cause: raw pointers persisted, the
            # collection never knew the nodes, every package rendered degenerate).
            # Reuse by UVWorldFixB_* prefix on re-runs. The B-branch avoids the
            # orphaned UVWorldFix_* subobjects from the C++-creation era —
            # renaming onto an existing name is the Obj.cpp:383 FATAL.
            def find_expr(prefix):
                for e in mel.get_material_expressions(material):
                    try:
                        if e.get_name().startswith(prefix):
                            return e
                    except Exception:
                        pass
                return None

            def create_or_reuse(prefix, expr_class, x, y):
                node = find_expr(prefix)
                if node is not None:
                    return node, 'reused'
                node = mel.create_material_expression(material, expr_class, x, y)
                if node is None:
                    return None, 'create-FAILED'
                try:
                    node.rename(prefix)
                    return node, 'created+renamed'
                except Exception as e:
                    return node, 'created(auto=%s; rename-fail:%s)' % (node.get_name(), str(e)[:50])

            wp, wp_how = create_or_reuse('UVWorldFixB_Pos', unreal.MaterialExpressionWorldPosition, -600, 0)
            mask, mask_how = create_or_reuse('UVWorldFixB_Mask', unreal.MaterialExpressionComponentMask, -400, 0)
            mul, mul_how = create_or_reuse('UVWorldFixB_Mul', unreal.MaterialExpressionMultiply, -200, 0)
            const, const_how = create_or_reuse('UVWorldFixB_Const', unreal.MaterialExpressionConstant2Vector, -200, -150)
            out['nodes'] = {'pos': wp_how, 'mask': mask_how, 'mul': mul_how, 'const': const_how}
            out['steps'].append('node acquisition: %r' % (out['nodes'],))
            diag = getattr(lib, wire_name)(list(samples), 'Coordinates', SCALE, wp, mask, mul, const)
            out['diag'] = diag
            out['steps'].append('wire diag:\n%s' % diag)

            # Texture-swap test: point the BaseColor/Roughness feed samples at a
            # visually unmistakable texture (concrete gray vs asphalt tan).
            if SWAP_TEXTURES:
                tex = None
                tex_path = None
                for cand in SWAP_TEXTURES:
                    tex = unreal.EditorAssetLibrary.load_asset(cand)
                    if tex is not None:
                        tex_path = cand
                        break
                swapped = []
                if tex is None:
                    out['steps'].append('swap: ALL texture loads FAILED %r' % (SWAP_TEXTURES,))
                for e in samples:
                    try:
                        if e.get_name() in SWAP_SAMPLES:
                            e.set_editor_property('texture', tex)
                            swapped.append(e.get_name())
                    except Exception as ex:
                        out['steps'].append('swap err %s: %s' % (e.get_name(), str(ex)[:80]))
                out['steps'].append('texture swap: %r -> %s' % (swapped, tex_path))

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
