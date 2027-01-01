"""stage2_material_pass.py — STAGE-2 district material pass (single commandlet run).

Chain context: v7 packaged frames read flat-tan ground 8/8 despite M_MAT_road
wiring verifying 7/7 editor-side (mat_tile_report, commit a01e745). TRACK-2
lesson: editor-side validation is NOT package validation. Texture uassets on
disk are genuine 2K (asphalt diff 3.7MB), so the suspect surface is
cook-side sampling survival + floor-mesh UV sanity + stale graph refs.

Phases (all logged, [STAGE2] markers + JSON report):
 1 DIAGNOSE  floor/wall/mega actor mesh+material dumps; M_MAT_road dependency
             walk; texture uasset disk sizes; material props (two_sided etc).
 2 IMPORT    15 staged MD5-verified 2K maps (C:/Users/steph/boomer_evening/
             tex_stage) -> /Game/Textures/District/ as T_dist_<slug>_<kind>,
             sRGB per kind (diff sRGB, nor/rough linear).
 3 GROUND    rebuild M_MAT_road in-place on T_dist_asphalt_03 diff+rough with
             16x tile (proven TexCoord->Mul->UVs chain); re-point any floor
             actor whose mesh is not the proven tiling cube onto Cube_PlyFloor.
 4 WALLS     two_sided=True on M_MAT_wall_0/1/2 (albedo>0 undersides via
             textured backfaces); create M_MAT_wall_concrete (T_dist_concrete,
             8x tile, two_sided) and assign to the flat BO_Wall_* walls.
 5 MEGA      WRAITH07_Density: the slot carrying WorldGridMaterial (slot 11)
             -> BESTIARY_Bulwark_PLATE_DARK via the proven assign-by-name
             writeback; actor-component override belt-and-braces. Slot 10
             MAT_ground KEEP. Zero other slot touched.
 6 EMISSIVE  5 EMSV_LampHead_* cube actors at the runtime fixture head
             positions (CommanderLevelFixSubsystem.cpp section 6c math:
             HeadLoc.Z = PoleTopZ + HeadScale.Z*50), M_IDN_lantern_glass,
             NoCollision, 1.2x runtime head scale so the runtime-spawned dark
             head sits INSIDE the emissive block. No light values touched.
 7 IDENTITY  3 conservative west-harbor placements: IDN_Dock_D, IDN_Props_B,
             IDN_Seawall_M. (1332,726) near Platform_NE left CLEAR.
 8 SAVE      dirty packages + level; report JSON; DONE marker.

Doctrine: ZERO deletions. v7 lighting/atmosphere/AE/practical values FROZEN.
No C++ touched. Idempotent by label/name guards.

Run: UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
     -script=Tools/python/stage2_material_pass.py -nullrhi -unattended \
     -nosplash -NoSound -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json
import time
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'stage2_material_pass.json')
TEX_SRC = r'C:\Users\steph\boomer_evening\tex_stage'
TEX_DEST = '/Game/Textures/District'
PLY_MAT = '/Game/Plymouth/Materials'
FLOOR_MESH = '/Game/Environment/PLY/Cube_PlyFloor'
DENSITY_MESH = '/Game/Characters/WRAITH07/WRAITH07_Density'
BUL_DARK = '/Game/Enemies/BESTIARY/BESTIARY_Bulwark_PLATE_DARK'
LANTERN_GLASS = '/Game/Plymouth/Identity/M_IDN_lantern_glass'
CUBE_MESH = '/Engine/BasicShapes/Cube'

SLUGS = ['asphalt_03', 'cobblestone_02', 'concrete', 'gravel', 'dirt']
KINDS = ['diff', 'nor_gl', 'rough']

GROUND_LABELS = ['BO_Floor_N', 'BO_Floor_S', 'BO_Floor_E', 'BO_Floor_W',
                 'BO_PitFloor', 'BO_PitRim_W', 'BO_PitRim_N', 'BO_PitRim_S',
                 'BO_PitRim_E1', 'BO_PitRim_E2']
FLAT_WALL_LABELS = ['BO_Wall_N', 'BO_Wall_S', 'BO_Wall_E', 'BO_Wall_W']
OTHER_WALL_LABELS = (['BO_Cover_%02d' % k for k in range(8)] +
                     ['BO_Platform_NE', 'BO_Ramp_NE', 'BO_Ramp_Pit'])
MEGA_LABELS = ['WRAITH07_MEGA_%d' % k for k in range(6)]

# section 6c fixture math: streetlamp head z = 300 + 0.30*50 = 315 (scale
# 0.45/0.45/0.30); flood head z = 620 + 0.40*50 = 640 (scale 0.80/0.80/0.40).
# Emissive block = 1.2x runtime head scale, same center -> encloses it.
EMISSIVE_HEADS = [
    ('EMSV_LampHead_E',  (1300.0, 750.0, 315.0),   (0.54, 0.54, 0.36)),
    ('EMSV_LampHead_W',  (-1300.0, 750.0, 315.0),  (0.54, 0.54, 0.36)),
    ('EMSV_LampHead_S',  (0.0, -1400.0, 315.0),    (0.54, 0.54, 0.36)),
    ('EMSV_LampHead_NE', (900.0, 1500.0, 640.0),   (0.96, 0.96, 0.48)),
    ('EMSV_LampHead_NW', (-900.0, 1500.0, 640.0),  (0.96, 0.96, 0.48)),
]

# (label, identity mesh, loc, yaw, material) — west harbor strip only,
# all x < -2300; (1332,726) untouched.
IDN_NEW = [
    ('IDN_Dock_D',    'IDN_Dock',    (-3050.0, 700.0, -20.0),   90.0,
     PLY_MAT + '/M_MAT_building_wood'),
    ('IDN_Props_B',   'IDN_Props',   (-2850.0, -1150.0, -20.0), 0.0,
     PLY_MAT + '/M_MAT_building_wood'),
    ('IDN_Seawall_M', 'IDN_Seawall', (-2350.0, -250.0, -20.0),  90.0,
     PLY_MAT + '/M_MAT_seawall_mossy'),
]


def L(m):
    unreal.log('[STAGE2] ' + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


def load_a(path):
    try:
        return unreal.EditorAssetLibrary.load_asset(path)
    except Exception:
        return None


def obj_path(obj):
    if obj is None:
        return ''
    for fn in ('get_path_name', 'get_full_name'):
        f = getattr(obj, fn, None)
        if f:
            try:
                return str(f())
            except Exception:
                pass
    try:
        return unreal.SystemLibrary.get_object_path_name(obj)
    except Exception:
        return str(obj)


def comp_of(actor):
    try:
        c = actor.static_mesh_component
        if c is not None:
            return c
    except Exception:
        pass
    try:
        lst = actor.get_component_by_class(unreal.StaticMeshComponent)
        if lst:
            return lst[0]
    except Exception:
        pass
    return None


def dump_actor(a):
    row = {'label': a.get_actor_label()}
    comp = comp_of(a)
    if comp is None:
        row['comp'] = 'none'
        return row
    try:
        msh = comp.get_static_mesh()
        row['mesh'] = obj_path(msh) if msh else ''
        row['mesh_name'] = msh.get_name() if msh else ''
    except Exception:
        pass
    try:
        sc = a.get_actor_scale3d()
        row['scale'] = [round(float(sc.x), 2), round(float(sc.y), 2), round(float(sc.z), 2)]
    except Exception:
        pass
    mats = []
    try:
        n = comp.get_num_materials()
        for i in range(n):
            try:
                m = comp.get_material(i)
                mats.append(m.get_name() if m else None)
            except Exception:
                mats.append('<err>')
    except Exception as e:
        mats = ['<num-fail:%r>' % (e,)]
    row['materials'] = mats
    return row


def find_by_label(sub, label):
    for a in sub.get_all_level_actors():
        try:
            if a.get_actor_label() == label:
                return a
        except Exception:
            continue
    return None


def connect_prop(mel, expr, prop_name, outs_try):
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        return False, 'no-prop'
    outs = []
    try:
        outs = list(mel.get_material_expression_output_names(expr))
    except Exception:
        pass
    for o in [c for c in outs_try if c in outs] + [c for c in outs_try if c not in outs]:
        try:
            if mel.connect_material_property(expr, o, prop):
                return True, o
        except Exception:
            continue
    return False, 'connect-failed'


def conn(mel, src, src_outs, tgt, tgt_ins):
    for so in src_outs:
        for ti in tgt_ins:
            try:
                if mel.connect_material_expressions(src, so, tgt, ti):
                    return '%s->%s' % (so, ti)
            except Exception:
                continue
    return 'FAIL'


def recompile(mat):
    mel = unreal.MaterialEditingLibrary
    for fn in ('recompile_material', 'recompile_material_attributes',
               'force_recompile_material'):
        f = getattr(mel, fn, None)
        if f:
            try:
                f(mat)
                return fn
            except Exception:
                continue
    return 'none'


def build_tiled_graph(mat, diff_path, rough_path, tile_n, links):
    """Proven tile_materials_district.py chain on an existing/new material."""
    mel = unreal.MaterialEditingLibrary
    dtex = load_a(diff_path)
    if dtex is None:
        links.append('diff-load-FAIL:%s' % diff_path)
        return False
    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -1400, 0)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1200, 0)
    const = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1200, 220)
    sset(const, 'r', float(tile_n))
    sset(const, 'vector', unreal.LinearColor(tile_n, tile_n, tile_n, 1.0))
    links.append('tc->mul:%s' % conn(mel, tc, ['Out', 'TexCoord'], mul, ['A', 'InputA']))
    links.append('const->mul:%s' % conn(mel, const, ['Out', 'Result'], mul, ['B', 'InputB']))
    ds = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, 0)
    sset(ds, 'texture', dtex)
    links.append('mul->dsUV:%s' % conn(mel, mul, ['Out', 'Result'], ds, ['UVs', 'UV', 'Coordinates']))
    bok, bout = connect_prop(mel, ds, 'MP_BASE_COLOR', ('RGB', 'Color', 'Out'))
    links.append('ds->basecolor:%s(%s)' % (bok, bout))
    ok = bok
    rtex = load_a(rough_path)
    if rtex is not None:
        rs = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, 320)
        sset(rs, 'texture', rtex)
        links.append('mul->rsUV:%s' % conn(mel, mul, ['Out', 'Result'], rs, ['UVs', 'UV', 'Coordinates']))
        rok, rout = connect_prop(mel, rs, 'MP_ROUGHNESS', ('RGB', 'R', 'Color'))
        links.append('rs->roughness:%s(%s)' % (rok, rout))
        ok = ok and rok
    else:
        links.append('rough-load-FAIL:%s' % rough_path)
    return ok


def import_dist_tex(slug, kind, out):
    src = os.path.join(TEX_SRC, '%s_%s_2k.jpg' % (slug, kind))
    if not os.path.isfile(src):
        out['imports'].append({'tex': '%s_%s' % (slug, kind), 'status': 'missing-file'})
        return None
    name = 'T_dist_%s_%s' % (slug, kind)
    obj_path = '%s/%s' % (TEX_DEST, name)
    if not unreal.EditorAssetLibrary.does_asset_exist(obj_path):
        try:
            task = unreal.AssetImportTask()
            task.filename = src
            task.destination_path = TEX_DEST
            task.destination_name = name
            task.replace_existing = True
            task.save = True
            task.automated = True
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        except Exception as e:
            out['imports'].append({'tex': name, 'status': 'import-task-fail:%r' % (e,)})
            return None
    if not unreal.EditorAssetLibrary.does_asset_exist(obj_path):
        out['imports'].append({'tex': name, 'status': 'not-created'})
        return None
    obj = load_a(obj_path)
    st = 'ok'
    if isinstance(obj, unreal.Texture):
        sset(obj, 'srgb', (kind == 'diff'))
        if kind != 'diff':
            for cname in ('TC_NORMAL', 'TC_NORMALMAP', 'TC_DEFAULT'):
                enum = getattr(unreal.TextureCompressionSettings, cname, None)
                if enum is not None:
                    if sset(obj, 'compression', enum):
                        st += '+%s' % cname
                        break
        try:
            unreal.EditorAssetLibrary.save_asset(obj_path, only_if_is_dirty=False)
        except Exception as e:
            st += '+save-fail:%r' % (e,)
    out['imports'].append({'tex': name, 'status': st, 'bytes': os.path.getsize(src)})
    return obj_path


def main():
    out = {'status': 'FAIL', 'phases': {}}
    mel = unreal.MaterialEditingLibrary
    try:
        # ---- 0. LOAD MAP ----
        try:
            unreal.EditorLevelLibrary.load_level(MAP)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        time.sleep(5.0)
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        actors = sub.get_all_level_actors()
        out['actors_before'] = len(actors)
        L('map loaded, actors_before=%d' % len(actors))
        if len(actors) < 50:
            raise RuntimeError('actor count suspiciously low — wrong world?')
        labels = {}
        for a in actors:
            try:
                lbl = a.get_actor_label()
                if lbl:
                    labels[lbl] = a
            except Exception:
                continue

        # ---- 1. DIAGNOSE ----
        diag = {'materials': {}, 'texture_disk_bytes': {}, 'actors': {}}
        mat_disk = os.path.join(PROJ, 'Content', 'Plymouth', 'Materials')
        for tname in ('T_asphalt_03_diff', 'T_asphalt_03_rough', 'T_asphalt_03_nor_gl',
                      'T_patterned_brick_wall_03_diff', 'T_patterned_brick_wall_03_rough',
                      'T_plastered_wall_05_diff', 'T_plastered_wall_05_rough'):
            p = os.path.join(mat_disk, tname + '.uasset')
            try:
                diag['texture_disk_bytes'][tname] = os.path.getsize(p)
            except Exception:
                diag['texture_disk_bytes'][tname] = 'missing'
        for mname in ('M_MAT_road', 'M_MAT_wall_0', 'M_MAT_wall_1', 'M_MAT_wall_2'):
            row = {}
            mp = '%s/%s' % (PLY_MAT, mname)
            mat = load_a(mp)
            row['loaded'] = mat is not None
            if mat is not None:
                for prop in ('two_sided', 'shading_model', 'blend_mode'):
                    try:
                        row[prop] = str(mat.get_editor_property(prop))
                    except Exception:
                        pass
                try:
                    bc = mat.get_editor_property('base_color')
                    row['base_color'] = [round(float(bc.r), 3), round(float(bc.g), 3),
                                         round(float(bc.b), 3), round(float(bc.a), 3)]
                except Exception:
                    pass
                try:
                    ar = unreal.AssetRegistryHelpers.get_asset_registry()
                    opts = unreal.AssetRegistryDependencyOptions()
                    deps = ar.get_dependencies(mp, opts)
                    row['deps'] = [str(d) for d in list(deps)[:24]]
                except Exception as e:
                    row['deps'] = 'walk-fail:%r' % (e,)
            diag['materials'][mname] = row
        for grp, lst in (('ground', GROUND_LABELS), ('walls', FLAT_WALL_LABELS + OTHER_WALL_LABELS),
                         ('mega', MEGA_LABELS)):
            for lbl in lst:
                a = labels.get(lbl)
                if a is not None:
                    diag['actors'][lbl] = dump_actor(a)
        out['phases']['diagnose'] = diag
        L('diagnose done: road deps=%s' % (diag['materials'].get('M_MAT_road', {}).get('deps'),))
        for lbl in ('BO_Floor_N', 'BO_Floor_S', 'BO_Floor_E', 'BO_Floor_W', 'BO_PitFloor'):
            d = diag['actors'].get(lbl, {})
            L('diag %s mesh=%s mats=%s' % (lbl, d.get('mesh_name'), d.get('materials')))

        # ---- 2. IMPORT STAGED TEXTURES ----
        imports = {'imports': []}
        imported = {}
        for slug in SLUGS:
            for kind in KINDS:
                p = import_dist_tex(slug, kind, imports)
                if p:
                    imported[(slug, kind)] = p
        out['phases']['imports'] = imports
        L('imports: %d ok of %d' % (len(imported), len(SLUGS) * len(KINDS)))

        # ---- 3. GROUND: rebuild M_MAT_road on fresh asphalt imports ----
        ground = {'links': [], 'floor_repoints': []}
        road_path = '%s/M_MAT_road' % PLY_MAT
        road = load_a(road_path)
        if road is not None:
            diff_p = imported.get(('asphalt_03', 'diff'))
            rough_p = imported.get(('asphalt_03', 'rough'))
            if diff_p:
                ok = build_tiled_graph(road, diff_p, rough_p, 16, ground['links'])
                ground['basecolor_ok'] = ok
                ground['recompile'] = recompile(road)
                try:
                    road.modify()
                except Exception:
                    pass
                try:
                    unreal.EditorAssetLibrary.save_asset(road_path, only_if_is_dirty=False)
                    ground['saved'] = True
                except Exception as e:
                    ground['saved'] = 'fail:%r' % (e,)
            else:
                ground['error'] = 'no fresh asphalt diff import'
        else:
            ground['error'] = 'M_MAT_road load fail'
        # re-point floor actors whose mesh is not the proven tiling cube
        floor_mesh = load_a(FLOOR_MESH)
        for lbl in GROUND_LABELS:
            a = labels.get(lbl)
            if a is None:
                continue
            comp = comp_of(a)
            if comp is None:
                continue
            try:
                msh = comp.get_static_mesh()
                mname = msh.get_name() if msh else ''
            except Exception:
                mname = ''
            if mname != 'Cube_PlyFloor' and floor_mesh is not None:
                try:
                    comp.set_static_mesh(floor_mesh)
                    if road is not None:
                        comp.set_material(0, road)
                    ground['floor_repoints'].append({'label': lbl, 'from': mname or '<none>',
                                                     'to': 'Cube_PlyFloor'})
                    L('floor repoint %s %s -> Cube_PlyFloor' % (lbl, mname))
                except Exception as e:
                    ground['floor_repoints'].append({'label': lbl, 'error': repr(e)})
        out['phases']['ground'] = ground
        L('ground: basecolor_ok=%s repoints=%d' %
          (ground.get('basecolor_ok'), len(ground['floor_repoints'])))

        # ---- 4. WALLS: two_sided pass + concrete variant for flat walls ----
        walls = {'two_sided': [], 'concrete': {}}
        for mname in ('M_MAT_wall_0', 'M_MAT_wall_1', 'M_MAT_wall_2'):
            mat = load_a('%s/%s' % (PLY_MAT, mname))
            if mat is None:
                walls['two_sided'].append({'mat': mname, 'status': 'load-fail'})
                continue
            before = None
            try:
                before = bool(mat.get_editor_property('two_sided'))
            except Exception:
                pass
            ok = sset(mat, 'two_sided', True)
            walls['two_sided'].append({'mat': mname, 'before': before, 'set': ok})
            try:
                walls['two_sided'][-1]['recompile'] = recompile(mat)
            except Exception:
                pass
            try:
                unreal.EditorAssetLibrary.save_asset('%s/%s' % (PLY_MAT, mname),
                                                    only_if_is_dirty=False)
            except Exception:
                pass
        # fresh concrete variant material
        conc_path = '%s/M_MAT_wall_concrete' % PLY_MAT
        conc = load_a(conc_path)
        if conc is None:
            try:
                conc = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                    conc_path, unreal.MaterialFactoryNew())
                walls['concrete']['created'] = True
            except Exception as e:
                walls['concrete']['create-fail'] = repr(e)
        if conc is not None:
            sset(conc, 'two_sided', True)
            links = []
            ok = build_tiled_graph(conc,
                                   imported.get(('concrete', 'diff')),
                                   imported.get(('concrete', 'rough')),
                                   8, links)
            walls['concrete']['links'] = links
            walls['concrete']['basecolor_ok'] = ok
            walls['concrete']['recompile'] = recompile(conc)
            try:
                conc.modify()
            except Exception:
                pass
            try:
                unreal.EditorAssetLibrary.save_asset(conc_path, only_if_is_dirty=False)
                walls['concrete']['saved'] = True
            except Exception as e:
                walls['concrete']['saved'] = 'fail:%r' % (e,)
        # assign concrete variant to the flat arena walls
        conc_actor = load_a(conc_path) if conc is not None else None
        if conc_actor is not None:
            for lbl in FLAT_WALL_LABELS:
                a = labels.get(lbl)
                if a is None:
                    walls['concrete'].setdefault('assign_fail', []).append(lbl + ':no-actor')
                    continue
                comp = comp_of(a)
                if comp is None:
                    walls['concrete'].setdefault('assign_fail', []).append(lbl + ':no-comp')
                    continue
                before = ''
                try:
                    m0 = comp.get_material(0)
                    before = m0.get_name() if m0 else '<none>'
                except Exception:
                    pass
                try:
                    comp.set_material(0, conc_actor)
                    walls['concrete'].setdefault('assigned', []).append(
                        {'label': lbl, 'before': before, 'after': 'M_MAT_wall_concrete'})
                    L('wall %s mat %s -> M_MAT_wall_concrete' % (lbl, before))
                except Exception as e:
                    walls['concrete'].setdefault('assign_fail', []).append('%s:%r' % (lbl, e))
        out['phases']['walls'] = walls
        L('walls: two_sided=%d concrete_saved=%s assigned=%d' %
          (len(walls['two_sided']), walls['concrete'].get('saved'),
           len(walls['concrete'].get('assigned', []))))

        # ---- 5. MEGA SLOT-11 REBIND ----
        mega = {'mesh_slots_before': [], 'rebind': [], 'actor_override_fix': []}
        mesh = load_a(DENSITY_MESH)
        if mesh is None:
            mega['error'] = 'WRAITH07_Density load fail'
        else:
            target = load_a(BUL_DARK)
            try:
                slots = mesh.get_editor_property('static_materials')
            except Exception as e:
                slots = None
                mega['slots-read-fail'] = repr(e)
            if slots is not None:
                for i, s in enumerate(slots):
                    try:
                        mi = s.get_editor_property('material_interface')
                        mname = mi.get_name() if mi else ''
                    except Exception:
                        mname = ''
                    mega['mesh_slots_before'].append((i, mname))
                rebound = 0
                for i, s in enumerate(slots):
                    try:
                        mi = s.get_editor_property('material_interface')
                        mname = mi.get_name() if mi else ''
                    except Exception:
                        mname = ''
                    if mname == 'WorldGridMaterial':
                        if target is not None:
                            try:
                                s.set_editor_property('material_interface', target)
                                mega['rebind'].append({'slot': i, 'from': mname,
                                                       'to': 'BESTIARY_Bulwark_PLATE_DARK'})
                                rebound += 1
                                L('mega mesh slot%d WorldGridMaterial -> PLATE_DARK' % i)
                            except Exception as e:
                                mega['rebind'].append({'slot': i, 'error': repr(e)})
                        else:
                            mega['rebind'].append({'slot': i, 'error': 'target-load-fail'})
                try:
                    mesh.set_editor_property('static_materials', slots)
                    mega['writeback'] = 'ok'
                except Exception as e:
                    mega['writeback'] = 'fail:%r' % (e,)
                try:
                    mesh.modify()
                except Exception:
                    pass
                try:
                    unreal.EditorAssetLibrary.save_asset(DENSITY_MESH, only_if_is_dirty=False)
                    mega['mesh_saved'] = True
                except Exception as e:
                    mega['mesh_saved'] = 'fail:%r' % (e,)
                mega['rebound'] = rebound
            # actor-component override belt-and-braces
            target = load_a(BUL_DARK)
            for lbl in MEGA_LABELS:
                a = labels.get(lbl)
                if a is None:
                    continue
                comp = comp_of(a)
                if comp is None:
                    continue
                try:
                    n = comp.get_num_materials()
                except Exception:
                    continue
                for i in range(n):
                    try:
                        m = comp.get_material(i)
                        mname = m.get_name() if m else ''
                    except Exception:
                        mname = ''
                    if mname in ('WorldGridMaterial', ''):
                        if target is not None and mname == 'WorldGridMaterial':
                            try:
                                comp.set_material(i, target)
                                mega['actor_override_fix'].append(
                                    {'label': lbl, 'slot': i, 'to': 'PLATE_DARK'})
                                L('mega actor %s slot%d override -> PLATE_DARK' % (lbl, i))
                            except Exception as e:
                                mega['actor_override_fix'].append(
                                    {'label': lbl, 'slot': i, 'error': repr(e)})
        out['phases']['mega'] = mega
        L('mega: rebound=%d mesh_saved=%s actor_fixes=%d' %
          (mega.get('rebound', 0), mega.get('mesh_saved'), len(mega['actor_override_fix'])))

        # ---- 6. EMISSIVE LAMP HEADS ----
        emv = {'placed': [], 'skipped': [], 'errors': []}
        cube = load_a(CUBE_MESH)
        glass = load_a(LANTERN_GLASS)
        if glass is None:
            emv['errors'].append('M_IDN_lantern_glass load fail')
        for lbl, loc, scale in EMISSIVE_HEADS:
            if lbl in labels:
                emv['skipped'].append(lbl)
                continue
            if cube is None or glass is None:
                emv['errors'].append(lbl + ':mesh-or-mat-missing')
                continue
            try:
                a = sub.spawn_actor_from_class(unreal.StaticMeshActor,
                                               unreal.Vector(*loc), unreal.Rotator(yaw=0.0))
            except Exception as e:
                emv['errors'].append('%s:spawn-fail:%r' % (lbl, e))
                continue
            if not a:
                emv['errors'].append(lbl + ':spawn-null')
                continue
            try:
                comp = comp_of(a)
                comp.set_static_mesh(cube)
                comp.set_material(0, glass)
                for cname in ('NO_CONFLICT', 'NO_COLLISION'):
                    enum = getattr(unreal.CollisionEnabled, cname, None)
                    if enum is not None and sset(comp, 'collision_enabled', enum):
                        break
                a.set_actor_scale3d(unreal.Vector(*scale))
                a.set_actor_label(lbl)
                emv['placed'].append({'label': lbl, 'loc': list(loc),
                                      'scale': list(scale), 'mat': 'M_IDN_lantern_glass'})
                labels[lbl] = a
                L('emissive placed %s loc=%s scale=%s' % (lbl, loc, scale))
            except Exception as e:
                emv['errors'].append('%s:%r' % (lbl, e))
        out['phases']['emissive'] = emv

        # ---- 7. IDENTITY PLACEMENTS ----
        idn = {'placed': [], 'skipped': [], 'errors': []}
        idn_dir = '/Game/Plymouth/Identity'
        for lbl, mesh_name, loc, yaw, mat_path in IDN_NEW:
            if lbl in labels:
                idn['skipped'].append(lbl)
                continue
            mesh_p = '%s/%s' % (idn_dir, mesh_name)
            if not unreal.EditorAssetLibrary.does_asset_exist(mesh_p):
                idn['errors'].append('%s:mesh-missing:%s' % (lbl, mesh_p))
                continue
            mesh = load_a(mesh_p)
            mat = load_a(mat_path)
            try:
                a = sub.spawn_actor_from_class(unreal.StaticMeshActor,
                                               unreal.Vector(*loc), unreal.Rotator(yaw=yaw))
            except Exception as e:
                idn['errors'].append('%s:spawn-fail:%r' % (lbl, e))
                continue
            if not a:
                idn['errors'].append(lbl + ':spawn-null')
                continue
            try:
                comp = comp_of(a)
                comp.set_static_mesh(mesh)
                if mat is not None:
                    comp.set_material(0, mat)
                a.set_actor_label(lbl)
                idn['placed'].append({'label': lbl, 'loc': list(loc), 'yaw': yaw,
                                      'mesh': mesh_p, 'mat': mat_path})
                labels[lbl] = a
                L('identity placed %s loc=%s yaw=%s' % (lbl, loc, yaw))
            except Exception as e:
                idn['errors'].append('%s:%r' % (lbl, e))
        out['phases']['identity'] = idn

        # ---- 8. SAVE + COUNTS ----
        try:
            unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
            out['save_dirty'] = True
        except Exception as e:
            out['save_dirty'] = 'fail:%r' % (e,)
        try:
            unreal.EditorLevelLibrary.save_current_level()
            out['save_level'] = True
        except Exception as e:
            out['save_level'] = 'fail:%r' % (e,)
        time.sleep(2.0)
        sub2 = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        actors2 = sub2.get_all_level_actors()
        out['actors_after'] = len(actors2)
        idn_found = sorted(a.get_actor_label() for a in actors2
                           if a.get_actor_label().startswith('IDN_'))
        emv_found = sorted(a.get_actor_label() for a in actors2
                           if a.get_actor_label().startswith('EMSV_'))
        out['idn_after'] = idn_found
        out['emsv_after'] = emv_found
        L('actors_after=%d idn=%d emsv=%d' % (len(actors2), len(idn_found), len(emv_found)))

        errs = []
        if out.get('save_dirty') is not True:
            errs.append('save_dirty')
        if out.get('save_level') is not True:
            errs.append('save_level')
        if len(emv_found) != 5:
            errs.append('emissive count')
        if len(idn_found) < 12:
            errs.append('identity count')
        if not out['phases']['ground'].get('basecolor_ok'):
            errs.append('ground-basecolor')
        if not out['phases']['walls']['concrete'].get('basecolor_ok'):
            errs.append('concrete-basecolor')
        if out['phases']['mega'].get('rebound', 0) != 1:
            errs.append('mega-rebind')
        out['errors'] = errs
        out['status'] = 'OK' if not errs else 'PARTIAL'
    except Exception as e:
        out['fatal'] = repr(e)
        L('FATAL %r' % (e,))
        L(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(out, fh, indent=1)
        L('report: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('STAGE2_DONE status=%s errors=%s' % (out.get('status'), out.get('errors')))


main()