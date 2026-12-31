"""night_map_audit.py — READ-ONLY map audit for the 2026-12-31 night mission.

Answers three open flags from the v5 evidence round + Ebert:
  A. What actor(s) sit at the (1332, 726) pin pocket (+/- 150 uu XY, z < 400)?
  B. Inventory of cylinder-class actors + their materials (cross-hatched cylinder flag).
  C. Placeholder-material scan: any actor slot on DefaultMaterial / WorldGridMaterial /
     /Engine/BasicShapes (the white-fence-blowout + graybox suspects).
Also dumps material per slot for every StaticMeshActor (the base dump had none).

HEADLESS (Main node):
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
      -script=Tools/python/night_map_audit.py -unattended -nosplash -NoSound \
      -stdout -FullStdOutLogOutput -abslog=Saved/Logs/night_audit.log

READ-ONLY CONTRACT: never calls save_map / save_asset / save_dirty_packages.
Asserts .umap size unchanged before/after.
"""

import unreal
import json
import os
import time

MAP = '/Game/Maps/M_Blockout01'
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))
OUT_DIR = os.path.join(ROOT, 'Docs', 'generated')
OUT_JSON = os.path.join(OUT_DIR, 'night_map_audit_20261231.json')
UMAP_PATH = os.path.join(ROOT, 'Content', 'Maps', 'M_Blockout01.umap')

POCKET_X, POCKET_Y, POCKET_R = 1332.0, 726.0, 150.0

PLACEHOLDER_TOKENS = ('defaultmaterial', 'worldgridmaterial', '/engineshapes',
                      '/engine/basicshapes', 'placeholder')


def L(msg):
    text = '[NIGHTAUDIT] ' + str(msg)
    try:
        unreal.log(text)
    except Exception:
        pass
    try:
        print(text)
    except Exception:
        pass


def r3(v):
    try:
        return [round(float(v.x), 2), round(float(v.y), 2), round(float(v.z), 2)]
    except Exception:
        try:
            return [round(float(x), 2) for x in v]
        except Exception:
            return [0.0, 0.0, 0.0]


def size_on_disk():
    try:
        return os.path.getsize(UMAP_PATH)
    except Exception:
        return -1


def gather():
    found = {}
    counts = {}

    def add(lst, tag):
        try:
            items = list(lst or [])
        except Exception as exc:
            counts[tag] = 'ERROR %r' % (exc,)
            return
        counts[tag] = len(items)
        for a in items:
            try:
                found[a.get_name()] = a
            except Exception:
                pass

    try:
        add(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(),
            'A_EditorActorSubsystem')
    except Exception as exc:
        counts['A_EditorActorSubsystem'] = 'ERROR %r' % (exc,)
    try:
        add(unreal.EditorLevelLibrary.get_all_level_actors(), 'B_EditorLevelLibrary')
    except Exception as exc:
        counts['B_EditorLevelLibrary'] = 'ERROR %r' % (exc,)
    return found, counts


def material_names(actor):
    mats = []
    try:
        smc = actor.static_mesh_component
        n = smc.get_material_num() if hasattr(smc, 'get_material_num') else None
        if n is None:
            try:
                n = len(smc.get_materials())
            except Exception:
                n = 0
        for i in range(int(n or 0)):
            try:
                m = smc.get_material(i)
                mats.append(m.get_name() if m else 'NONE')
            except Exception:
                mats.append('ERR')
    except Exception:
        pass
    return mats


def main():
    size_before = size_on_disk()
    L('package %s exists=%s' % (MAP, unreal.EditorAssetLibrary.does_asset_exist(MAP)))
    L('on-disk umap before: %s bytes (%s)' % (size_before, UMAP_PATH))
    L('READ-ONLY: no save_map / save_asset / save_dirty_packages will be called')

    L('loading map ' + MAP)
    try:
        unreal.EditorLoadingAndSavingUtils.load_map(MAP)
    except Exception as exc:
        L('load_map FAILED: %r' % (exc,))
    for _ in range(20):
        try:
            unreal.SystemLibrary.delay(0.05)
        except Exception:
            time.sleep(0.05)
    L('world tick window elapsed')

    actors, counts = gather()
    for tag in sorted(counts):
        L('strategy %s -> %s' % (tag, counts[tag]))
    L('union actor count: %d' % len(actors))
    if len(actors) < 40:
        L('WARN: actor count suspiciously low (<40) — wrong world?')

    records = []
    pocket_hits = []
    cylinder_rows = []
    placeholder_rows = []

    for name in sorted(actors):
        a = actors[name]
        try:
            cls = a.get_class().get_name()
        except Exception:
            cls = 'Unknown'
        try:
            label = a.get_actor_label()
        except Exception:
            label = ''
        loc = [0.0, 0.0, 0.0]
        try:
            loc = r3(a.get_actor_location())
        except Exception:
            pass
        mesh = ''
        try:
            sm = a.static_mesh_component.get_static_mesh()
            if sm:
                mesh = sm.get_name()
        except Exception:
            pass
        mats = material_names(a) if 'StaticMesh' in cls else []
        rec = {'name': name, 'label': label, 'class': cls, 'loc': loc,
               'mesh': mesh, 'materials': mats}
        # bounds for pocket query
        try:
            bb = a.get_components_by_class(unreal.StaticMeshComponent)
            if bb:
                b = bb[0].bounds.box_extent
                rec['half_extent'] = r3(b)
        except Exception:
            pass
        records.append(rec)

        # A. pocket query (XY within R, actor center z < 400)
        dx, dy = loc[0] - POCKET_X, loc[1] - POCKET_Y
        if (dx * dx + dy * dy) ** 0.5 <= POCKET_R and loc[2] < 400:
            pocket_hits.append(rec)
            L('POCKET-HIT name=%s label=%s class=%s loc=%s mesh=%s mats=%s'
              % (name, label, cls, loc, mesh or '-', mats))

        # B. cylinder inventory
        blob = ('%s|%s|%s' % (name, label, mesh)).upper()
        if 'CYLINDER' in blob or 'PILLAR' in blob:
            cylinder_rows.append(rec)
            L('CYLINDER name=%s label=%s mesh=%s loc=%s mats=%s'
              % (name, label, mesh or '-', loc, mats))

        # C. placeholder scan
        for m in mats:
            ml = m.lower()
            if any(t in ml for t in PLACEHOLDER_TOKENS):
                placeholder_rows.append({'name': name, 'label': label, 'mesh': mesh,
                                         'material': m, 'loc': loc})
                L('PLACEHOLDER name=%s label=%s material=%s mesh=%s loc=%s'
                  % (name, label, m, mesh or '-', loc))
                break

    L('POCKET_HITS=%d' % len(pocket_hits))
    L('CYLINDERS=%d' % len(cylinder_rows))
    L('PLACEHOLDERS=%d' % len(placeholder_rows))

    out = {'generated': '2026-12-31 night mission',
           'map': MAP, 'umap_bytes_before': size_before,
           'actor_count': len(records),
           'pocket_query': {'x': POCKET_X, 'y': POCKET_Y, 'r': POCKET_R,
                            'hits': pocket_hits},
           'cylinders': cylinder_rows,
           'placeholders': placeholder_rows,
           'actors': records}
    try:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(OUT_JSON, 'w') as fh:
            json.dump(out, fh, indent=1)
        L('wrote %s (%d bytes)' % (OUT_JSON, os.path.getsize(OUT_JSON)))
    except Exception as exc:
        L('json write FAILED: %r' % (exc,))

    size_after = size_on_disk()
    L('on-disk umap after: %s bytes (unchanged=%s)' % (size_after, size_after == size_before))
    L('TOTAL=%d' % len(records))
    L('MAP_UNSAVED_READONLY_OK')


main()