"""Repair+verify v6 spawn meshes — READS FROM THE COMPONENT (proven reader).

My verify_clean_spawn_v6.py read get_editor_property('static_mesh') on the
ACTOR — wrong surface (static_mesh lives on StaticMeshComponent). This script
uses the verify_spawn_mesh.py proven pattern: comp.get_editor_property /
get_static_mesh, repair via set_static_mesh + mark_package_dirty + save when
missing, then final readback for all 8 showcase actors (showcase + 6 megas +
plymouth). Reports per-actor mesh name + read source.
"""
import unreal
import os
import json
import traceback

MAP_PATH = '/Game/Maps/M_Blockout01'
PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'repair_v6_report.json')
MESH_FOR = {
    'WRAITH07_SHOWCASE': '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh',
    'PLYMOUTH_MASSING': '/Game/Plymouth/Plymouth_Massing.Plymouth_Massing',
}
for k in range(6):
    MESH_FOR['WRAITH07_MEGA_%d' % k] = '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh'


def L(m):
    unreal.log('[REPAIR6] ' + str(m))


def read_mesh(comp):
    for getter in ('get_static_mesh',):
        f = getattr(comp, getter, None)
        if f:
            try:
                m = f()
                if m:
                    return m, getter
            except Exception:
                pass
    try:
        m = comp.get_editor_property('static_mesh')
        if m:
            return m, 'editor_property'
    except Exception:
        pass
    return None, 'none'


def main():
    results = {'status': 'FAIL', 'actors': {}}
    try:
        try:
            unreal.EditorLevelLibrary.load_level(MAP_PATH)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
        targets = {}
        for a in actors:
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            if lbl in MESH_FOR:
                targets[lbl] = a
        L('found %d/%d targets: %s' % (len(targets), len(MESH_FOR), sorted(targets)))
        any_fixed = False
        for lbl, a in targets.items():
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            if comp is None:
                comp = a.static_mesh_component
            mesh, src = read_mesh(comp) if comp else (None, 'no-component')
            entry = {'mesh': mesh.get_name() if mesh else None, 'read_source': src}
            if mesh is None:
                try:
                    asset = unreal.EditorAssetLibrary.load_asset(MESH_FOR[lbl])
                    comp.set_static_mesh(asset)
                    try:
                        comp.set_editor_property('static_mesh', asset)
                    except Exception:
                        pass
                    a.mark_package_dirty()
                    any_fixed = True
                    mesh2, src2 = read_mesh(comp)
                    entry['repaired'] = True
                    entry['mesh_after'] = mesh2.get_name() if mesh2 else None
                    entry['read_source_after'] = src2
                    L('%s repaired: %s (%s)' % (lbl, entry.get('mesh_after'), src2))
                except Exception as e:
                    entry['repair_error'] = repr(e)
                    L('%s repair failed: %r' % (lbl, e))
            else:
                entry['repaired'] = False
                L('%s mesh present: %s (%s)' % (lbl, mesh.get_name(), src))
            results['actors'][lbl] = entry
        if any_fixed:
            unreal.EditorLevelLibrary.save_current_level()
            L('level saved after repair')
            # final readback after save+reload
            unreal.EditorLevelLibrary.load_level(MAP_PATH)
            for a in unreal.EditorLevelLibrary.get_all_level_actors():
                try:
                    lbl = a.get_actor_label()
                except Exception:
                    continue
                if lbl in targets and lbl in results['actors']:
                    comp = a.get_component_by_class(unreal.StaticMeshComponent)
                    if comp is None:
                        comp = a.static_mesh_component
                    mesh, src = read_mesh(comp) if comp else (None, 'no-component')
                    results['actors'][lbl]['final_mesh'] = mesh.get_name() if mesh else None
                    results['actors'][lbl]['final_source'] = src
        ok = (len(targets) == len(MESH_FOR) and
              all((v.get('mesh') or v.get('mesh_after') or v.get('final_mesh'))
                  for v in results['actors'].values()))
        results['status'] = 'OK' if ok else 'PARTIAL'
        L('SUMMARY status=%s targets=%d' % (results['status'], len(targets)))
    except Exception as e:
        results['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(results, fh, indent=2)
        L('report: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('REPAIR6_DONE status=%s' % results['status'])


main()