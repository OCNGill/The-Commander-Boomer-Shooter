"""stage2_fixup.py — repair the two PARTIAL outcomes of stage2_material_pass.

1. M_MAT_road UV-tiling chain: the pass run's expression->expression connects
   logged FAIL (ambiguous: connect_material_expressions raw return unlogged).
   This run builds a fresh tc->mul(16)->const chain + fresh diff/rough samples
   on T_dist_asphalt_03_* and reconnects BaseColor/Roughness, logging RAW
   return values + exceptions for every connect (evidence either way).
2. M_MAT_wall_concrete: create_asset needs asset_class (pos 3) in 5.8 —
   create with unreal.Material, build the 8x tiled concrete graph, two_sided,
   assign to BO_Wall_N/S/E/W slot 0.
Also dumps the MaterialEditingLibrary API surface for the record.

Run: UnrealEditor-Cmd.exe <uproject> -run=pythonscript
     -script=Tools/python/stage2_fixup.py -nullrhi -unattended -nosplash
     -NoSound -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json
import time
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'stage2_fixup.json')
PLY_MAT = '/Game/Plymouth/Materials'
TEX_DIST = '/Game/Textures/District'


def L(m):
    unreal.log('[STAGE2FIX] ' + str(m))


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


def conn2(mel, src, so_list, tgt, ti_list, log, tag):
    """Connect with RAW return-value logging. Returns (so, ti) on truthy."""
    for so in so_list:
        for ti in ti_list:
            try:
                r = mel.connect_material_expressions(src, so, tgt, ti)
                log.append('%s: %s.%s->%s.%s ret=%r' %
                           (tag, src.get_name(), so, tgt.get_name(), ti, r))
                if r:
                    return so, ti
            except Exception as e:
                log.append('%s: %s.%s->%s.%s EXC=%r' %
                           (tag, src.get_name(), so, tgt.get_name(), ti, e))
    return None, None


def connect_prop(mel, expr, prop_name, outs_try, log):
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        log.append('%s: no-prop' % prop_name)
        return False
    outs = []
    try:
        outs = list(mel.get_material_expression_output_names(expr))
    except Exception:
        pass
    for o in [c for c in outs_try if c in outs] + [c for c in outs_try if c not in outs]:
        try:
            r = mel.connect_material_property(expr, o, prop)
            log.append('%s: expr.%s -> %s ret=%r' % (prop_name, o, prop_name, r))
            if r:
                return True
        except Exception as e:
            log.append('%s: expr.%s -> %s EXC=%r' % (prop_name, o, prop_name, e))
    return False


def build_chain(mat, diff_path, rough_path, tile_n, log):
    """Fresh TexCoord->Mul(tile)->samples(diff/rough)->props. Raw logging."""
    mel = unreal.MaterialEditingLibrary
    ok = {'diff': False, 'rough': False}
    dtex = load_a(diff_path)
    if dtex is None:
        log.append('diff-load-FAIL:%s' % diff_path)
        return ok
    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -1500, -200)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1300, -200)
    const = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1300, 20)
    sset(const, 'r', float(tile_n))
    sset(const, 'vector', unreal.LinearColor(tile_n, tile_n, tile_n, 1.0))
    conn2(mel, tc, ['Out', 'TexCoord'], mul, ['A', 'InputA'], log, 'tc->mul')
    conn2(mel, const, ['Out', 'Result'], mul, ['B', 'InputB'], log, 'const->mul')
    ds = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, -200)
    sset(ds, 'texture', dtex)
    conn2(mel, mul, ['Out', 'Result'], ds, ['UVs', 'UV', 'Coordinates'], log, 'mul->dsUV')
    ok['diff'] = connect_prop(mel, ds, 'MP_BASE_COLOR', ('RGB', 'Color', 'Out'), log)
    rtex = load_a(rough_path)
    if rtex is not None:
        rs = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, 120)
        sset(rs, 'texture', rtex)
        conn2(mel, mul, ['Out', 'Result'], rs, ['UVs', 'UV', 'Coordinates'], log, 'mul->rsUV')
        ok['rough'] = connect_prop(mel, rs, 'MP_ROUGHNESS', ('RGB', 'R', 'Color'), log)
    else:
        log.append('rough-load-FAIL:%s' % rough_path)
    return ok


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


def main():
    out = {'status': 'FAIL', 'connect_log': [], 'api': []}
    mel = unreal.MaterialEditingLibrary
    try:
        # API surface for the record
        try:
            out['api'] = sorted(n for n in dir(mel)
                                if ('express' in n.lower() or 'connect' in n.lower()))
            L('mel api: %s' % out['api'])
        except Exception:
            pass

        # ---- 1. M_MAT_road: fresh tiled chain on T_dist asphalt ----
        road_path = '%s/M_MAT_road' % PLY_MAT
        road = load_a(road_path)
        if road is None:
            out['road'] = 'load-fail'
        else:
            ok = build_chain(road, '%s/T_dist_asphalt_03_diff' % TEX_DIST,
                             '%s/T_dist_asphalt_03_rough' % TEX_DIST, 16,
                             out['connect_log'])
            out['road'] = {'chain': ok, 'recompile': recompile(road)}
            try:
                road.modify()
            except Exception:
                pass
            try:
                unreal.EditorAssetLibrary.save_asset(road_path, only_if_is_dirty=False)
                out['road']['saved'] = True
            except Exception as e:
                out['road']['saved'] = 'fail:%r' % (e,)
            L('road chain diff=%s rough=%s saved=%s' %
              (ok['diff'], ok['rough'], out['road']['saved']))

        # ---- 2. M_MAT_wall_concrete ----
        conc_path = '%s/M_MAT_wall_concrete' % PLY_MAT
        conc = load_a(conc_path)
        if conc is None:
            try:
                conc = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                    conc_path, unreal.MaterialFactoryNew(), unreal.Material)
                out['concrete'] = {'created': True}
            except Exception as e:
                out['concrete'] = {'create-fail': repr(e)}
                conc = None
        if conc is not None:
            sset(conc, 'two_sided', True)
            ok = build_chain(conc, '%s/T_dist_concrete_diff' % TEX_DIST,
                             '%s/T_dist_concrete_rough' % TEX_DIST, 8,
                             out['connect_log'])
            out['concrete']['chain'] = ok
            out['concrete']['recompile'] = recompile(conc)
            try:
                conc.modify()
            except Exception:
                pass
            try:
                unreal.EditorAssetLibrary.save_asset(conc_path, only_if_is_dirty=False)
                out['concrete']['saved'] = True
            except Exception as e:
                out['concrete']['saved'] = 'fail:%r' % (e,)
            L('concrete chain diff=%s saved=%s' % (ok['diff'], out['concrete'].get('saved')))

            # ---- 3. assign to the flat arena walls ----
            assigned = []
            try:
                unreal.EditorLevelLibrary.load_level(MAP)
            except Exception:
                unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
            time.sleep(5.0)
            sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
            for a in sub.get_all_level_actors():
                try:
                    lbl = a.get_actor_label()
                except Exception:
                    continue
                if lbl in ('BO_Wall_N', 'BO_Wall_S', 'BO_Wall_E', 'BO_Wall_W'):
                    comp = None
                    try:
                        comp = a.static_mesh_component
                    except Exception:
                        pass
                    if comp is None:
                        try:
                            lst = a.get_component_by_class(unreal.StaticMeshComponent)
                            comp = lst[0] if lst else None
                        except Exception:
                            comp = None
                    if comp is None:
                        out['concrete'].setdefault('assign_fail', []).append(lbl + ':no-comp')
                        continue
                    before = ''
                    try:
                        m0 = comp.get_material(0)
                        before = m0.get_name() if m0 else '<none>'
                    except Exception:
                        pass
                    try:
                        comp.set_material(0, conc)
                        assigned.append({'label': lbl, 'before': before,
                                         'after': 'M_MAT_wall_concrete'})
                        L('wall %s %s -> M_MAT_wall_concrete' % (lbl, before))
                    except Exception as e:
                        out['concrete'].setdefault('assign_fail', []).append(
                            '%s:%r' % (lbl, e))
            out['concrete']['assigned'] = assigned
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

        errs = []
        if not out.get('road', {}).get('chain', {}).get('diff'):
            errs.append('road-basecolor')
        if not out.get('concrete', {}).get('chain', {}).get('diff'):
            errs.append('concrete-basecolor')
        if len(out.get('concrete', {}).get('assigned', [])) != 4:
            errs.append('wall-assign')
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
    L('STAGE2FIX_DONE status=%s errors=%s' % (out.get('status'), out.get('errors')))


main()