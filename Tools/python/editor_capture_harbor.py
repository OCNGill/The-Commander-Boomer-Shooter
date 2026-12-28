"""editor_capture_harbor.py — in-engine visual evidence of tonight's district work.

Adapts the PROVEN ue_enemy_shots.py lifecycle (tick-driven slate post-tick state
machine — inline captures read UNINITIALISED render-target memory; read on a
LATER tick than the capture was issued). Non-nullrhi editor run: the laptop iGPU
editor render path is proven (Oct 21 BESTIARY_*_ue.png, 0.6-1.6MB real pixels).

Captures four views of M_Blockout01 (the CURRENT map, with tonight's anchors +
harbor strip) at 1280x720 into CommandCenter/outputs/nightshift/editor_captures/:
  01_harbor_wide    — from beyond the lighthouse looking ENE: quay, seawall,
                      docks, west wall, district beyond
  02_lighthouse     — close 3/4 of the lighthouse landmark
  03_dock_quay      — dock sections + seawall + fish shack + props from the south
  04_district_anchors — center pillar/steps with the corbel anchors + pit + palette

Map guard (ue_enemy_shots doctrine): M_Blockout01.umap is hashed at start and
restored byte-for-byte at exit if the editor autosaves it. The map is committed
(24814ea/68b05bb) — a guard failure is recoverable, but we never rely on that.

Run (NO -nullrhi — real RHI is the point):
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
    -script=Tools/python/editor_capture_harbor.py -unattended -nosplash -NoSound \
    -stdout -FullStdOutLogOutput
"""
import os
import json
import shutil
import hashlib
import atexit
import traceback

import unreal

REPO = os.environ.get('UE_REPO',
                      r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter')
OUT = os.path.join(REPO, 'CommandCenter', 'outputs', 'nightshift', 'editor_captures')
REPORT = os.path.join(REPO, 'Docs', 'generated', 'editor_captures_report.json')
MAP = '/Game/Maps/M_Blockout01'
UMAP = os.path.join(REPO, 'Content', 'Maps', 'M_Blockout01.umap')
os.makedirs(OUT, exist_ok=True)

W, H = 1280, 720
TICKS_BEFORE_READ = 3
TICKS_BEFORE_EXPORT = 2
CLEAR = (0.30, 0.40, 0.55, 1.0)  # sky-ish fallback clear

# (name, location, pitch, yaw, fov)
VIEWS = [
    ('HARBOR_01_wide', (-3900, 0, 600), -10.0, 30.0, 90.0),
    ('LIGHTHOUSE_02', (-2850, 1050, 280), 4.0, 129.0, 45.0),
    ('DOCK_QUAY_03', (-2150, -1600, 300), -14.0, 117.0, 60.0),
    ('DISTRICT_04_anchors', (1600, -1600, 700), -14.0, 135.0, 65.0),
]


def L(m):
    unreal.log('[HARBORCAP] ' + str(m))


def setp(obj, prop, value):
    try:
        obj.set_editor_property(prop, value)
        return True
    except Exception:
        return False


# ── map guard ─────────────────────────────────────────────────────────────
_backup = None
_orig_hash = None
if os.path.exists(UMAP):
    with open(UMAP, 'rb') as f:
        _orig_hash = hashlib.sha256(f.read()).hexdigest()
    _backup = UMAP + '.harborcap_backup'
    shutil.copy2(UMAP, _backup)
    L('map guard armed: sha256=%s' % _orig_hash[:16])


def _restore():
    try:
        if _backup and os.path.exists(_backup):
            with open(UMAP, 'rb') as f:
                cur = hashlib.sha256(f.read()).hexdigest()
            if cur != _orig_hash:
                shutil.copy2(_backup, UMAP)
                L('MAP AUTOSAVE DETECTED — restored from backup')
            os.remove(_backup)
    except Exception as e:
        L('guard restore fail %r' % e)


atexit.register(_restore)


class HarborShooter:
    def __init__(self):
        self.index = 0
        self.state = 'load'
        self.wait = 0
        self.world = None
        self.report = {'views': []}
        self.cam = None
        self.comp = None
        self.vrt = None

    def save(self):
        try:
            os.makedirs(os.path.dirname(REPORT), exist_ok=True)
            with open(REPORT, 'w') as f:
                json.dump(self.report, f, indent=1)
        except Exception:
            pass

    def tick(self, dt):
        try:
            return getattr(self, 'do_' + self.state)(dt)
        except Exception as e:
            L('state %s ERROR %r' % (self.state, e))
            L(traceback.format_exc()[-600:])
            self.report['error'] = repr(e)
            self.save()
            return False

    # ── states ────────────────────────────────────────────────────────────
    def do_load(self, dt):
        try:
            sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
            try:
                sub.load_level(MAP)
            except Exception:
                unreal.EditorLevelLibrary.load_level(MAP)
            self.state = 'wait_world'
            self.wait = 0
            L('map load requested: %s' % MAP)
        except Exception as e:
            self.report['error'] = 'load:%r' % (e,)
            self.save()
            return False
        return True

    def do_wait_world(self, dt):
        self.wait += 1
        if self.wait < 8:
            return True
        self.world = unreal.EditorLevelLibrary.get_editor_world()
        if self.world is None:
            if self.wait < 40:
                return True
            self.report['error'] = 'no world after 40 ticks'
            self.save()
            return False
        L('world ready: %s' % self.world.get_name())
        self.state = 'next_view'
        return True

    def do_next_view(self, dt):
        if self.index >= len(VIEWS):
            self.report['status'] = 'OK' if len(self.report['views']) == len(VIEWS) else 'PARTIAL'
            L('RESULT captures=%d/%d status=%s'
              % (len(self.report['views']), len(VIEWS), self.report['status']))
            self.save()
            return False
        name, loc, pitch, yaw, fov = VIEWS[self.index]
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.cam = sub.spawn_actor_from_class(unreal.SceneCapture2D,
                                              unreal.Vector(*loc),
                                              unreal.Rotator(pitch, yaw, 0.0))
        self.comp = self.cam.capture_component2d
        if self.comp is None:
            L('NO capture_component2d on %s' % name)
            self.report['views'].append({'view': name, 'error': 'no component'})
            self.index += 1
            self.save()
            return True
        setp(self.comp, 'fov_angle', fov)
        L('%s camera at %s pitch=%.0f yaw=%.0f fov=%.0f' % (name, loc, pitch, yaw, fov))
        self.state = 'capture'
        self.wait = 0
        return True

    def do_capture(self, dt):
        name = VIEWS[self.index][0]
        try:
            self.vrt = unreal.RenderingLibrary.create_render_target2d(
                self.world, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8,
                unreal.LinearColor(*CLEAR))
            setp(self.comp, 'texture_target', self.vrt)
            self.comp.capture_scene()
            L('%s capture issued (read in %d ticks)' % (name, TICKS_BEFORE_READ))
            self.state = 'wait_read'
            self.wait = 0
        except Exception as e:
            self.report['views'].append({'view': name, 'error': 'capture:%r' % (e,)})
            self.index += 1
            self.save()
            return True
        return True

    def do_wait_read(self, dt):
        self.wait += 1
        if self.wait < TICKS_BEFORE_READ:
            return True
        name = VIEWS[self.index][0]
        try:
            samples = unreal.RenderingLibrary.read_render_target(self.world, self.vrt)
        except Exception as e:
            samples = None
            L('%s read fail %r' % (name, e))
        if not samples:
            self.report['views'].append({'view': name, 'error': 'no readback'})
            self.index += 1
            self.state = 'next_view'
            self.save()
            return True
        vals = [(c.r, c.g, c.b) for c in samples]
        lum = [0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] for c in vals]
        n = len(lum)
        uniq = len(set(vals))
        blown = sum(1 for l in lum if l > 0.95) / n
        dark = sum(1 for l in lum if l < 0.05) / n
        info = {'pixels': n, 'unique_colors': uniq,
                'blown_frac': round(blown, 4), 'dark_frac': round(dark, 4)}
        L('%s readback %s' % (name, json.dumps(info)))
        if uniq < 8:
            self.report['views'].append({'view': name, 'error': 'unusable RT', **info})
            self.index += 1
            self.state = 'next_view'
            self.save()
            return True
        self.report['views'].append({'view': name, 'validation': info})
        self.state = 'wait_export'
        self.wait = 0
        return True

    def do_wait_export(self, dt):
        self.wait += 1
        if self.wait < TICKS_BEFORE_EXPORT:
            return True
        name = VIEWS[self.index][0]
        before = set(os.listdir(OUT))
        try:
            unreal.RenderingLibrary.export_render_target(self.world, self.vrt, OUT, name)
        except Exception as e:
            L('%s export raised %r' % (name, e))
        after = set(os.listdir(OUT))
        new = sorted(after - before)
        produced = [f for f in after if f.lower().startswith(name.lower())]
        final = None
        for f in produced:
            p = os.path.join(OUT, f)
            if not os.path.isfile(p) or os.path.getsize(p) < 2000:
                continue
            if f.lower().endswith('.png'):
                final = f
                break
            final = f + '.png'
            try:
                os.replace(p, os.path.join(OUT, final))
            except Exception:
                final = f
        rec = [v for v in self.report['views'] if v['view'] == name][-1]
        rec['exported'] = new
        rec['file'] = final
        rec['bytes'] = os.path.getsize(os.path.join(OUT, final)) if final else 0
        rec['ok'] = bool(final and rec['bytes'] > 2000)
        L('%s exported %s (%s bytes) ok=%s' % (name, final, rec['bytes'], rec['ok']))
        self.index += 1
        self.state = 'next_view'
        self.save()
        return True


SHOOTER = HarborShooter()


def _on_tick(dt):
    try:
        if not SHOOTER.tick(dt):
            try:
                unreal.unregister_slate_post_tick_callback(_on_tick)
            except Exception:
                pass
    except Exception:
        pass


def main():
    L('harbor capture starting (tick-driven)')
    try:
        unreal.register_slate_post_tick_callback(_on_tick)
        L('tick callback registered')
    except Exception as e:
        L('register failed %r' % (e,))


main()
