"""probe_ratline_slots.py — FRESH-process read of Ratline mesh slot materials."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'ratline_slots_fresh.json')
PATH = '/Game/Enemies/BESTIARY/BESTIARY_Ratline.BESTIARY_Ratline'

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
unreal.log('[FRESHPROBE-R] %s' % json.dumps(out))
unreal.log('FRESHPROBE_R_DONE')