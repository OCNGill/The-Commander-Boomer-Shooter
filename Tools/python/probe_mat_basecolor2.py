"""probe_mat_basecolor2.py — round 2: enum-based property-connection probe
+ CONDITIONAL repair.

Round-1 evidence: samples carry the right textures (_2=T_dist_asphalt_03_diff,
_3=rough), and the decisive API exists but needs a MaterialProperty ENUM, not
a str ('Cannot nativize str as MaterialProperty'). This probe asks the real
question — what feeds BaseColor/Roughness — via
mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_*).

Conditional branch: if BaseColor/Roughness come back NONE (unconnected), the
script connects the samples (the stage-2 intent, enum-correct this time),
recompiles, saves, and re-verifies in-run. If already connected: report-only,
zero mutation. Pixels in the next package round remain the final arbiter.

Report: Docs/generated/probe_mat_basecolor2.json
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'probe_mat_basecolor2.json')
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'

out = {}
try:
    mel = unreal.MaterialEditingLibrary
    MP = unreal.MaterialProperty
    out['mp_enum_sample'] = [a for a in dir(MP) if not a.startswith('_')][:40]

    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    out['mat_class'] = mat.get_class().get_name() if mat else 'LOAD_FAIL'

    # ---- decisive probe: what feeds BaseColor / Roughness?
    def probe_input(prop_name, enum_name):
        enum_val = getattr(MP, enum_name, None)
        if enum_val is None:
            return 'ENUM-MISSING:%s' % enum_name
        try:
            node = mel.get_material_property_input_node(mat, enum_val)
            if node is None:
                return 'NONE (unconnected)'
            return 'CONNECTED to %s' % node.get_name()
        except Exception as e:
            return 'PROBE-FAIL %r' % (e,)

    out['pre_BaseColor'] = probe_input('BaseColor', 'MP_BASE_COLOR')
    out['pre_Roughness'] = probe_input('Roughness', 'MP_ROUGHNESS')
    out['pre_Normal'] = probe_input('Normal', 'MP_NORMAL')
    unreal.log('[PROBABC2] pre BaseColor=%s Roughness=%s' % (
        out['pre_BaseColor'], out['pre_Roughness']))

    # ---- locate the district samples
    exprs = mel.get_material_expressions(mat)
    s2 = s3 = None
    for e in exprs:
        try:
            n = e.get_name()
        except Exception:
            continue
        if n.endswith('TextureSample_2'):
            s2 = e
        if n.endswith('TextureSample_3'):
            s3 = e
    out['samples_found'] = {'s2': s2 is not None, 's3': s3 is not None}

    # ---- conditional repair
    repaired = []
    if 'NONE' in str(out['pre_BaseColor']) and s2 is not None:
        try:
            r = mel.connect_material_property(mat, MP.MP_BASE_COLOR, s2)
            repaired.append('BaseColor<-TextureSample_2: %s' % (r,))
        except Exception as e:
            repaired.append('BaseColor connect FAIL %r' % (e,))
    if 'NONE' in str(out['pre_Roughness']) and s3 is not None:
        try:
            r = mel.connect_material_property(mat, MP.MP_ROUGHNESS, s3)
            repaired.append('Roughness<-TextureSample_3: %s' % (r,))
        except Exception as e:
            repaired.append('Roughness connect FAIL %r' % (e,))
    out['repaired'] = repaired

    # ---- verify + save + re-verify (in-run)
    if repaired:
        try:
            mel.recompile_material(mat)
            out['recompile'] = True
        except Exception as e:
            out['recompile'] = 'fail:%r' % (e,)
        try:
            mat.modify()
        except Exception:
            pass
        try:
            unreal.EditorAssetLibrary.save_asset(MAT_PATH, only_if_is_dirty=False)
            out['saved'] = True
        except Exception as e:
            out['saved'] = 'fail:%r' % (e,)
        out['post_BaseColor'] = probe_input('BaseColor', 'MP_BASE_COLOR')
        out['post_Roughness'] = probe_input('Roughness', 'MP_ROUGHNESS')
        unreal.log('[PROBABC2] post BaseColor=%s Roughness=%s' % (
            out.get('post_BaseColor'), out.get('post_Roughness')))

    out['status'] = 'REPAIRED' if repaired else ('VERIFIED-CONNECTED' if 'NONE' not in str(out['pre_BaseColor']) else 'NO-CHANGE')
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[PROBABC2] report=%s status=%s' % (REPORT, out.get('status')))
except Exception as e:
    unreal.log('[PROBABC2] report write failed: %r' % (e,))
unreal.log('[PROBABC2_DONE]')
