"""bounds_probe.py — imported mesh scale + material truth on Main."""
import unreal
import os
import json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'bounds_probe_report.json')
MESHES = {
    'WRAITH07_Mesh': '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh',
    'Plymouth_Massing': '/Game/Plymouth/Plymouth_Massing.Plymouth_Massing',
}

out = {}
for name, path in MESHES.items():
    try:
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if mesh is None:
            out[name] = {'load': 'NONE'}
            continue
        entry = {}
        try:
            b = mesh.get_bounds()
            entry['origin'] = [round(b.origin.x, 2), round(b.origin.y, 2), round(b.origin.z, 2)]
            entry['extent_cm'] = [round(b.box_extent.x, 2), round(b.box_extent.y, 2), round(b.box_extent.z, 2)]
        except Exception as e:
            entry['bounds_err'] = repr(e)
        try:
            mats = mesh.get_editor_property('static_materials')
            entry['material_slots'] = []
            for s in mats:
                try:
                    mi = s.get_editor_property('material_interface')
                    entry['material_slots'].append(mi.get_name() if mi else '<none>')
                except Exception:
                    entry['material_slots'].append('<unreadable>')
        except Exception as e:
            entry['mats_err'] = repr(e)
        out[name] = entry
        unreal.log('[BOUNDS] %s: %s' % (name, json.dumps(entry)))
    except Exception as e:
        out[name] = {'error': repr(e)}
        unreal.log('[BOUNDS] %s FAIL: %r' % (name, e))

with open(REPORT, 'w') as fh:
    json.dump(out, fh, indent=2)
unreal.log('[BOUNDS] WROTE %s' % REPORT)
