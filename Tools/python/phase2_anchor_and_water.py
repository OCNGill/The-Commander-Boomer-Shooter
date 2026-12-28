"""phase2_anchor_and_water.py — KEEP+ANCHOR doctrine leg (Commander seed-prompt default).

Does NOT delete gameplay. Four moves, all idempotent (label guards):
  1. Live inventory of every BO_/PU_ actor (marker lines — measured, not assumed).
  2. Placeholder sweep: any BO_/PU_ actor still on DefaultMaterial/WorldGridMaterial
     gets a role material (pit->asphalt, pillar->brick, other->plaster). r043 already
     fixed the known pillar/pit set; this catches anything left.
  3. Anchoring the "floating monolith" reads:
       - corbel brackets under BO_PillarStep_1/2/3 (brick) — steps touch the pillar
         but their undersides read black/floating; brackets make them look carried.
       - stone plinth base under BO_Platform_NE (mossy seawall) — plinth skirt at grade.
       - quay strip along the west wall (mossy) — harbor-side walkway.
  4. Harbor water plane west of the arena (existing M_MAT_water; fallback creates a
     deep-blue parameter material). West = INFERRED harbor side pending the Commander's
     plymouth_map_design orientation; one actor, trivially movable.

Spawn/mesh/scale/label pattern: proven path from ensure_base_geometry.py
(spawn_actor_from_class + static_mesh_component.set_static_mesh + set_actor_scale3d).
Material set: comp.set_material(0, mat) (proven in fix_pillar_pit_mats.py).
Save: save_dirty_packages(True, True) with save_current_level fallback.

Run:
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
    -script=Tools/python/phase2_anchor_and_water.py -nullrhi -unattended \
    -nosplash -NoSound -stdout -FullStdOutLogOutput
"""
import os
import json
import time
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'phase2_anchor_water_report.json')

CUBE = '/Engine/BasicShapes/Cube.Cube'
PLANE = '/Engine/BasicShapes/Plane.Plane'

M_BRICK = '/Game/Plymouth/Materials/M_MAT_building_brick'
M_MOSSY = '/Game/Plymouth/Materials/M_MAT_seawall_mossy'
M_PLASTER = '/Game/Plymouth/Materials/M_MAT_building_plaster'
M_ROAD = '/Game/Plymouth/Materials/M_MAT_road'
M_WATER_EXISTING = '/Game/Plymouth/Materials/M_MAT_water'
MAT_DIR = '/Game/Plymouth/Materials'


def L(m):
    unreal.log('[ANCHOR] ' + str(m))


out = {'inventory': [], 'sweep': [], 'placed': [], 'skipped': [],
       'water_mat': None, 'saved': False, 'status': 'FAIL'}

try:
    # ── Load map (async-safe: request, tick, re-fetch subsystem) ──────────────
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    L('map load requested: %s' % MAP)
    time.sleep(4.0)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = sub.get_all_level_actors()
    L('actors after load: %d' % len(actors))
    if len(actors) < 40:
        L('WARN: actor count suspiciously low — wrong world? aborting without save')
        out['status'] = 'FAIL-WORLD'
        raise SystemExit

    labels = {}
    for a in actors:
        try:
            labels[a.get_actor_label()] = a
        except Exception:
            continue

    def comp_of(a):
        try:
            return a.get_component_by_class(unreal.StaticMeshComponent)
        except Exception:
            try:
                return a.static_mesh_component
            except Exception:
                return None

    def mat0_name(a):
        c = comp_of(a)
        if c is None:
            return ''
        try:
            m = c.get_material(0)
            return m.get_name() if m else ''
        except Exception:
            return ''

    # ── 1. Live inventory ────────────────────────────────────────────────────
    for lbl in sorted(labels):
        if not (lbl.startswith('BO_') or lbl.startswith('PU_')):
            continue
        a = labels[lbl]
        loc = a.get_actor_location()
        c = comp_of(a)
        mesh = ''
        if c is not None:
            try:
                sm = c.static_mesh
                mesh = sm.get_name() if sm else ''
            except Exception:
                pass
        rec = {'label': lbl, 'loc': [round(loc.x), round(loc.y), round(loc.z)],
               'mesh': mesh, 'mat0': mat0_name(a)}
        out['inventory'].append(rec)
        L('INV %s loc=%s mesh=%s mat0=%s' % (lbl, rec['loc'], mesh, rec['mat0']))

    # ── 2. Placeholder sweep ─────────────────────────────────────────────────
    for lbl, a in sorted(labels.items()):
        if not lbl.startswith(('BO_', 'PU_')):
            continue
        m0 = mat0_name(a)
        if m0 not in ('DefaultMaterial', 'WorldGridMaterial'):
            continue
        if 'Pit' in lbl:
            target = M_ROAD
        elif 'Pillar' in lbl:
            target = M_BRICK
        else:
            target = M_PLASTER
        mat = unreal.EditorAssetLibrary.load_asset(target)
        c = comp_of(a)
        if mat is None or c is None:
            out['sweep'].append({'label': lbl, 'fail': 'mat/comp None'})
            L('SWEEP FAIL %s' % lbl)
            continue
        try:
            c.set_material(0, mat)
            out['sweep'].append({'label': lbl, 'from': m0, 'to': target})
            L('SWEEP %s %s -> %s' % (lbl, m0, target))
        except Exception as e:
            out['sweep'].append({'label': lbl, 'fail': repr(e)})
            L('SWEEP FAIL %s %r' % (lbl, e))

    # ── 3. Anchoring geometry ────────────────────────────────────────────────
    def spawn_box(mesh_path, loc, scale, mat_path, label):
        if label in labels:
            out['skipped'].append(label)
            L('skip (already present) %s' % label)
            return labels[label]
        mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
        if not mesh:
            L('MISSING MESH ' + mesh_path)
            out['placed'].append({'label': label, 'fail': 'missing mesh'})
            return None
        a = sub.spawn_actor_from_class(
            unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator())
        if not a:
            L('SPAWN FAILED ' + label)
            out['placed'].append({'label': label, 'fail': 'spawn NULL'})
            return None
        try:
            a.static_mesh_component.set_static_mesh(mesh)
        except Exception as exc:
            L('ASSIGN FAILED %s: %r' % (label, exc))
            out['placed'].append({'label': label, 'fail': repr(exc)})
            return None
        a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_label(label)
        if mat_path:
            mat = unreal.EditorAssetLibrary.load_asset(mat_path)
            if mat:
                try:
                    a.static_mesh_component.set_material(0, mat)
                except Exception as exc:
                    L('MAT FAILED %s: %r' % (label, exc))
            else:
                L('MAT MISSING %s' % mat_path)
        labels[label] = a
        out['placed'].append({'label': label, 'loc': list(loc), 'scale': list(scale),
                              'mat': mat_path})
        L('placed %s loc=%s scale=%s mat=%s' % (label, loc, scale, mat_path))
        return a

    # 3a. Corbel brackets under each pillar step (toward the pillar axis)
    pillar = labels.get('BO_Pillar_Center')
    px, py = 0.0, 0.0
    if pillar is not None:
        ploc = pillar.get_actor_location()
        px, py = ploc.x, ploc.y
    import math
    for i in (1, 2, 3):
        step = labels.get('BO_PillarStep_%d' % i)
        if step is None:
            L('WARN BO_PillarStep_%d not found — corbels skipped' % i)
            continue
        sloc = step.get_actor_location()
        dx, dy = px - sloc.x, py - sloc.y
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist          # toward pillar
        perpx, perpy = -uy, ux                 # perpendicular
        for tag, off in (('A', 45.0), ('B', -45.0)):
            bx = sloc.x + ux * 55.0 + perpx * off
            by = sloc.y + uy * 55.0 + perpy * off
            bz = sloc.z - 45.0
            spawn_box(CUBE, (round(bx), round(by), round(bz)), (0.8, 0.8, 0.9),
                      M_BRICK, 'BO_Anchor_Step%d_%s' % (i, tag))

    # 3b. Stone plinth under BO_Platform_NE (footprint measured live)
    plat = labels.get('BO_Platform_NE')
    if plat is not None:
        ploc = plat.get_actor_location()
        try:
            pscale = plat.get_actor_scale3d()
            sx, sy = pscale.x, pscale.y
        except Exception:
            # fallback: Dec-17 dump values (Cube_PlyCover scale [8,8,5])
            sx, sy = 8.0, 8.0
            L('WARN get_actor_scale3d unavailable — using dump scale 8,8')
        # engine cube = 100uu; footprint = scale*100 per side
        fw = sx * 100.0 + 80.0
        fd = sy * 100.0 + 80.0
        spawn_box(CUBE, (round(ploc.x), round(ploc.y), 40),
                  (round(fw / 100.0, 2), round(fd / 100.0, 2), 0.8),
                  M_MOSSY, 'BO_Anchor_Platform_Base')
    else:
        L('WARN BO_Platform_NE not found — plinth skipped')

    # 3c. Quay strip along the west wall (harbor side)
    spawn_box(CUBE, (-2150, 0, 40), (2.5, 40.0, 1.6), M_MOSSY, 'BO_Anchor_Quay_W')

    # ── 4. Harbor water plane ────────────────────────────────────────────────
    water_mat = unreal.EditorAssetLibrary.load_asset(M_WATER_EXISTING)
    if water_mat is None:
        L('M_MAT_water not loadable — creating M_Water_Harbor fallback')
        try:
            tools = unreal.AssetToolsHelpers.get_asset_tools()
            water_mat = tools.create_asset('M_Water_Harbor', MAT_DIR,
                                           unreal.Material, unreal.MaterialFactoryNew())
            mel = unreal.MaterialEditingLibrary
            vp = mel.create_material_expression(water_mat,
                                                unreal.MaterialExpressionVectorParameter,
                                                -400, 0)
            vp.set_editor_property('default_color',
                                   unreal.LinearColor(0.02, 0.07, 0.11, 1.0))
            rp = mel.create_material_expression(water_mat,
                                                unreal.MaterialExpressionVectorParameter,
                                                -400, -200)
            rp.set_editor_property('default_color',
                                   unreal.LinearColor(0.08, 0.08, 0.08, 1.0))
            for expr, prop, outs in ((vp, 'MP_BASE_COLOR', ('Color', 'RGB', '')),
                                     (rp, 'MP_ROUGHNESS', ('Color', 'RGB', ''))):
                p = getattr(unreal.MaterialProperty, prop, None)
                if p is None:
                    continue
                for o in outs:
                    try:
                        if mel.connect_material_property(expr, o, p):
                            break
                    except Exception:
                        continue
            unreal.EditorAssetLibrary.save_asset(
                '%s/M_Water_Harbor' % MAT_DIR, only_if_is_dirty=False)
        except Exception as e:
            L('water fallback create fail: %r' % e)
            water_mat = None
    out['water_mat'] = water_mat.get_name() if water_mat else None
    spawn_box(PLANE, (-4100, 0, -40), (42.0, 62.0, 1.0),
              M_WATER_EXISTING if water_mat and water_mat.get_name() == 'M_MAT_water'
              else '%s/M_Water_Harbor' % MAT_DIR if water_mat else None,
              'BO_Water_Harbor')

    # ── Save ─────────────────────────────────────────────────────────────────
    try:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        out['saved'] = True
        L('save_dirty_packages OK')
    except Exception as e:
        L('save_dirty_packages fail %r — trying save_current_level' % e)
        try:
            unreal.EditorLevelLibrary.save_current_level()
            out['saved'] = True
            L('save_current_level OK')
        except Exception as e2:
            out['save_err'] = repr(e2)
            L('SAVE FAILED: %r' % e2)

    placed_n = len([p for p in out['placed'] if 'fail' not in p])
    expected = 9  # 6 corbels + plinth + quay + water
    out['status'] = 'OK' if (out['saved'] and placed_n + len(out['skipped']) >= expected) else 'PARTIAL'
    out['summary'] = ('RESULT placed=%d skipped=%d swept=%d expected=%d saved=%s'
                      % (placed_n, len(out['skipped']), len(out['sweep']),
                         expected, out['saved']))
    L(out['summary'])

except Exception as e:
    out['error'] = repr(e)
    L('FATAL %r' % e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(out, f, indent=2)
    L('report written %s' % REPORT)
except Exception as e:
    L('report write fail %r' % e)
