"""fix_materials_mic.py — replace failing Python-graph materials with MICs on
PROVEN parents (cook-compiled in-game), carrying Poly Haven textures + identity tints.

Root cause (pkg16): M_MAT_* graphs built via create_material_expression FAILED
shader compile at cook ("Default Material will be used in game") -> white render.
The proven XCOM bestiary materials are MICs with full parameter sets
(DiffuseColorMap/DiffuseColor/EmissiveColor/tiling) that COMPILE AND RENDER.
MIC overrides swap parameter values only — the parent graph (proven) does the work.

Parents:
  /Game/Enemies/BESTIARY/XCOM_Armor_Plate            (armor/metal/city surfaces)
  /Game/Enemies/BESTIARY/XCOM_Chryssalid_ACCENT_EMISSIVE  (visor + LED emissives)

Run: UnrealEditor-Cmd -run=pythonscript -script=fix_materials_mic.py -nullrhi ...
"""
import unreal
import os
import json
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'mic_fix_report.json')

ARMOR_PARENT = '/Game/Enemies/BESTIARY/XCOM_Armor_Plate.XCOM_Armor_Plate'
EMIS_PARENT = '/Game/Enemies/BESTIARY/XCOM_Chryssalid_ACCENT_EMISSIVE.XCOM_Chryssalid_ACCENT_EMISSIVE'
WRA_MESH = '/Game/Characters/WRAITH07/WRAITH07_Mesh.WRAITH07_Mesh'
PLY_MESH = '/Game/Plymouth/Plymouth_Massing.Plymouth_Massing'
WRA_MAT_DEST = '/Game/Characters/WRAITH07/Materials'
PLY_MAT_DEST = '/Game/Plymouth/Materials'

# slot FBX-name -> (MIC name, parent kind, tint, solid BMP name)
WRA_SPECS = {
    'MAT_undersuit':      ('MIC_W07_undersuit', 'armor', (0.07, 0.075, 0.085), 'solid_undersuit'),
    'MAT_armor_dark':     ('MIC_W07_armor_dark', 'armor', (0.16, 0.17, 0.19), 'solid_armor_dark'),
    'MAT_hose':           ('MIC_W07_hose', 'armor', (0.08, 0.08, 0.09), 'solid_hose'),
    'MAT_visor_red':      ('MIC_W07_visor_red', 'emis', (1.0, 0.08, 0.05), 'solid_visor_red'),
    'MAT_metal':          ('MIC_W07_metal', 'armor', (0.45, 0.46, 0.48), 'solid_metal'),
    'MAT_cyan_led':       ('MIC_W07_cyan_led', 'emis', (0.05, 0.8, 1.0), 'solid_cyan_led'),
    'MAT_backpack_yellow': ('MIC_W07_backpack_yellow', 'armor', (0.65, 0.48, 0.05), 'solid_backpack_yellow'),
    'MAT_armor_rust':     ('MIC_W07_armor_rust', 'armor', (0.42, 0.22, 0.10), 'solid_armor_rust'),
    'MAT_coat':           ('MIC_W07_coat', 'armor', (0.10, 0.10, 0.12), 'solid_coat'),
    'MAT_stripe_red':     ('MIC_W07_stripe_red', 'armor', (0.55, 0.05, 0.07), 'solid_stripe_red'),
}
PLY_SPECS = {
    'MAT_wall_0':  ('MIC_PLY_brick', 'patterned_brick_wall_03'),
    'MAT_wall_1':  ('MIC_PLY_plaster', 'plastered_wall_05'),
    'MAT_wall_2':  ('MIC_PLY_wood', 'wood_planks'),
    'MAT_roof':    ('MIC_PLY_roof', 'roof_tiles'),
    'MAT_road':    ('MIC_PLY_road', 'asphalt_03'),
    'MAT_ground':  ('MIC_PLY_ground', 'grass_ground'),
    'MAT_park':    ('MIC_PLY_park', 'grass_ground'),
    'MAT_water':   ('MIC_PLY_water', None),  # flat tint
}
WATER_TINT = (0.03, 0.08, 0.12)


def L(m):
    unreal.log('[MICFIX] ' + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


SOLID_BMP_DIR = r'C:\Users\steph\ue_stage\solid_colors'


def import_solid_bmp(bmp_name, dest):
    """Import solid_<x>.bmp as T_solid_<x> under dest. Returns asset path or None."""
    obj_path = '%s/T_%s' % (dest, bmp_name)
    if not unreal.EditorAssetLibrary.does_asset_exist(obj_path):
        p = os.path.join(SOLID_BMP_DIR, bmp_name + '.bmp')
        if not os.path.exists(p):
            return None
        task = unreal.AssetImportTask()
        task.filename = p
        task.destination_path = dest
        task.destination_name = 'T_%s' % bmp_name
        task.replace_existing = True
        task.save = True
        task.automated = True
        try:
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        except Exception:
            return None
    if not unreal.EditorAssetLibrary.does_asset_exist(obj_path):
        return None
    return obj_path


def make_mic(name, dest, parent_path, tint=None, tex_slug=None, solid_bmp=None):
    """Create MIC on proven parent; DiffuseColor tint + optional texture + specular kill.
    v7: probe_func ground truth — Base Color <- MF_PhongToMetalRoughness(Ambient,
    Diffuse, Specular, Shininess). Round-018 ring verdict: tints read back exact
    but figures render WHITE -> specular washout suspect (bright sun + white
    SpecularColor + high Shininess blows dark tints to white). Kill specular AND
    plug solid BMP into DiffuseColorMap (second lever; map*x tint stays in family)."""
    mic_path = '%s/%s' % (dest, name)
    if unreal.EditorAssetLibrary.does_asset_exist(mic_path):
        try:
            unreal.EditorAssetLibrary.delete_asset(mic_path)
        except Exception:
            pass
    parent = unreal.EditorAssetLibrary.load_asset(parent_path)
    if parent is None:
        return None, 'parent-missing'
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    f = unreal.MaterialInstanceConstantFactoryNew()
    sset(f, 'initial_parent', parent)
    mic = tools.create_asset(name, dest, unreal.MaterialInstanceConstant, f)
    if mic is None:
        return None, 'create-failed'
    mel = unreal.MaterialEditingLibrary
    notes = []
    # EXPLICIT parent set — the factory initial_parent may silently no-op
    # (white-render suspect). set_material_instance_parent is the proper API.
    parent_ok = False
    try:
        mel.set_material_instance_parent(mic, parent)
        parent_ok = True
    except Exception as e:
        notes.append('set-parent-fail:%r' % (e,))
    if not parent_ok:
        try:
            mic.set_editor_property('parent', parent)
            parent_ok = True
            notes.append('parent-via-editor-prop')
        except Exception:
            pass
    # verify parent took
    try:
        p_now = mic.get_editor_property('parent')
        notes.append('parent=%s' % ('ok' if p_now is not None else 'NONE'))
    except Exception:
        notes.append('parent-read-fail')
    if tint is not None:
        try:
            mel.set_material_instance_vector_parameter_value(
                mic, 'DiffuseColor', unreal.LinearColor(*tint, 1.0))
            notes.append('tint')
        except Exception as e:
            notes.append('tint-fail:%r' % (e,))
        # kill any inherited map weight so the tint speaks
        for w in ('DiffuseColorMapWeight',):
            try:
                mel.set_material_instance_scalar_parameter_value(mic, w, 0.0)
            except Exception:
                pass
    if tex_slug:
        tex_path = '%s/T_%s_diff' % (PLY_MAT_DEST, tex_slug)
        if unreal.EditorAssetLibrary.does_asset_exist(tex_path):
            tex = unreal.EditorAssetLibrary.load_asset(tex_path)
            try:
                mel.set_material_instance_texture_parameter_value(mic, 'DiffuseColorMap', tex)
                mel.set_material_instance_scalar_parameter_value(mic, 'DiffuseColorMapWeight', 1.0)
                notes.append('tex:%s' % tex_slug)
            except Exception as e:
                notes.append('tex-fail:%r' % (e,))
        else:
            notes.append('tex-missing:%s' % tex_path)
    # v7 SPECULAR KILL: MF_PhongToMetalRoughness consumes SpecularColor+Shininess;
    # bright sun + white specular + high shininess washes dark tints to WHITE
    # (round-018 ring verdict). Black specular + low shininess for every MIC.
    try:
        mel.set_material_instance_vector_parameter_value(
            mic, 'SpecularColor', unreal.LinearColor(0, 0, 0, 1.0))
        mel.set_material_instance_scalar_parameter_value(mic, 'Shininess', 0.05)
        notes.append('spec_kill')
    except Exception as e:
        notes.append('spec-fail:%r' % (e,))
    # v8 AMBIENT KILL: round-019 verdict — dark tints (undersuit/armor_dark BMPs)
    # render LIGHT GREY while saturated yellow survives. Pattern = white
    # AmbientColor (a MF_PhongToMetalRoughness input) adding to the output and
    # swamping dark diffuse. Black it on every MIC.
    try:
        mel.set_material_instance_vector_parameter_value(
            mic, 'AmbientColor', unreal.LinearColor(0, 0, 0, 1.0))
        notes.append('amb_kill')
    except Exception as e:
        notes.append('amb-fail:%r' % (e,))
    # v7 second lever: solid identity BMP into DiffuseColorMap (weight 1.0).
    # If the base multiplies map*tint the result stays in-family; if the map
    # replaces the tint, the solid color still carries identity.
    if solid_bmp:
        tp = import_solid_bmp(solid_bmp, dest)
        if tp:
            try:
                tex = unreal.EditorAssetLibrary.load_asset(tp)
                mel.set_material_instance_texture_parameter_value(mic, 'DiffuseColorMap', tex)
                mel.set_material_instance_scalar_parameter_value(mic, 'DiffuseColorMapWeight', 1.0)
                notes.append('bmp:%s' % solid_bmp)
            except Exception as e:
                notes.append('bmp-fail:%r' % (e,))
        else:
            notes.append('bmp-missing:%s' % solid_bmp)
    if 'emis' in str(parent_path).lower() or (tint and name.endswith(('visor_red', 'cyan_led'))):
        try:
            mel.set_material_instance_vector_parameter_value(
                mic, 'EmissiveColor', unreal.LinearColor(*(tint or (1, 1, 1)), 1.0))
            mel.set_material_instance_scalar_parameter_value(mic, 'EmissiveColorMapWeight', 0.0)
            notes.append('emis')
        except Exception as e:
            notes.append('emis-fail:%r' % (e,))
    try:
        unreal.EditorAssetLibrary.save_asset(mic_path, only_if_is_dirty=False)
    except Exception as e:
        notes.append('save-fail:%r' % (e,))
    # SELF-VERIFY readback: did the parameter overrides stick?
    try:
        if tint is not None:
            v = mel.get_material_instance_vector_parameter_value(mic, 'DiffuseColor')
            notes.append('rb_diffuse=(%.2f,%.2f,%.2f)' % (v.r, v.g, v.b))
        if tex_slug:
            tp = mel.get_material_instance_texture_parameter_value(mic, 'DiffuseColorMap')
            notes.append('rb_tex=%s' % ('set' if tp else 'NONE'))
            w = mel.get_material_instance_scalar_parameter_value(mic, 'DiffuseColorMapWeight')
            notes.append('rb_w=%.1f' % w)
    except Exception as e:
        notes.append('readback-fail:%r' % (e,))
    return mic, ','.join(notes) if notes else 'created'


def _norm_mat_name(n):
    """'M_MAT_armor_dark' / 'MAT_armor_dark' / 'armor_dark' -> 'armor_dark'.
    micfix run-1 bug: slots carried the ASSIGNED material name (M_MAT_*), not the
    FBX name (MAT_*), so the lookup missed every slot."""
    n = str(n)
    for pre in ('M_MAT_', 'MAT_'):
        if n.startswith(pre):
            return n[len(pre):]
    return n


def assign_to_mesh(mesh_path, specs_by_fbx_name, mic_by_fbx_name, slot_order=None):
    """Write materials into mesh slots — INDEX-ORDER primary, name-match fallback.
    Run-5 lesson: deleting + recreating MIC assets invalidates the slot's
    material_interface references (name readback fails -> matched=0). The FBX
    import slot ORDER is deterministic and proven (run-4 log), so positional
    assignment is the robust path when names go stale."""
    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    if mesh is None:
        return ['mesh-load-fail']
    try:
        slots = mesh.get_editor_property('static_materials')
    except Exception:
        return ['slots-unreadable']
    log = []
    matched = 0
    mic_by_norm = {}
    for fbx_name, mic in mic_by_fbx_name.items():
        mic_by_norm[_norm_mat_name(fbx_name)] = mic
    # index-order path
    if slot_order and len(slot_order) == len(slots):
        for i, fbx_name in enumerate(slot_order):
            mic = mic_by_fbx_name.get(fbx_name)
            if mic is None:
                log.append('slot%d:%s:no-mic' % (i, fbx_name))
                continue
            try:
                mesh.set_material(i, mic)
                matched += 1
                log.append('slot%d(by-order):%s->%s' % (i, fbx_name, mic.get_name()))
            except Exception as e:
                log.append('slot%d:%s:set-fail:%r' % (i, fbx_name, e))
        log.append('mode=index-order')
    else:
        log.append('mode=name-fallback(order len %s vs slots %d)' %
                   (len(slot_order) if slot_order else None, len(slots)))
        for i, s in enumerate(slots):
            try:
                mi = s.get_editor_property('material_interface')
                mname = str(mi.get_name()) if mi else ''
            except Exception:
                mname = ''
            mic = mic_by_norm.get(_norm_mat_name(mname))
            if mic is None:
                log.append('slot%d:%s:unmatched' % (i, mname or '<none>'))
                continue
            try:
                mesh.set_material(i, mic)
                matched += 1
                log.append('slot%d:%s->%s' % (i, mname, mic.get_name()))
            except Exception as e:
                log.append('slot%d:%s:fail:%r' % (i, mname, e))
    # belt-and-braces: iface mutation + list writeback (harmless if no-op)
    try:
        for s in slots:
            pass
        mesh.set_editor_property('static_materials', slots)
        log.append('writeback:ok')
    except Exception as e:
        log.append('writeback-fail:%r' % (e,))
    # FORCE the save: mutating a struct-array editor property on a CLEANLY-LOADED
    # asset does NOT mark the package dirty, and save_asset() then silently skips
    # the write (micfix run-2: 'mesh-saved' logged but mtime never moved).
    try:
        try:
            mesh.modify()  # explicit dirty mark where available
        except Exception:
            pass
        res = unreal.EditorAssetLibrary.save_asset(mesh_path, only_if_is_dirty=False)
        log.append('mesh-save-forced:%s' % res)
    except Exception as e:
        log.append('mesh-save-fail:%r' % (e,))
    log.append('matched=%d/%d' % (matched, len(slots)))
    return log


def main():
    report = {'wraith07': {}, 'plymouth': {}, 'summary': ''}
    # ---- WRAITH07 MICs
    wra_mics = {}
    wra_notes = []
    for fbx_name, (mic_name, kind, tint, solid_bmp) in WRA_SPECS.items():
        parent = ARMOR_PARENT if kind == 'armor' else EMIS_PARENT
        mic, note = make_mic(mic_name, WRA_MAT_DEST, parent, tint=tint, solid_bmp=solid_bmp)
        if mic is not None:
            wra_mics[fbx_name] = mic
        wra_notes.append('%s:%s' % (mic_name, note))
    L('wraith MICs: %s' % '; '.join(wra_notes))
    report['wraith07']['materials'] = wra_notes
    # proven slot order from run-4 assign log (FBX import order, deterministic)
    WRA_SLOT_ORDER = ['MAT_undersuit', 'MAT_armor_dark', 'MAT_hose', 'MAT_visor_red',
                      'MAT_metal', 'MAT_cyan_led', 'MAT_backpack_yellow', 'MAT_armor_rust',
                      'MAT_coat', 'MAT_stripe_red']
    report['wraith07']['assign'] = assign_to_mesh(WRA_MESH, WRA_SPECS, wra_mics,
                                                  slot_order=WRA_SLOT_ORDER)

    # ---- Plymouth MICs
    ply_mics = {}
    ply_notes = []
    for fbx_name, (mic_name, slug) in PLY_SPECS.items():
        if slug is None:
            mic, note = make_mic(mic_name, PLY_MAT_DEST, ARMOR_PARENT, tint=WATER_TINT)
        else:
            mic, note = make_mic(mic_name, PLY_MAT_DEST, ARMOR_PARENT, tint=(1, 1, 1), tex_slug=slug)
        if mic is not None:
            ply_mics[fbx_name] = mic
        ply_notes.append('%s:%s' % (mic_name, note))
    L('plymouth MICs: %s' % '; '.join(ply_notes))
    report['plymouth']['materials'] = ply_notes
    # proven slot order from run-4/5 assign logs
    PLY_SLOT_ORDER = ['MAT_wall_1', 'MAT_roof', 'MAT_wall_0', 'MAT_wall_2',
                      'MAT_road', 'MAT_water', 'MAT_park']
    report['plymouth']['assign'] = assign_to_mesh(PLY_MESH, PLY_SPECS, ply_mics,
                                                  slot_order=PLY_SLOT_ORDER)

    # STRICT gate: require matched slots, not just a writeback line
    def _ok(assign_log):
        return any(str(x).startswith('matched=') and not str(x).startswith('matched=0')
                   for x in assign_log)

    ok_w = _ok(report['wraith07']['assign'])
    ok_p = _ok(report['plymouth']['assign'])
    report['summary'] = 'wraith=%s plymouth=%s' % ('OK' if ok_w else 'FAIL', 'OK' if ok_p else 'FAIL')
    L('SUMMARY %s' % report['summary'])
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(report, fh, indent=2)
        L('report: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))


try:
    main()
except Exception:
    L('FATAL: %s' % traceback.format_exc())
    raise
