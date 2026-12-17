"""import_density_wraith07.py — import the HTPC density-pass FBX into UE 5.8,
assign the PROVEN Bulwark MIC set by material NAME, swap the showcase actors
onto the density mesh, verify by fresh reload.

Chain context (round-024 verdict): rawfb v2 Bulwark MICs render COLORED in the
packaged build. The density FBX (23,634 tris, 124 beveled parts, layered chest,
asymmetric pauldron) is geometry-only — materials must be re-assigned on the
new mesh via the proven assign_by_name path (static_materials list +
material_interface writeback + set_material belt-and-braces).

Gates (lesson lineages baked in):
- matched-slot count gate (>= 8), never "operation returned ok"
- fresh-load readback of mesh name + mega scale on every actor
- forced save (only_if_is_dirty=False; struct mutation does not dirty)

Run:  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
      -script=Tools/python/import_density_wraith07.py -nullrhi -unattended \
      -nosplash -stdout -FullStdOutLogOutput
Env:  DENSITY_FBX_DIR (default C:/Users/steph/ue_stage)
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
FBX_DIR = os.environ.get('DENSITY_FBX_DIR') or r'C:\Users\steph\ue_stage'
FBX = os.path.join(FBX_DIR, 'WRAITH07_density.fbx')
DEST = '/Game/Characters/WRAITH07'
NAME = 'WRAITH07_Density'
MAP_PATH = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'density_import_report.json')
B = '/Game/Enemies/BESTIARY/'
B_BUL = B + 'BESTIARY_Bulwark_'

# NAME-based map: FBX material -> PROVEN renderer (round-024 verdict: these
# render colored in the packaged build on WRAITH07_Mesh).
MAT_MAP = {
    'MAT_undersuit':       B_BUL + 'CHITIN.BESTIARY_Bulwark_CHITIN',
    'MAT_armor_dark':      B_BUL + 'CHITIN.BESTIARY_Bulwark_CHITIN',
    'MAT_coat':            B_BUL + 'CHITIN.BESTIARY_Bulwark_CHITIN',
    'MAT_hose':            B_BUL + 'PLATE_DARK.BESTIARY_Bulwark_PLATE_DARK',
    'MAT_visor_red':       B_BUL + 'ACCENT_EMISSIVE.BESTIARY_Bulwark_ACCENT_EMISSIVE',
    'MAT_cyan_led':        B_BUL + 'ACCENT_EMISSIVE.BESTIARY_Bulwark_ACCENT_EMISSIVE',
    'MAT_metal':           B_BUL + 'PLATE.BESTIARY_Bulwark_PLATE',
    'MAT_armor_rust':      B_BUL + 'PLATE_OXBLOOD.BESTIARY_Bulwark_PLATE_OXBLOOD',
    'MAT_stripe_red':      B_BUL + 'PLATE_OXBLOOD.BESTIARY_Bulwark_PLATE_OXBLOOD',
    'MAT_backpack_yellow': None,  # KEEP the working yellow
}
ACTOR_LABELS = ['WRAITH07_SHOWCASE'] + ['WRAITH07_MEGA_%d' % k for k in range(6)]


def L(m):
    unreal.log('[DENSITYIMPORT] ' + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


def tri_count(mesh):
    for fn in ('get_num_triangles', 'get_triangle_count'):
        f = getattr(mesh, fn, None)
        if f:
            try:
                return int(f(0))
            except Exception:
                try:
                    return int(f())
                except Exception:
                    pass
    return 0


def assign_by_name(mesh, mat_map):
    """Proven persistent path (import_fleet_assets run-4 lesson)."""
    log = []
    matched = 0
    # Reverse map for idempotence (run-2 lesson): a re-import can PRESERVE the
    # prior assignment, so a slot already carrying its target MIC (name like
    # BESTIARY_Bulwark_CHITIN) must count as matched, not unmatched.
    target_names = {}
    for tp in mat_map.values():
        if tp:
            target_names[tp.split('/')[-1].split('.')[0]] = tp
    try:
        slots = mesh.get_editor_property('static_materials')
    except Exception:
        return ['static_materials-unreadable'], 0
    resolved = []
    for i, s in enumerate(slots):
        try:
            mi = s.get_editor_property('material_interface')
            mname = mi.get_name() if mi else ''
        except Exception:
            mname = ''
        if mname not in mat_map:
            if mname in target_names:
                log.append('slot%d:%s:already-correct' % (i, mname))
                resolved.append(None)
                matched += 1
                continue
            log.append('slot%d:%s:unmatched' % (i, mname or '<none>'))
            resolved.append(None)
            continue
        target_path = mat_map[mname]
        if target_path is None:
            log.append('slot%d:%s:KEEP' % (i, mname))
            resolved.append(None)
            matched += 1
            continue
        try:
            target = unreal.EditorAssetLibrary.load_asset(target_path)
        except Exception as e:
            log.append('slot%d:%s:load-fail:%r' % (i, mname, e))
            resolved.append(None)
            continue
        if target is None:
            log.append('slot%d:%s:MAT-NONE' % (i, mname))
            resolved.append(None)
            continue
        try:
            cur = s.get_editor_property('material_interface')
            if cur is not None and cur.get_name() == target.get_name():
                log.append('slot%d:%s:already-correct' % (i, mname))
                resolved.append(None)
                matched += 1
                continue
            s.set_editor_property('material_interface', target)
            resolved.append(target)
            matched += 1
            log.append('slot%d:%s->%s' % (i, mname, target.get_name()))
        except Exception as e:
            log.append('slot%d:%s:iface-fail:%r' % (i, mname, e))
            resolved.append(None)
    try:
        mesh.set_editor_property('static_materials', slots)
        log.append('slots-writeback:ok')
    except Exception as e:
        log.append('slots-writeback-fail:%r' % (e,))
    for i, target in enumerate(resolved):
        if target is None:
            continue
        try:
            mesh.set_material(i, target)
        except Exception:
            pass
    return log, matched


def main():
    report = {'fbx': FBX, 'status': 'FAIL'}
    try:
        if not os.path.isfile(FBX):
            raise IOError('missing fbx %s' % FBX)
        report['fbx_bytes'] = os.path.getsize(FBX)

        # ---- 1. IMPORT ----
        task = unreal.AssetImportTask()
        task.filename = FBX
        task.destination_path = DEST
        task.destination_name = NAME
        task.replace_existing = True
        task.save = True
        task.automated = True
        options = unreal.FbxImportUI()
        sset(options, 'import_mesh', True)
        sset(options, 'import_as_skeletal', False)
        sset(options, 'import_materials', True)
        sset(options, 'import_textures', False)
        sset(options, 'import_animations', False)
        smi = options.get_editor_property('static_mesh_import_data')
        if smi is not None:
            sset(smi, 'combine_meshes', True)
            sset(smi, 'generate_lightmap_u_vs', False)
            sset(smi, 'auto_generate_collision', False)
            sset(smi, 'remove_debris', True)
            sset(smi, 'convert_scene', True)
            sset(options, 'static_mesh_import_data', smi)
        task.options = options
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        paths = list(task.imported_object_paths)
        L('imported_object_paths=%s' % paths)
        mesh = None
        mesh_path = '%s/%s.%s' % (DEST, NAME, NAME)
        for p in paths:
            obj = unreal.EditorAssetLibrary.load_asset(p)
            if isinstance(obj, unreal.StaticMesh):
                mesh = obj
                mesh_path = p
                break
        if mesh is None:
            obj = unreal.EditorAssetLibrary.load_asset(mesh_path)
            if isinstance(obj, unreal.StaticMesh):
                mesh = obj
        if mesh is None:
            raise RuntimeError('no StaticMesh imported')
        report['mesh_path'] = mesh_path
        report['tris'] = tri_count(mesh)
        L('imported %s tris=%d' % (mesh_path, report['tris']))

        # ---- 2. MATERIAL ASSIGNMENT (name-based, proven renderers) ----
        log, matched = assign_by_name(mesh, MAT_MAP)
        report['assign_log'] = log
        report['matched'] = matched
        # forced save (struct-mutation-does-not-dirty lesson)
        try:
            mesh.modify()
        except Exception:
            pass
        res = unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
        report['mesh_save'] = str(res)
        L('matched=%d save=%s' % (matched, res))
        if matched < 8:
            raise RuntimeError('material matched gate failed: %d < 8' % matched)

        # ---- 3. SWAP ACTOR MESHES ONTO DENSITY ----
        try:
            unreal.EditorLevelLibrary.load_level(MAP_PATH)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
        swapped = []
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            if lbl in ACTOR_LABELS:
                comp = a.get_component_by_class(unreal.StaticMeshComponent)
                if comp is None:
                    comp = a.static_mesh_component
                comp.set_static_mesh(mesh)
                try:
                    a.mark_package_dirty()
                except Exception:
                    pass  # not an actor method in 5.8; set_static_mesh dirties
                swapped.append(lbl)
        L('swapped %d actors: %s' % (len(swapped), swapped))
        report['swapped'] = swapped
        unreal.EditorLevelLibrary.save_current_level()
        L('level saved')

        # ---- 4. FRESH-LOAD VERIFY ----
        unreal.EditorLevelLibrary.load_level(MAP_PATH)
        verify = []
        for a in unreal.EditorLevelLibrary.get_all_level_actors():
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            if lbl in ACTOR_LABELS:
                comp = a.get_component_by_class(unreal.StaticMeshComponent)
                if comp is None:
                    comp = a.static_mesh_component
                mname = ''
                try:
                    mname = comp.get_editor_property('static_mesh').get_name()
                except Exception:
                    pass
                try:
                    sc = a.get_actor_scale3d()
                    scale = [round(float(sc.x), 2), round(float(sc.y), 2), round(float(sc.z), 2)]
                except Exception:
                    scale = None
                verify.append({'label': lbl, 'mesh': mname, 'scale': scale})
        report['verify'] = verify
        mesh_ok = all(v['mesh'] == NAME for v in verify)
        scale_ok = all(v['scale'] == [3.0, 3.0, 3.0] for v in verify
                       if v['label'].startswith('WRAITH07_MEGA'))
        count_ok = len(verify) == 7
        report['mesh_ok'] = mesh_ok
        report['scale_ok'] = scale_ok
        report['count_ok'] = count_ok
        ok = mesh_ok and scale_ok and count_ok and matched >= 8
        report['status'] = 'OK' if ok else 'PARTIAL'
        L('VERIFY mesh_ok=%s scale_ok=%s count_ok=%s -> %s' % (mesh_ok, scale_ok, count_ok, report['status']))
    except Exception as e:
        report['error'] = repr(e)
        L('FAIL: %r' % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(report, fh, indent=2)
        L('report: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('DENSITYIMPORT_DONE status=%s' % report['status'])


main()