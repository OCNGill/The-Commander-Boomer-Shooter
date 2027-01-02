"""fix_road_uv.py — district ground UV repair (DISTRICT_FIX_SPEC_GUI_LANE.md steps 1+3).

UE 5.8 headless Python cannot connect expression-to-expression
(connect_material_expressions returns False for EVERY name combo —
stage2_fixup2.log). C++ lane: CommanderLevelFixLibrary wires the UV inputs
via direct FExpressionInput assignment; this driver supplies everything
Python CAN do headless (proven stage2 calls): enumeration, input-name
discovery, recompile, save, and before/after evidence.

Names/evidence basis: Docs/generated/mat_graph_dump2.json + fix_road_uv_diag
run 2027-01-02 — M_MAT_road carries 20 expressions; the BaseColor-feeding
district samples are MaterialExpressionTextureSample_2 (T_dist_asphalt_03_diff)
and MaterialExpressionTextureSample_3 (T_dist_asphalt_03_rough); _4.._7 are
duplicate residue. mel.get_inputs_for_material_expression takes
(material, expression) — TWO args.

C++ function discovery: UHT's Python name mangling for acronym runs is not
guessed — dir(CommanderLevelFixLibrary) is dumped to the report and the
describe/wire functions are selected by substring evidence.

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
SAMPLE_TARGETS = ['TextureSample_2', 'TextureSample_3']  # suffix match
TILE_SCALE = 64.0


def L(m):
    unreal.log('[FIXROADUV] ' + str(m))


out = {'status': 'FAIL', 'steps': []}
try:
    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    if mat is None:
        raise RuntimeError('load-fail %s' % MAT_PATH)
    mel = unreal.MaterialEditingLibrary

    # ---- 1. enumerate expressions, find the target samples (suffix match)
    exprs_all = mel.get_material_expressions(mat)
    out['expr_count'] = len(exprs_all)
    found = {}
    all_names = []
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
    out['steps'].append('scan: %d exprs, targets found: %s' % (len(all_names), sorted(found)))
    missing = [k for k in SAMPLE_TARGETS if k not in found]
    if missing:
        raise RuntimeError('samples missing: %s (names seen: %s)' % (missing, all_names[:30]))

    # ---- 2. discover the samples' UV input NAME (TWO-arg mel call)
    uv_name = ''
    for key in SAMPLE_TARGETS:
        try:
            inputs = mel.get_inputs_for_material_expression(mat, found[key])
            names = []
            for i in inputs:
                try:
                    names.append(i.get_name())
                except Exception:
                    pass
            out['steps'].append('%s inputs: %s' % (key, names))
            for nm in names:
                if 'uv' in str(nm).lower():
                    uv_name = str(nm)
                    break
        except Exception as ex:
            out['steps'].append('%s input-list FAIL %r' % (key, ex))
        if uv_name:
            break
    if not uv_name:
        uv_name = 'UV'
        out['steps'].append('UV input name not discovered - defaulting to UV (C++ tries UV then UVs)')
    out['uv_input_name'] = uv_name

    # ---- 3. C++ lane: SELF-DISCOVER the UFUNCTION python names, describe/wire/describe
    lib = unreal.CommanderLevelFixLibrary
    lib_attrs = [a for a in dir(lib) if not a.startswith('_')]
    out['lib_attrs'] = lib_attrs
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
        raise RuntimeError('C++ describe/wire functions not found; dir(lib)=%s' % lib_attrs)

    expr_list = [found[k] for k in SAMPLE_TARGETS]
    out['before'] = desc_fn(expr_list, uv_name)
    L('BEFORE:\n' + str(out['before']))
    out['wire'] = wire_fn(expr_list, uv_name, TILE_SCALE)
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

    # ---- 5. AFTER evidence (fresh read of the same objects)
    try:
        out['after'] = desc_fn(expr_list, uv_name)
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
