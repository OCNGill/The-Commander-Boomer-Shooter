"""probe_mat_basecolor.py — M_MAT_road BaseColor/Roughness connection-state probe.

Evidence basis (2027-01-02 fix round): district ground reads BRIGHT WARM TAN
(207,186,173 avg) in packaged frame 00000 — NOT asphalt gray — despite
T_dist_asphalt_03_diff.uasset being a healthy 3.7MB texture and the UV chain
wired @64x (commit 13b0ff3, WIRED x2 + re-read verified). Hypothesis: the
material's BaseColor OUTPUT is not connected to the asphalt sample in the
persisted asset — stage2's connect_material_property claims ('basecolor=True',
found_ds=_2) never substantiated in pixels (truthfulness correction
2027-01-01, NIGHT-054). An unconnected BaseColor pin renders default-white
-> warm-lit bright tan, matching the measured pixels.

This probe (evidence-first, no API guessing):
  1. dumps the FULL mel function inventory (what connection APIs exist)
  2. tries every plausible property-connection probe with (mat,'BaseColor')
     then (mat) fallback, logging every result/error
  3. re-reads the target samples' texture property assignments
  4. writes Docs/generated/probe_mat_basecolor.json

Run: UnrealEditor-Cmd.exe <uproject> -run=pythonscript
     -script=Tools/python/probe_mat_basecolor.py -nullrhi -unattended -nosplash
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'probe_mat_basecolor.json')
MAT_PATH = '/Game/Plymouth/Materials/M_MAT_road'

out = {}
try:
    mel = unreal.MaterialEditingLibrary
    out['mel_attrs'] = sorted(a for a in dir(mel) if not a.startswith('_'))

    mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
    out['mat_class'] = mat.get_class().get_name() if mat else 'LOAD_FAIL'

    # -- candidate connection-probe APIs (inventory-driven, not guessed)
    cands = [a for a in out['mel_attrs']
             if a.startswith('get') and ('connect' in a.lower() or 'property' in a.lower())]
    out['probe_candidates'] = cands
    for cand in cands:
        fn = getattr(mel, cand)
        try:
            r = fn(mat, 'BaseColor')
            out['probe_' + cand] = str(r)[:300]
        except TypeError as e1:
            try:
                r = fn(mat)
                out['probe_' + cand] = 'single-arg: ' + str(r)[:300]
            except Exception as e2:
                out['probe_' + cand] = 'sig-fail %r / %r' % (e1, e2)
        except Exception as e:
            out['probe_' + cand] = repr(e)[:200]

    # -- target samples' texture property assignments
    exprs = mel.get_material_expressions(mat)
    samples = {}
    for e in exprs:
        try:
            n = e.get_name()
        except Exception:
            continue
        if n.endswith('TextureSample_2') or n.endswith('TextureSample_3'):
            rec = {}
            for prop in ('texture', 'Texture'):
                try:
                    rec[prop] = str(e.get_editor_property(prop))[:150]
                    break
                except Exception:
                    continue
            samples[n] = rec
    out['samples'] = samples
except Exception as e:
    out['fatal'] = repr(e)
    traceback.print_exc()

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as fh:
        json.dump(out, fh, indent=1)
    unreal.log('[PROBABC] report=%s candidates=%s' % (REPORT, out.get('probe_candidates')))
except Exception as e:
    unreal.log('[PROBABC] report write failed: %r' % (e,))
unreal.log('[PROBABC_DONE]')
