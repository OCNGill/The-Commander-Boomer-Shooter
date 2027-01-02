"""fix_road_uv.py v4 — district ground UV repair (DISTRICT_FIX_SPEC_GUI_LANE.md steps 1+3).

UE 5.8 headless Python cannot connect expression-to-expression
(connect_material_expressions returns False for EVERY name combo —
stage2_fixup2.log). C++ lane: CommanderLevelFixLibrary wires the sample
Coordinates inputs via direct FExpressionInput assignment; this driver
supplies everything Python CAN do headless.

Header-verified facts (MaterialExpressionTextureSample.h, UE 5.8 on Main):
  - the UV input member is `Coordinates` (line 35), NOT `UV`/`UVs`
  - mel.get_inputs_for_material_expression(mat, expr) returns the SOURCE
    expressions of connected inputs (evidence, not slot names)

Run-3 evidence (fix_road_uv.json): TextureSample_2/_3 Coordinates inputs
ARE connected (source: MaterialExpressionMultiply_0 — the existing 16x
chain), so the flat read is the degenerate/coarse branch of the spec.
This driver additionally records Constant_* values and Multiply_0's
sources so the record shows WHICH failure mode was live.

Idempotency: UVFix_* chain nodes created by earlier runs are re-found by
prefix and passed to the C++ wire call for reuse (no orphan accumulation).

Tile scale 16 -> 64 per spec step 3 (crisp grain at gameplay distance).

Run: UnrealEditor-Cmd.exe <uproject> -run=pythonscript
     -script=Tools/python/fix_road_uv.py -nullrhi -unattended -nosplash
     -NoSound -stdout -FullStdOutLogOutput
Report: Docs/generated/fix_road_uv.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'fix_road_uv.json')
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'
SAMPLE_TARGETS = ['TextureSample_2', 'TextureSample_3']  # suffix match
UV_MEMBER = 'Coordinates'   # header-verified member name (5.8)
TILE_SCALE = 64.0


def L(m):
    unreal.log('[FIXROADUV] ' + str(m))


out = {'status': 'FAIL', 'steps': []}
try:
    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if mat is None:
        raise RuntimeError('load-fail %s' % MAT_PATH)
    mel = unreal.MaterialEditingLibrary

    # ---- 1. enumerate expressions; find targets + reusable UVFix chain nodes
    exprs_all = mel.get_material_expressions(mat)
    out['expr_count'] = len(exprs_all)
    found = {}
    all_names = []
    uvfix = {'TexCoord': None, 'Multiply': None, 'Constant': None}
    constants = []
    for e in exprs_all:
        try:
            n = e.get_name()
        except Exception as ex:
            out['steps'].append('expr name ERR %r' % (ex,))
            continue
        all_names.append(n)
        for key in SAMPLE_TARGETS:
            if n.endswith(key) and key not in found:
                found[key] = e
        if n.startswith('UVFix_TexCoord'):
            uvfix['TexCoord'] = uvfix['TexCoord'] or e
        elif n.startswith('UVFix_Multiply'):
            uvfix['Multiply'] = uvfix['Multiply'] or e
        elif n.startswith('UVFix_Const'):
            uvfix['Constant'] = uvfix['Constant'] or e
        elif 'Constant' in n:
            constants.append(e)
    out['steps'].append('scan: %d exprs, targets: %s, uvfix reuse: %s' % (
        len(all_names), sorted(found), {k: (v is not None) for k, v in uvfix.items()}))
    missing = [k for k in SAMPLE_TARGETS if k not in found]
    if missing:
        raise RuntimeError('samples missing: %s (names seen: %s)' % (missing, all_names[:30]))

    # ---- 2. evidence: existing chain state (sources + constant values)
    for key in SAMPLE_TARGETS:
        try:
            inputs = mel.get_inputs_for_material_expression(mat, found[key])
            names = []
            for i in inputs:
                try:
                    names.append(i.get_name())
                except Exception:
                    pass
            out['steps'].append('%s %s sources: %s' % (key, UV_MEMBER, names))
        except Exception as ex:
            out['steps'].append('%s input-list FAIL %r' % (key, ex))
    for c in constants:
        for prop in ('Constant', 'constant'):
            try:
                val = c.get_editor_property(prop)
                out['steps'].append('constant %s.%s = %s' % (c.get_name(), prop, val))
                break
            except Exception:
                continue

    # ---- 3. C++ lane: self-discovered functions, describe/wire/describe
    lib = unreal.CommanderLevelFixLibrary
    lib_attrs = [a for a in dir(lib) if not a.startswith('_')]
    desc_fn = wire_fn = None
    for a in lib_attrs:
        al = a.lower()
        if desc_fn is None and 'describ' in al and 'express' in al:
            desc_fn = getattr(lib, a)
            out['desc_fn'] = a
        if wire_fn is None and 'wire' in al and 'express' in al:
            wire_fn = getattr(lib, a)
            out['wire_fn'] = a
    if desc_fn is None or wire_fn is None:
        raise RuntimeError('C++ describe/wire not found; dir(lib)=%s' % lib_attrs)

    expr_list = [found[k] for k in SAMPLE_TARGETS]
    out['before'] = desc_fn(expr_list, UV_MEMBER)
    L('BEFORE:\n' + str(out['before']))
    out['wire'] = wire_fn(expr_list, UV_MEMBER, TILE_SCALE,
                          uvfix['TexCoord'], uvfix['Multiply'], uvfix['Constant'])
    L('WIRE:\n' + str(out['wire']))

    # ---- 4. recompile + save (proven stage2 calls)
    try:
        mel.recompile_material(mat)
        out['recompile'] = True
    except Exception as ex:
        out['recompile'] = 'fail:%r' % (ex,)
    try:
        mat.modify()
    except Exception:
        pass
    try:
        unreal.EditorAssetLibrary.save_asset(MAT_PATH, only_if_is_dirty=False)
        out['saved'] = True
    except Exception as ex:
        out['saved'] = 'fail:%r' % (ex,)

    # ---- 5. AFTER evidence
    try:
        out['after'] = desc_fn(expr_list, UV_MEMBER)
    except Exception as ex:
        out['after'] = 're-describe FAIL %r' % (ex,)
    L('AFTER:\n' + str(out.get('after')))

    wired = str(out['wire']).count('WIRED')
    out['wired_count'] = wired
    out['status'] = 'OK' if (wired == len(SAMPLE_TARGETS) and out.get('saved') is True) else 'PARTIAL'
except Exception as e:
    out['fatal'] = repr(e)
    L('FATAL %r' % (e,))
    L(traceback.format_exc())

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    L('report: %s' % REPORT)
except Exception as e:
    L('report write failed: %r' % (e,))
L('FIXROADUV_DONE status=%s' % out.get('status'))
