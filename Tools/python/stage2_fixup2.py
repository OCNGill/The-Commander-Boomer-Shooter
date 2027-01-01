"""stage2_fixup2.py — evidence-based repair, round 2.

Evidence from fixup run: connect_material_expressions returns False for EVERY
name combo headless (logged), while connect_material_property works. The a01e745
graph's tiling chain (TexCoord->Mul(16)->sample UVs) was verified editor-side,
so the correct repair is to KEEP that chain and swap the texture PROPERTY on
its existing sample nodes to the fresh MD5-verified T_dist_* imports — no
expression->expression connection needed.

Steps:
1. M_MAT_road: enumerate expressions; find the samples whose texture is
   T_asphalt_03_diff / T_asphalt_03_rough (the original verified-chain nodes);
   swap their texture to T_dist_asphalt_03_diff / T_dist_asphalt_03_rough;
   reconnect MP_BASE_COLOR / MP_ROUGHNESS onto THEM (replacing the pass run's
   unconnected-UV samples); log UV-input connection state before/after via
   get_inputs_for_material_expression; recompile + save.
2. M_MAT_wall_concrete: duplicate M_MAT_wall_2 (asset duplication keeps the
   proven tiling chain; create_asset signature is broken headless), swap its
   diff/rough samples to T_dist_concrete_*, two_sided=True, recompile + save.
3. Assign M_MAT_wall_concrete to BO_Wall_N/S/E/W slot 0; save level.
Zero deletions; v7 lighting frozen; no C++.

Run: UnrealEditor-Cmd.exe <uproject> -run=pythonscript
     -script=Tools/python/stage2_fixup2.py -nullrhi -unattended -nosplash
     -NoSound -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json
import time
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'stage2_fixup2.json')
PLY_MAT = '/Game/Plymouth/Materials'
TEX_DIST = '/Game/Textures/District'
FLAT_WALLS = ('BO_Wall_N', 'BO_Wall_S', 'BO_Wall_E', 'BO_Wall_W')


def L(m):
    unreal.log('[STAGE2FIX2] ' + str(m))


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


def tex_name_of(expr):
    try:
        t = expr.get_editor_property('texture')
        return t.get_name() if t else ''
    except Exception:
        return ''


def find_samples(mat, log):
    mel = unreal.MaterialEditingLibrary
    samples = []
    try:
        exprs = mel.get_material_expressions(mat)
    except Exception as e:
        log.append('get_material_expressions FAIL %r' % (e,))
        return samples
    for e in exprs:
        try:
            cls = e.get_class().get_name()
        except Exception:
            cls = ''
        if 'TextureSample' in cls:
            samples.append(e)
    log.append('expression scan: %d total, %d TextureSample: %s' %
               (len(list(exprs)), len(samples),
                [(s.get_name(), tex_name_of(s)) for s in samples]))
    return samples


def input_state(mel, expr, log, tag):
    """Log the input-connection state of a node (evidence)."""
    try:
        inputs = mel.get_inputs_for_material_expression(expr)
        for i in inputs:
            try:
                iname = i.get_name() if hasattr(i, 'get_name') else str(i)
            except Exception:
                iname = '?'
            try:
                oname = mel.get_input_node_output_name_for_material_expression(expr, i)
            except Exception:
                oname = 'n/a'
            log.append('%s input %s <- %r' % (tag, iname, oname))
    except Exception as e:
        log.append('%s input-state FAIL %r' % (tag, e))


def connect_prop(mel, expr, prop_name, outs_try, log):
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        return False
    for o in outs_try:
        try:
            r = mel.connect_material_property(expr, o, prop)
            log.append('connect_prop %s.%s -> %s ret=%r' % (expr.get_name(), o, prop_name, r))
            if r:
                return True
        except Exception as e:
            log.append('connect_prop %s.%s -> %s EXC=%r' % (expr.get_name(), o, prop_name, e))
    return False


def swap_and_rewire(mat_path, old_diff_name, old_rough_name,
                    new_diff_path, new_rough_path, log, out_row):
    mat = load_a(mat_path)
    if mat is None:
        out_row['error'] = 'load-fail %s' % mat_path
        return False
    mel = unreal.MaterialEditingLibrary
    samples = find_samples(mat, log)
    old_ds = old_rs = None
    for s in samples:
        tn = tex_name_of(s)
        if tn == old_diff_name:
            old_ds = s
        elif tn == old_rough_name:
            old_rs = s
    out_row['found_ds'] = old_ds.get_name() if old_ds else None
    out_row['found_rs'] = old_rs.get_name() if old_rs else None
    if (old_ds is None or old_rs is None) and len(samples) >= 2:
        # fallback: first two samples by name (diff then rough by convention)
        samples.sort(key=lambda s: s.get_name())
        old_ds = old_ds or samples[0]
        old_rs = old_rs or samples[1]
        log.append('fallback sample pick: %s / %s' %
                   (old_ds.get_name(), old_rs.get_name()))
        out_row['found_ds'] = old_ds.get_name()
        out_row['found_rs'] = old_rs.get_name()
    if old_ds is None or old_rs is None:
        out_row['error'] = 'original-chain samples not found'
        return False
    input_state(mel, old_ds, log, 'ds-BEFORE')
    input_state(mel, old_rs, log, 'rs-BEFORE')
    new_diff = load_a(new_diff_path)
    new_rough = load_a(new_rough_path)
    out_row['swapped'] = {}
    if new_diff is not None:
        out_row['swapped']['diff'] = sset(old_ds, 'texture', new_diff)
    if new_rough is not None:
        out_row['swapped']['rough'] = sset(old_rs, 'texture', new_rough)
    out_row['basecolor'] = connect_prop(mel, old_ds, 'MP_BASE_COLOR',
                                        ('RGB', 'Color', 'Out'), log)
    out_row['roughness'] = connect_prop(mel, old_rs, 'MP_ROUGHNESS',
                                        ('RGB', 'R', 'Color'), log)
    input_state(mel, old_ds, log, 'ds-AFTER')
    input_state(mel, old_rs, log, 'rs-AFTER')
    for fn in ('recompile_material', 'recompile_material_attributes'):
        f = getattr(mel, fn, None)
        if f:
            try:
                f(mat)
                out_row['recompile'] = fn
                break
            except Exception:
                continue
    try:
        mat.modify()
    except Exception:
        pass
    try:
        unreal.EditorAssetLibrary.save_asset(mat_path, only_if_is_dirty=False)
        out_row['saved'] = True
    except Exception as e:
        out_row['saved'] = 'fail:%r' % (e,)
    return out_row.get('basecolor') and out_row.get('roughness')


def main():
    out = {'status': 'FAIL', 'connect_log': [], 'road': {}, 'concrete': {}}
    mel = unreal.MaterialEditingLibrary
    log = out['connect_log']
    try:
        # ---- 1. M_MAT_road: texture-swap on the verified tiling chain ----
        ok_road = swap_and_rewire('%s/M_MAT_road' % PLY_MAT,
                                  'T_asphalt_03_diff', 'T_asphalt_03_rough',
                                  '%s/T_dist_asphalt_03_diff' % TEX_DIST,
                                  '%s/T_dist_asphalt_03_rough' % TEX_DIST,
                                  log, out['road'])
        L('road: found_ds=%s found_rs=%s basecolor=%s roughness=%s saved=%s' %
          (out['road'].get('found_ds'), out['road'].get('found_rs'),
           out['road'].get('basecolor'), out['road'].get('roughness'),
           out['road'].get('saved')))

        # ---- 2. M_MAT_wall_concrete via duplication ----
        conc_path = '%s/M_MAT_wall_concrete' % PLY_MAT
        if unreal.EditorAssetLibrary.does_asset_exist(conc_path):
            out['concrete']['existed'] = True
        else:
            dup = False
            try:
                unreal.EditorAssetLibrary.duplicate_asset(
                    '%s/M_MAT_wall_2' % PLY_MAT, conc_path)
                dup = True
                out['concrete']['duplicated_from'] = 'M_MAT_wall_2'
            except Exception as e:
                log.append('duplicate_asset FAIL %r' % (e,))
            if not dup:
                try:
                    unreal.AssetToolsHelpers.get_asset_tools().duplicate_assets(
                        ['%s/M_MAT_wall_2' % PLY_MAT], PLY_MAT)
                    # duplicate_assets names it M_MAT_wall_2 in dest — rename check
                    out['concrete']['dup_assets_tried'] = True
                except Exception as e:
                    log.append('duplicate_assets FAIL %r' % (e,))
            out['concrete']['exists_now'] = \
                unreal.EditorAssetLibrary.does_asset_exist(conc_path)
        if unreal.EditorAssetLibrary.does_asset_exist(conc_path):
            ok_conc = swap_and_rewire(conc_path,
                                      'T_wood_planks_diff', 'T_wood_planks_rough',
                                      '%s/T_dist_concrete_diff' % TEX_DIST,
                                      '%s/T_dist_concrete_rough' % TEX_DIST,
                                      log, out['concrete'])
            conc = load_a(conc_path)
            if conc is not None:
                out['concrete']['two_sided_set'] = sset(conc, 'two_sided', True)
                try:
                    unreal.EditorAssetLibrary.save_asset(conc_path, only_if_is_dirty=False)
                except Exception:
                    pass
            L('concrete: basecolor=%s roughness=%s saved=%s two_sided=%s' %
              (out['concrete'].get('basecolor'), out['concrete'].get('roughness'),
               out['concrete'].get('saved'), out['concrete'].get('two_sided_set')))

            # ---- 3. assign to the flat arena walls ----
            try:
                unreal.EditorLevelLibrary.load_level(MAP)
            except Exception:
                unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
            time.sleep(5.0)
            sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
            assigned = []
            for a in sub.get_all_level_actors():
                try:
                    lbl = a.get_actor_label()
                except Exception:
                    continue
                if lbl in FLAT_WALLS:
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
        if not ok_road:
            errs.append('road')
        if not out['concrete'].get('basecolor'):
            errs.append('concrete-basecolor')
        if len(out['concrete'].get('assigned', [])) != 4:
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
    L('STAGE2FIX2_DONE status=%s errors=%s' % (out.get('status'), out.get('errors')))


main()