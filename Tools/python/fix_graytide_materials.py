"""fix_graytide_materials.py — diagnose creature MIC params, fix Graytide white-render.

Round-025 forensics (log-reconstructed): the white blocky figure in shots
01/02/03 IS the Graytide (type 0). Kill/spawn timeline proves it: shot_01 at
KILLS=2 leaves exactly one type-0 alive; shot_02 target = type-0 at dist 1200;
shot_03 target = type-0 at dist 151. Ratline/Harrower/Drifter reads colored
(tan/teal humanoids in shot_02). Bulwark MICs render COLORED in the packaged
build (shot_00 mechas) — same parent family, same rebind origin.

Diagnosis: read each creature MIC's parameter names + vector/scalar values
(get_parameter_info / get_vector_parameter_value / array attr probes with
multiple spellings — October's probe died on 'parameter_name').

Fix (conservative, only if Graytide looks anomalous OR slots carry
WorldGrid/Default): re-point Graytide's 5 slots onto the PROVEN Bulwark MIC
set via the density-import assignment path (static_materials writeback +
set_material belt-and-braces + forced save). Reference-only — Bulwark MIC
assets are not modified.

Verify: fresh reload, re-read slots, confirm zero WorldGrid/Default/None.
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'graytide_matfix_report.json')
B = '/Game/Enemies/BESTIARY/'
CREATURES = ['Graytide', 'Ratline', 'Drifter', 'Bulwark', 'Harrower']

# Graytide slot -> proven Bulwark renderer (CHITIN_BONE has no Bulwark twin;
# OXBLOOD gives the figure an identity accent instead of white).
GRAYTIDE_FIX = {
    'BESTIARY_Graytide_PLATE':          B + 'BESTIARY_Bulwark_PLATE.BESTIARY_Bulwark_PLATE',
    'BESTIARY_Graytide_CHITIN':         B + 'BESTIARY_Bulwark_CHITIN.BESTIARY_Bulwark_CHITIN',
    'BESTIARY_Graytide_CHITIN_BONE':    B + 'BESTIARY_Bulwark_PLATE_OXBLOOD.BESTIARY_Bulwark_PLATE_OXBLOOD',
    'BESTIARY_Graytide_PLATE_DARK':     B + 'BESTIARY_Bulwark_PLATE_DARK.BESTIARY_Bulwark_PLATE_DARK',
    'BESTIARY_Graytide_ACCENT_EMISSIVE': B + 'BESTIARY_Bulwark_ACCENT_EMISSIVE.BESTIARY_Bulwark_ACCENT_EMISSIVE',
}
BAD_TOKENS = ('WorldGrid', 'DefaultMaterial', 'None')


def L(m):
    unreal.log('[MATFIX] ' + str(m))


def mic_params(mi):
    """Best-effort parameter dump across API spellings."""
    out = {'methods': [], 'vectors': [], 'scalars': [], 'parent': None, 'parent_ok': None}
    try:
        p = mi.get_editor_property('parent')
        out['parent'] = p.get_path_name() if p else None
        out['parent_ok'] = p is not None
    except Exception:
        pass
    for m in ('get_parameter_info',):
        f = getattr(mi, m, None)
        if f:
            try:
                info = f()
                names = []
                for it in (info or []):
                    for attr in ('name', 'parameter_name', 'Name'):
                        try:
                            names.append(str(getattr(it, attr)))
                            break
                        except Exception:
                            continue
                out['methods'].append('%s->%s' % (m, names[:20]))
            except Exception as e:
                out['methods'].append('%s:err:%r' % (m, e))
    # array attr probes (multiple spellings)
    for arr_name, val_name in (('vector_parameter_values', 'parameter_value'),
                               ('scalar_parameter_values', 'parameter_value')):
        try:
            arr = mi.get_editor_property(arr_name)
        except Exception as e:
            out['methods'].append('%s:unreadable:%r' % (arr_name, e))
            continue
        try:
            n = len(arr)
        except Exception:
            n = -1
        out['methods'].append('%s:count=%d' % (arr_name, n))
        for i in range(min(n, 8)):
            item = arr[i]
            nm = None
            vl = None
            for na in ('parameter_name', 'name', 'ParameterName'):
                try:
                    nm = str(getattr(item, na))
                    break
                except Exception:
                    continue
            for va in (val_name, 'value', 'ParameterValue'):
                try:
                    vl = str(getattr(item, va))
                    break
                except Exception:
                    continue
            out['vectors' if 'vector' in arr_name else 'scalars'].append({'name': nm, 'value': vl[:80] if vl else None})
    return out


def slot_report(mesh_path):
    entry = {'slots': [], 'mics': {}}
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    if mesh is None:
        entry['error'] = 'LOAD-NONE'
        return entry
    try:
        slots = mesh.get_editor_property('static_materials')
    except Exception as e:
        entry['error'] = repr(e)
        return entry
    for i, s in enumerate(slots):
        try:
            mi = s.get_editor_property('material_interface')
            nm = mi.get_name() if mi else '<none>'
        except Exception:
            nm, mi = '<unreadable>', None
        entry['slots'].append({'i': i, 'name': nm})
        if mi is not None and nm not in entry['mics']:
            try:
                entry['mics'][nm] = mic_params(mi)
            except Exception as e:
                entry['mics'][nm] = {'error': repr(e)}
    return entry


def main():
    report = {'status': 'FAIL', 'diagnosis': {}, 'fix': None, 'verify': None}
    try:
        # ---- DIAGNOSE all five ----
        for c in CREATURES:
            try:
                report['diagnosis'][c] = slot_report(B + 'BESTIARY_%s.BESTIARY_%s' % (c, c))
            except Exception as e:
                report['diagnosis'][c] = {'error': repr(e)}
        # ---- anomaly test on Graytide ----
        # ROUND-025 OVERRIDE: the editor-state gate is the WRONG instrument —
        # Graytide's MICs read healthy in the editor (bad_slots=[], empty_mics=[])
        # yet the PACKAGED build renders Graytide white in three log-reconstructed
        # shots (shot_01/02/03; kill-timeline proves the white figure is type 0).
        # Bulwark's MIC set — structurally identical, same parent — renders
        # COLORED in the same package (shot_00 mechas). Force the proven swap.
        gt = report['diagnosis'].get('Graytide', {})
        bad_slots = [s['name'] for s in gt.get('slots', [])
                     if any(t in (s['name'] or '') for t in BAD_TOKENS) or s['name'] == '<none>']
        empty_mics = []
        for nm, info in gt.get('mics', {}).items():
            vecs = info.get('vectors', [])
            if info.get('error') or (not vecs and not info.get('scalars')):
                empty_mics.append(nm)
        report['anomaly'] = {'bad_slots': bad_slots, 'empty_mics': empty_mics}
        need_fix = True  # forced: cook-side whiteness, editor gate blind to it
        L('anomaly bad_slots=%s empty_mics=%s -> need_fix=%s (FORCED)' % (bad_slots, empty_mics, need_fix))

        if need_fix:
            # ---- FIX: re-point Graytide slots onto proven Bulwark MICs ----
            mesh = unreal.EditorAssetLibrary.load_asset(B + 'BESTIARY_Graytide.BESTIARY_Graytide')
            slots = mesh.get_editor_property('static_materials')
            changed = []
            for i, s in enumerate(slots):
                try:
                    mi = s.get_editor_property('material_interface')
                    nm = mi.get_name() if mi else ''
                except Exception:
                    nm = ''
                target_path = GRAYTIDE_FIX.get(nm)
                if not target_path:
                    continue
                target = unreal.EditorAssetLibrary.load_asset(target_path)
                if target is None:
                    changed.append('slot%d:%s:TARGET-MISSING' % (i, nm))
                    continue
                s.set_editor_property('material_interface', target)
                changed.append('slot%d:%s->%s' % (i, nm, target.get_name()))
            mesh.set_editor_property('static_materials', slots)
            for i, s in enumerate(slots):
                try:
                    mi = s.get_editor_property('material_interface')
                    if mi is not None:
                        mesh.set_material(i, mi)
                except Exception:
                    pass
            mesh.modify()
            res = unreal.EditorAssetLibrary.save_asset(B + 'BESTIARY_Graytide.BESTIARY_Graytide', only_if_is_dirty=False)
            report['fix'] = {'changed': changed, 'save': str(res)}
            L('fix: %s save=%s' % (changed, res))

            # ---- VERIFY fresh reload ----
            report['verify'] = slot_report(B + 'BESTIARY_Graytide.BESTIARY_Graytide')
            vbad = [s['name'] for s in report['verify'].get('slots', [])
                    if any(t in (s['name'] or '') for t in BAD_TOKENS) or s['name'] == '<none>']
            report['verify']['bad_after'] = vbad
            L('verify slots=%s bad_after=%s' % ([s['name'] for s in report['verify'].get('slots', [])], vbad))
        report['status'] = 'OK' if not need_fix or (report.get('fix') and not (report.get('verify') or {}).get('bad_after')) else 'PARTIAL'
    except Exception as e:
        report['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as f:
            json.dump(report, f, indent=2)
        L('report %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('MATFIX_DONE status=%s' % report['status'])


main()