"""probe_bp8.py — FRESH-LOAD slot ground truth: what materials does
WRAITH07_Mesh ACTUALLY carry on disk right now (after rawfb v2)?"""
import unreal
import os
import json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'bp8_report.json')
WRA_MESH = '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh'

out = {}
try:
    mesh = unreal.EditorAssetLibrary.load_asset(WRA_MESH)
    out['loaded'] = mesh is not None
    if mesh:
        slots = mesh.get_editor_property('static_materials')
        out['slot_count'] = len(slots)
        mats = []
        for i, s in enumerate(slots):
            try:
                mi = s.get_editor_property('material_interface')
                if mi is None:
                    mats.append('slot%d:<NONE>' % i)
                else:
                    mats.append('slot%d:%s [%s]' % (i, mi.get_name(), mi.get_class().get_name()))
            except Exception as e:
                mats.append('slot%d:<err:%r>' % (i, e))
        out['slots'] = mats
        for m in mats:
            unreal.log('[BP8] ' + m)
except Exception as e:
    out['fatal'] = repr(e)
    unreal.log('[BP8] FATAL %r' % (e,))

with open(REPORT, 'w') as fh:
    json.dump(out, fh, indent=2, default=str)
unreal.log('[BP8] WROTE %s' % REPORT)
