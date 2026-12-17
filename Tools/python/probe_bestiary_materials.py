"""probe_bestiary_materials.py — list material slots for the 5 BESTIARY meshes
+ WRAITH07 meshes. Flag placeholder/default materials (white renders).
Round-025 forensics: a white blocky rifle-carrying figure appears in shots.
"""
import unreal, json, os

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'bestiary_material_probe.json')
MESHES = [
    '/Game/Enemies/BESTIARY/BESTIARY_Graytide',
    '/Game/Enemies/BESTIARY/BESTIARY_Ratline',
    '/Game/Enemies/BESTIARY/BESTIARY_Drifter',
    '/Game/Enemies/BESTIARY/BESTIARY_Bulwark',
    '/Game/Enemies/BESTIARY/BESTIARY_Harrower',
    '/Game/Characters/WRAITH07/WRAITH07_Mesh',
    '/Game/Characters/WRAITH07/WRAITH07_Density',
]

def L(m):
    unreal.log('[BESTPROBE] ' + str(m))

out = {}
for path in MESHES:
    entry = {'slots': [], 'tri': None, 'exists': False}
    try:
        asset = unreal.EditorAssetLibrary.load_asset(path)
    except Exception:
        asset = None
    if asset is None:
        out[path.split('/')[-1]] = entry
        L('%s: MISSING' % path)
        continue
    entry['exists'] = True
    if isinstance(asset, unreal.StaticMesh):
        try:
            entry['tri'] = asset.get_num_triangles(0)
        except Exception:
            pass
        try:
            smats = asset.get_editor_property('static_materials')
            for i, s in enumerate(smats):
                mi = s.get_editor_property('material_interface')
                nm = mi.get_name() if mi else '<none>'
                pk = ''
                try:
                    pk = unreal.EditorAssetLibrary.get_path_name(mi) if mi else ''
                except Exception:
                    pass
                placeholder = ('DefaultMaterial' in nm) or (nm in ('Material', 'None')) or (not pk)
                entry['slots'].append({'i': i, 'name': nm, 'path': pk, 'placeholder': placeholder})
        except Exception as e:
            entry['slots'] = ['unreadable: %r' % (e,)]
    out[path.split('/')[-1]] = entry
    L('%s tris=%s slots=%d' % (path.split('/')[-1], entry['tri'], len(entry['slots'])))

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
L('report %s' % REPORT)
L('BESTPROBE_DONE')