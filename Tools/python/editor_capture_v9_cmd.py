"""editor_capture_v9_cmd.py — MAIN-proven COMMANDLET route for the v9 district capture.

Why this exists: the full GUI editor crashes on Main under SSH (D3D12RHI in
FFXFrameInterpolationSlateRenderer::CreateViewport — FSR slate viewport, exit 3).
The commandlet route (-run=pythonscript, NO -nullrhi so the real RHI renders) is
the proven Main pattern (stage2_verify rc=0) and carries the synchronous
CaptureScene lifecycle proven by ue_rebind_and_shots.py (CaptureSceneDeferred
never fires in a commandlet; inline RT reads hit uninitialised memory).

Captures eight 1280x720 views of M_Blockout01 (4 proven harbor/district anchors
+ 4 targeting the stage-2 material work) into
CommandCenter/outputs/nightshift/main_shots/v9_district_tex_shots/ and writes
Docs/generated/editor_captures_v9.json. Map guard: umap hashed at start,
restored byte-for-byte at exit if anything touched it.
"""
import os
import sys
import json
import time
import shutil
import hashlib
import atexit
import traceback

import unreal

REPO = os.environ.get('UE_REPO', r'C:/Users/steph/boomer_evening/repo')
REPO = REPO.replace('\\', '/')
OUT = os.path.join(REPO, 'CommandCenter', 'outputs', 'nightshift',
                   'main_shots', 'v9_district_tex_shots')
REPORT = os.path.join(REPO, 'Docs', 'generated', 'editor_captures_v9.json')
MAP = '/Game/Maps/M_Blockout01'
UMAP = os.path.join(REPO, 'Content', 'Maps', 'M_Blockout01.umap')
os.makedirs(OUT, exist_ok=True)

W, H = 1280, 720
CLEAR = unreal.LinearColor(0.30, 0.40, 0.55, 1.0)

# (name, location, pitch, yaw, fov) — 4 proven anchors + 4 stage-2 targets
VIEWS = [
    ('HARBOR_01_wide', (-3900, 0, 600), -10.0, 30.0, 90.0),
    ('LIGHTHOUSE_02', (-2850, 1050, 280), 4.0, 129.0, 45.0),
    ('DOCK_QUAY_03', (-2150, -1600, 300), -14.0, 117.0, 60.0),
    ('DISTRICT_04_anchors', (1600, -1600, 700), -14.0, 135.0, 65.0),
    ('LAMPHEAD_05_e', (1150, 620, 340), -7.0, 41.0, 50.0),
    ('IDN_STRIP_06_dock', (-2850, 450, 200), -5.0, 129.0, 60.0),
    ('GROUND_07_road', (0, -600, 180), -30.0, 90.0, 75.0),
    ('PLATFORM_08_ne', (1000, 400, 300), -8.0, 44.0, 70.0),
]


def L(m):
    unreal.log('[V9CAP] ' + str(m))


def sset(obj, name, value):
    try:
        obj.set_editor_property(name, value)
        return True
    except Exception:
        try:
            setattr(obj, name, value)
            return True
        except Exception as e:
            L('sset %s failed: %r' % (name, e))
            return False


def rlib():
    for n in ('KismetRenderingLibrary', 'RenderingLibrary'):
        c = getattr(unreal, n, None)
        if c is not None:
            return c
    return None


def rl_call(fn_names, *args):
    rl = rlib()
    if rl is None:
        return None
    for fn in fn_names:
        f = getattr(rl, fn, None)
        if f is None:
            continue
        try:
            return f(*args)
        except Exception as e:
            L('rl_call %s failed: %r' % (fn, e))
            return None
    return None


def write_json(path, obj):
    try:
        d = os.path.dirname(path)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        with open(path, 'w') as f:
            json.dump(obj, f, indent=2, sort_keys=True, default=str)
        L('wrote ' + path)
    except Exception as e:
        L('write_json failed %r' % (e,))


# ---- map guard: hash + byte-restore ----------------------------------------
_UMAP_BAK = UMAP + '.v9guard.bak'


def _hash(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


_UMAP_HASH0 = _hash(UMAP) if os.path.isfile(UMAP) else None
if _UMAP_HASH0:
    shutil.copy2(UMAP, _UMAP_BAK)


def _guard_exit():
    try:
        if _UMAP_HASH0 and os.path.isfile(UMAP):
            if _hash(UMAP) != _UMAP_HASH0:
                shutil.copy2(_UMAP_BAK, UMAP)
                L('MAP GUARD: umap restored byte-for-byte')
            else:
                L('MAP GUARD: umap unchanged')
        if os.path.isfile(_UMAP_BAK):
            os.remove(_UMAP_BAK)
    except Exception as e:
        L('guard exit failed %r' % (e,))


atexit.register(_guard_exit)

# ---- main -------------------------------------------------------------------
report = {'status': 'FAIL', 'views': [], 'actor_count': -1,
          'map': MAP, 'umap_sha256_start': _UMAP_HASH0}
try:
    L('loading %s' % MAP)
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    time.sleep(6.0)
    world = unreal.EditorLevelLibrary.get_editor_world()
    if world is None:
        raise SystemExit('no world after load')
    L('world: %s' % world.get_name())
    subs = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    try:
        actors = unreal.EditorLevelLibrary.get_all_level_actors()
        report['actor_count'] = len(actors)
    except Exception:
        pass

    ok_count = 0
    for name, loc, pitch, yaw, fov in VIEWS:
        v = {'view': name, 'ok': False,
             'camera': {'loc': list(loc), 'pitch': pitch, 'yaw': yaw, 'fov': fov}}
        try:
            rt = rl_call(('create_render_target_2d', 'create_render_target2d'),
                         world, W, H,
                         unreal.TextureRenderTargetFormat.RTF_RGBA8, CLEAR)
            if rt is None:
                v['note'] = 'render target creation failed'
                report['views'].append(v)
                continue
            cam_loc = unreal.Vector(loc[0], loc[1], loc[2])
            cap_actor = actor_sub.spawn_actor_from_class(
                unreal.SceneCapture2D, cam_loc,
                unreal.Rotator(pitch, yaw, 0.0))
            if cap_actor is None:
                v['note'] = 'SceneCapture2D spawn failed'
                report['views'].append(v)
                continue
            cap_actor.set_actor_label('V9CAP_' + name)
            cap = None
            try:
                lst = cap_actor.get_component_by_class(unreal.SceneCaptureComponent2D)
                cap = lst[0] if lst else None
            except Exception:
                cap = None
            if cap is None:
                try:
                    cap = cap_actor.capture_component2d
                except Exception:
                    cap = None
            if cap is None:
                v['note'] = 'no capture component'
                actor_sub.destroy_actor(cap_actor)
                report['views'].append(v)
                continue
            sset(cap, 'texture_target', rt)
            try:
                sset(cap, 'capture_source',
                     unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
            except Exception:
                pass
            sset(cap, 'fov_angle', fov)
            for pn in ('b_capture_every_frame', 'capture_every_frame'):
                if sset(cap, pn, False):
                    break
            time.sleep(1.5)
            try:
                cap.capture_scene()
                v['captured'] = True
            except Exception as e:
                v['note'] = 'capture_scene failed %r' % (e,)
            png = name + '.png'
            full = os.path.join(OUT, png)
            rl_call(('export_render_target',), world, rt, full)
            if not os.path.isfile(full) or os.path.getsize(full) < 2000:
                rl_call(('export_render_target',), world, rt, OUT, png)
            p = full
            v['png'] = png
            v['png_written'] = os.path.isfile(p)
            v['png_bytes'] = os.path.getsize(p) if v['png_written'] else 0
            v['ok'] = bool(v['png_written'] and v['png_bytes'] > 2000)
            v['note'] = v.get('note') or ('' if v['ok'] else 'png missing or trivial')
            L('%s ok=%s bytes=%s' % (name, v['ok'], v['png_bytes']))
            try:
                actor_sub.destroy_actor(cap_actor)
            except Exception:
                pass
        except Exception as e:
            v['note'] = 'exception %r' % (e,)
            v['traceback'] = traceback.format_exc()[-1200:]
            L('%s exception %r' % (name, e))
        report['views'].append(v)
        ok_count += 1 if v['ok'] else 0

    report['ok_views'] = ok_count
    report['status'] = 'OK' if ok_count == len(VIEWS) else 'PARTIAL'
    write_json(REPORT, report)
    L('DONE status=%s ok=%d/%d' % (report['status'], ok_count, len(VIEWS)))
except SystemExit as e:
    report['note'] = str(e)
    write_json(REPORT, report)
    L('FATAL %s' % e)
except Exception as e:
    report['note'] = 'exception %r' % (e,)
    report['traceback'] = traceback.format_exc()[-1500:]
    write_json(REPORT, report)
    L('FATAL %r' % (e,))
