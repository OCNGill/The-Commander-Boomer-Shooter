"""fix_road_uv_diag.py — M_MAT_road expression enumeration diagnostic.

fix_road_uv.py failed with 'samples missing: [TextureSample_2, TextureSample_3]'
(expression scan found []) on a material that DID load. This dump establishes
the ground truth: material class, the full expression list (name + class),
and which mel enumeration attributes exist. Evidence first, then the driver
gets corrected to match reality.

Run: UnrealEditor-Cmd.exe <uproject> -run=pythonscript
     -script=Tools/python/fix_road_uv_diag.py -nullrhi -unattended -nosplash
"""
import unreal
import os
import json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'fix_road_uv_diag.json')
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'

out = {}
try:
    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    out['mat_class'] = mat.get_class().get_name() if mat else 'LOAD_FAIL'
    mel = unreal.MaterialEditingLibrary
    out['mel_expr_attrs'] = [a for a in dir(mel) if 'express' in a.lower()]
    if mat is not None:
        try:
            exprs = mel.get_material_expressions(mat)
            out['expr_count'] = len(exprs)
            out['exprs'] = []
            for e in exprs:
                try:
                    out['exprs'].append([e.get_name(), e.get_class().get_name()])
                except Exception as ex:
                    out['exprs'].append(['ERR', repr(ex)[:80]])
        except Exception as ex:
            out['expr_fail'] = repr(ex)
        # secondary probe: property-driven enumeration (what feeds BaseColor?)
        try:
            out['prop_names_sample'] = [str(p) for p in list(dir(mat))[:0]]  # noop keep
        except Exception:
            pass
except Exception as e:
    out['fatal'] = repr(e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[DIAG] report=%s mat=%s expr_count=%s' % (
        REPORT, out.get('mat_class'), out.get('expr_count')))
except Exception as e:
    unreal.log('[DIAG] report write failed: %r' % (e,))
unreal.log('[DIAG_DONE]')
