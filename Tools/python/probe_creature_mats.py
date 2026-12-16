"""probe_creature_mats.py — what materials do the PROVEN-rendering bestiary
creatures ACTUALLY carry in their mesh slots? Those are the true proven renderers."""
import unreal
import os
import json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'creature_mats_report.json')
CREATURES = [
    '/Game/Enemies/BESTIARY/BESTIARY_Graytide.BESTIARY_Graytide',
    '/Game/Enemies/BESTIARY/BESTIARY_Ratline.BESTIARY_Ratline',
    '/Game/Enemies/BESTIARY/BESTIARY_Drifter.BESTIARY_Drifter',
    '/Game/Enemies/BESTIARY/BESTIARY_Bulwark.BESTIARY_Bulwark',
    '/Game/Enemies/BESTIARY/BESTIARY_Harrower.BESTIARY_Harrower',
]
out = {}
for path in CREATURES:
    name = path.split('.')[0].split('/')[-1]
    try:
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if mesh is None:
            out[name] = 'LOAD-NONE'
            continue
        slots = mesh.get_editor_property('static_materials')
        mats = []
        for s in slots:
            try:
                mi = s.get_editor_property('material_interface')
                if mi is None:
                    mats.append('<none>')
                else:
                    cls = mi.get_class().get_name()
                    full = ''
                    try:
                        full = str(mi.get_full_name())
                    except Exception:
                        pass
                    mats.append('%s [%s] %s' % (mi.get_name(), cls, full))
            except Exception as e:
                mats.append('<err:%r>' % (e,))
        out[name] = mats
        unreal.log('[CMATS] %s: %s' % (name, mats))
    except Exception as e:
        out[name] = 'ERR:%r' % (e,)
        unreal.log('[CMATS] %s FAIL: %r' % (name, e))

with open(REPORT, 'w') as fh:
    json.dump(out, fh, indent=2, default=str)
unreal.log('[CMATS] WROTE %s' % REPORT)
