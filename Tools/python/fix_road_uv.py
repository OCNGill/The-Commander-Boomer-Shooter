"""fix_road_uv.py — district ground UV repair (DISTRICT_FIX_SPEC_GUI_LANE.md steps 1+3).

UE 5.8 headless Python cannot connect expression-to-expression
(connect_material_expressions returns False for EVERY name combo —
stage2_fixup2.log). C++ lane: CommanderLevelFixLibrary wires the UV inputs
via direct FExpressionInput assignment; this driver supplies everything
Python CAN do headless (proven stage2 calls): enumeration, input-name
discovery, recompile, save, and before/after evidence.

Prime suspect being fixed (spec): the UV inputs of the BaseColor-feeding
TextureSamples are unconnected/degenerate -> single-texel flat read.
Tile scale raised 16 -> 64 per spec step 3 (crisp grain at gameplay
distance on the 4000uu span).

Run (5.8 engine, proven stage2 invocation):
  UnrealEditor-Cmd.exe <uproject> -run=pythonscript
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
SAMPLE_NAMES = ['TextureSample_2', 'TextureSample_3']   # spec: diff + rough samples
TILE_SCALE = 64.0


def L(m):
    unreal.log('[FIXROADUV] ' + str(m))


out = {'status': 'FAIL', 'steps': []}
try:
    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if mat is None:
        raise RuntimeError('load-fail %s' % MAT_PATH)
    mel = unreal.MaterialEditingLibrary

    # ---- 1. enumerate expressions, find the target samples (proven call)
    exprs_all = mel.get_material_expressions(mat)
    found = {}
    for e in exprs_all:
        try:
            n = e.get_name()
        except Exception:
            continue
        if n in SAMPLE_NAMES:
            found[n] = e
    out['steps'].append('expression scan: found %s' % sorted(found))
    missing = [n for n in SAMPLE_NAMES if n not in found]
    if missing:
        raise RuntimeError('samples missing: %s' % missing)

    # ---- 2. discover the samples' UV input NAME (proven mel call)
    uv_name = ''
    for n in SAMPLE_NAMES:
        try:
            inputs = mel.get_inputs_for_material_expression(found[n])
            names = []
            for i in inputs:
                try:
                    names.append(i.get_name())
                except Exception:
                    pass
            out['steps'].append('%s inputs: %s' % (n, names))
            for nm in names:
                if 'uv' in str(nm).lower():
                    uv_name = str(nm)
                    break
        except Exception as ex:
            out['steps'].append('%s input-list FAIL %r' % (n, ex))
        if uv_name:
            break
    if not uv_name:
        uv_name = 'UV'
        out['steps'].append('UV input name not discovered - defaulting to UV')
    out['uv_input_name'] = uv_name

    # ---- 3. C++ lane: describe BEFORE, wire, describe AFTER
    lib = unreal.CommanderLevelFixLibrary
    expr_list = [found[n] for n in SAMPLE_NAMES]
    out['before'] = lib.describe_uvs_of_expressions(expr_list, uv_name)
    L('BEFORE:\n' + out['before'])
    out['wire'] = lib.wire_uvs_into_expressions(expr_list, uv_name, TILE_SCALE)
    L('WIRE:\n' + out['wire'])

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

    # ---- 5. AFTER evidence (fresh read of the same objects)
    try:
        out['after'] = lib.describe_uvs_of_expressions(expr_list, uv_name)
    except Exception as ex:
        out['after'] = 're-describe FAIL %r' % (ex,)
    L('AFTER:\n' + str(out.get('after')))

    wired = out['wire'].count('WIRED')
    out['wired_count'] = wired
    out['status'] = 'OK' if (wired == len(SAMPLE_NAMES) and out.get('saved') is True) else 'PARTIAL'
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
