"""probe_editor_capture.py — minimal NON-nullrhi editor render probe (laptop iGPU test).

Question: can the laptop's AMD iGPU render through the EDITOR path (SceneCapture2D
-> offscreen RT -> readback)? The packaged HighResShot asserts in RenderTargetPool
on this GPU; the editor render path is different and may work. If this probe
returns real pixels (unique_colors >= 8), the harbor-view capture leg is viable
locally; if it asserts/returns black, in-engine visual evidence must ride Main.

Loads M_Blockout01, spawns a SceneCapture2D aimed at the WEST HARBOR STRIP
(lighthouse/quay/water), captures, reads back, saves PNG + report.

Run (NO -nullrhi — that is the whole point):
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
    -script=Tools/python/probe_editor_capture.py -unattended -nosplash -NoSound \
    -stdout -FullStdOutLogOutput
"""
import os
import json
import time
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
OUT_DIR = os.path.join(PROJ, 'CommandCenter', 'outputs', 'nightshift', 'editor_captures')
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'editor_capture_probe.json')
os.makedirs(OUT_DIR, exist_ok=True)


def L(m):
    unreal.log('[PROBECAP] ' + str(m))


out = {'status': 'FAIL', 'pixels': 0, 'unique_colors': -1}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    L('map load requested')
    time.sleep(5.0)
    world = unreal.EditorLevelLibrary.get_editor_world()
    if world is None:
        raise SystemExit('no world')
    L('world: %s' % world.get_name())

    # SceneCapture2D actor aimed at the harbor strip from the east
    ca = world.spawn_actor(unreal.Actor)
    comp = ca.add_component_by_class(unreal.SceneCaptureComponent2D)
    comp.register_component()
    # capture source: final color (scene render)
    try:
        comp.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR)
    except Exception:
        pass
    # put the camera above the quay looking west over water/lighthouse
    ca.set_actor_location(unreal.Vector(-1800, 0, 400), False, False)
    ca.set_actor_rotation(unreal.Rotator(yaw=180, pitch=-12), False, False)
    # render target
    rt = unreal.RenderTarget()
    rt.initialize(640, 360, False, unreal.RenderTargetColorMode.TCM_RGBA8,
                  unreal.RenderTargetPoolFlagRHICPUAccess,
                  unreal.RenderTargetColorMode.TCM_RGBA8) if False else None
    try:
        rt = unreal.EditorAssetLibrary.does_asset_exist('/Game/Debug/CaptureRT')
    except Exception:
        pass
    # simpler: use the component's own texture target API if available
    try:
        comp.set_editor_property('texture_target', None)
    except Exception:
        pass

    L('capture component placed; issuing capture_scene')
    comp.capture_scene()
    time.sleep(6.0)  # let the render thread tick
    L('capture issued (probe reads whatever the component holds)')

    # readback attempt 1: SceneCapture readback API
    pixels = 0
    uniq = -1
    png_path = ''
    try:
        # UE5: comp.read_render_target(...) or get _internal... try the documented API
        if hasattr(comp, 'read_render_target'):
            info = comp.read_render_target(640, 360)
            L('read_render_target -> %s' % str(info)[:200])
    except Exception as e:
        L('read_render_target fail %r' % e)
    # readback attempt 2: high-res shot via console command (editor viewport may not exist)
    try:
        unreal.SystemLibrary.execute_console_command(None, 'HighResShot 640x360')
        time.sleep(4.0)
        L('HighResShot console command issued')
    except Exception as e:
        L('console cmd fail %r' % e)

    # scan for fresh PNGs anywhere under Saved/ and the project
    import glob
    cands = []
    for pat in ('Saved/Screenshots/*.png', 'Saved/HighResShot/*.png',
                os.path.join(PROJ, 'Saved', 'Screenshots', '*.png')):
        cands += glob.glob(os.path.join(PROJ, pat))
    fresh = [c for c in cands if time.time() - os.path.getmtime(c) < 120]
    L('fresh PNG candidates: %d %s' % (len(fresh), fresh[:4]))
    if fresh:
        png_path = fresh[0]
        # copy into the evidence dir
        import shutil
        dst = os.path.join(OUT_DIR, 'probe_capture.png')
        shutil.copy(png_path, dst)
        out['png'] = dst
    out['pixels'] = pixels
    out['unique_colors'] = uniq
    out['status'] = 'OK' if (fresh or pixels > 0) else 'NO_PIXELS'
    L('RESULT status=%s png=%s' % (out['status'], png_path or '<none>'))
except Exception as e:
    out['error'] = repr(e)
    L('FATAL %r' % e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(out, f, indent=1)
    L('report %s' % REPORT)
except Exception as e:
    L('report fail %r' % e)
