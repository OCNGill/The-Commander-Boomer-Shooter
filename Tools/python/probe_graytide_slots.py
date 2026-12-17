"""probe_graytide_slots.py — FRESH-process read of Graytide mesh slot materials.
Same-process verify in fix_graytide_materials.py may be cache-stale; this reads
from disk in a new commandlet. Read-only.
"""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'graytide_slots_fresh.json')
PATH = '/Game/Enemies/BESTIARY/BESTIARY_Graytide.BESTIARY_Graytide'

out = {'path': PATH}
try:
    mesh = unreal.EditorAssetLibrary.load_asset(PATH)
    slots = mesh.get_editor_property('static_materials')
    rows = []
    for i, s in enumerate(slots):
        mi = s.get_editor_property('material_interface')
        nm = mi.get_name() if mi else '<none>'
        pk = ''
        try:
            pk = mi.get_path_name()
        except Exception:
            pass
        rows.append({'i': i, 'mat': nm, 'path': pk})
    out['slots'] = rows
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[FRESHPROBE] %s' % json.dumps(out))
unreal.log('FRESHPROBE_DONE')