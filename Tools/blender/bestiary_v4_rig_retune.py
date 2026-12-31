"""bestiary_v4_rig_retune.py — Ebert delta #1: kill the blown floor pools + crushed blacks.

The v4 kit (scored 4.7/7 ITERATE 2026-12-28) has one rig-side defect class across
4/5 subjects: the reveal pool clips to pure white under the feet and the world
background crushes to #000. Geometry is NOT touched — this re-renders the existing
v4 FBXs on a RETUNED rig and measures the result against the rig's own bar
(out_lighting_v4/verification.json): clipped_max=0, background not pure black,
floor mean inside 45-175.

Retune vs the 2026-12-03 rig_params.json baseline:
  - world background: 0.6 x (0.006,0.008,0.012) [~black]  ->  1.0 x (0.05,0.065,0.085) [dark harbor navy]
  - studio_key AREA:  900W size 2.0  -> 900W size 3.2 (softer, broader)
  - studio_fill AREA: 700W green     -> 320W, less green cast
  - studio_under PT:  180W z0.15     -> 45W z0.06 soft 0.35 (the pool-clipping culprit)
  - per-enemy camera/exposure reproduced from rig_params.json (comparable framing)
  - Cycles CPU 32 samples 720x900 AgX (EEVEE-headless is a blank-frame class on this fleet)

Outputs: Tools/blender/out_bestiary_v4_rerender/
  BESTIARY_<name>_retuned.png + rig_retune_manifest.json with per-render probes:
  bottom5% (min/mean/p05/p95/dark_frac/clip_frac), top-20% background mean,
  whole-frame clip fraction, bar verdict.
"""
import bpy
import os
import sys
import math
import json
import mathutils

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def _argv_arg(name, default):
    """Optional override (2026-12-31): re-run the proven retune against newer FBX
    sets (e.g. --src .../out_bestiary_v5 --out .../out_bestiary_v5_rerender)
    without touching the v4 defaults/provenance."""
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


SRC = _argv_arg('--src', os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4'))
RIG = os.path.join(REPO, 'Tools', 'blender', 'out_lighting_v4', 'rig_params.json')
OUT = _argv_arg('--out', os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4_rerender'))
os.makedirs(OUT, exist_ok=True)

ENEMIES = ['BESTIARY_Graytide', 'BESTIARY_Ratline', 'BESTIARY_Drifter',
           'BESTIARY_Bulwark', 'BESTIARY_Harrower']

MANIFEST = {'rig': 'retuned-2026-12-28', 'renders': [], 'errors': [],
            'baseline': 'out_lighting_v4/rig_params.json (2026-12-03)'}


def L(m):
    print('[RETUNE] ' + str(m), flush=True)


with open(RIG) as f:
    rig = json.load(f)
per_enemy = rig.get('per_enemy', {})

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# ── retuned world ────────────────────────────────────────────────────────────
world = bpy.data.worlds.new('retune_world')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.05, 0.065, 0.085, 1.0)
bg.inputs['Strength'].default_value = 1.0

# ── ground ───────────────────────────────────────────────────────────────────
M_GROUND = bpy.data.materials.new('retune_ground')
M_GROUND.use_nodes = True
gb = M_GROUND.node_tree.nodes.get('Principled BSDF')
gb.inputs['Base Color'].default_value = (0.08, 0.095, 0.085, 1.0)
gb.inputs['Roughness'].default_value = 0.95
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = 'retune_ground'
ground.data.materials.append(M_GROUND)


def aim(obj, target):
    d = mathutils.Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def build_lights():
    """Retuned 3-light studio rig (positions from baseline params)."""
    lights = []
    bpy.ops.object.light_add(type='AREA', location=(-2.6, -3.0, 3.1))
    k = bpy.context.active_object
    k.name = 'studio_key'
    k.data.energy = 900.0
    k.data.size = 3.2
    k.data.color = (0.62, 0.78, 1.0)
    lights.append(k)
    bpy.ops.object.light_add(type='AREA', location=(2.8, 2.4, 2.4))
    f = bpy.context.active_object
    f.name = 'studio_fill'
    f.data.energy = 320.0
    f.data.size = 1.8
    f.data.color = (0.35, 0.9, 0.55)
    lights.append(f)
    bpy.ops.object.light_add(type='POINT', location=(0.0, -0.6, 0.06))
    u = bpy.context.active_object
    u.name = 'studio_under'
    u.data.energy = 45.0
    u.data.shadow_soft_size = 0.35
    u.data.color = (0.45, 0.9, 1.0)
    lights.append(u)
    return lights


def probe(path):
    """Zone probes: bottom5% rows, top-20% rows (background), whole-frame clip.

    CORRECTED 2026-12-31 (two bugs, same class as the v4 'probe_scale_fix' note):
    1. row indexing was (i // 4) // w — dividing the PIXEL index by 4 before the
       width, so computed rows only reached h/4 and the top-20% background band
       was ALWAYS empty (bg mean returned 0 from empty stats). Rows are i // w.
    2. bpy image pixels are 0-1 floats; the clip/dark/band thresholds are
       0-255. Luma is now scaled x255 at read so every threshold below means
       what it says. (v4's original run had the same float bug; its manifest was
       corrected post-hoc — this fixes the source.)
    3. floor_mean_in_band lost the useless `or mean > 0` escape (always-true).
    """
    img = bpy.data.images.load(path)
    w, h = img.size
    px = img.pixels[:]  # RGBA flat, bottom-up (row 0 = image BOTTOM)
    n = w * h
    step = 3
    bot = []   # bottom 5% rows (array rows 0..0.05h)
    top = []   # top 20% rows (array rows 0.8h..h-1)
    allc = []
    clip_all = 0
    bot_clip = 0
    bot_dark = 0
    for i in range(0, n, step):
        r_, g_, b_ = px[i * 4], px[i * 4 + 1], px[i * 4 + 2]
        lum = (0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_) * 255.0  # 0-255 scale
        allc.append(lum)
        if lum > 250.0:
            clip_all += 1
        row = i // w  # array row (bottom-up) — FIXED indexing
        if row < int(h * 0.05):
            bot.append(lum)
            if lum > 250.0:
                bot_clip += 1
            if lum < 40.0:
                bot_dark += 1
        elif row >= h - int(h * 0.20):
            top.append(lum)
    def stats(arr):
        if not arr:
            return {'min': 0, 'mean': 0, 'p05': 0, 'p95': 0}
        s = sorted(arr)
        m = len(s)
        return {'min': round(s[0], 1), 'mean': round(sum(s) / m, 1),
                'p05': round(s[int(m * 0.05)], 1), 'p95': round(s[int(m * 0.95)], 1)}
    bs = stats(bot)
    ts = stats(top)
    whole = stats(allc)
    res = {
        'bottom5': bs,
        'bottom5_clip_frac': round(bot_clip / max(1, len(bot)), 4),
        'bottom5_dark_frac': round(bot_dark / max(1, len(bot)), 4),
        'background_top20_mean': ts['mean'],
        'clip_frac_whole': round(clip_all / max(1, len(allc)), 4),
        'frame_mean': whole['mean'],
    }
    # bar verdict (against verification.json targets, 0-255 scale)
    res['bar'] = {
        'clipped': res['clip_frac_whole'] < 0.005,
        'background_not_black': ts['mean'] > 8.0,
        'floor_mean_in_band': 45.0 <= bs['mean'] <= 175.0,
    }
    bpy.data.images.remove(img)
    return res


def render_enemy(name):
    p = per_enemy.get(name, {})
    cam_p = p.get('camera', {})
    az = math.radians(cam_p.get('az', 305.0))
    dist = cam_p.get('dist', 3.0)
    cam_z = cam_p.get('z', 1.0)
    target = cam_p.get('target', [0.0, 0.0, 0.6])
    exposure = p.get('exposure', 1.0)

    # import FBX
    fbx = os.path.join(SRC, name + '.fbx')
    if not os.path.exists(fbx):
        raise RuntimeError('missing fbx %s' % fbx)
    bpy.ops.import_scene.fbx(filepath=fbx)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH'
              and o.name not in ('retune_ground',) and not o.name.startswith('Cube')]
    if not meshes:
        raise RuntimeError('no mesh imported')

    lights = build_lights()
    # aim key/fill at subject anchor
    anchor = p.get('anchor', target)
    for lt in lights:
        aim(lt, anchor)

    cam_data = bpy.data.cameras.new('cam_' + name)
    cam_data.lens = cam_p.get('lens', 50.0)
    cam = bpy.data.objects.new('cam_' + name, cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (target[0] + dist * math.cos(az),
                    target[1] + dist * math.sin(az),
                    cam_z)
    aim(cam, target)
    scene.camera = cam

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 32
    scene.render.resolution_x, scene.render.resolution_y = 720, 900
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = exposure
    out_png = os.path.join(OUT, name + '_retuned.png')
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)

    probes = probe(out_png)
    rec = {'name': name, 'png': os.path.relpath(out_png, REPO),
           'exposure': exposure, 'cam': {'az': cam_p.get('az'), 'dist': dist,
                                         'z': cam_z, 'lens': cam_data.lens},
           **probes}
    MANIFEST['renders'].append(rec)
    L('%s: bottom5 mean=%.1f clip=%.4f dark=%.3f | bg_top20 mean=%.1f | whole clip=%.4f | bar=%s'
      % (name, probes['bottom5']['mean'], probes['bottom5_clip_frac'],
         probes['bottom5_dark_frac'], probes['background_top20_mean'],
         probes['clip_frac_whole'], probes['bar']))

    # cleanup for next enemy
    for o in list(bpy.data.objects):
        if o.name not in ('retune_ground',) and o.type in ('MESH', 'LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)


for name in ENEMIES:
    try:
        render_enemy(name)
    except Exception as e:
        MANIFEST['errors'].append({'enemy': name, 'error': repr(e)})
        L('ERROR %s: %r' % (name, e))

with open(os.path.join(OUT, 'rig_retune_manifest.json'), 'w') as f:
    json.dump(MANIFEST, f, indent=2)
ok = len([r for r in MANIFEST['renders'] if all(r['bar'].values())])
L('RESULT rig_retune renders=%d errors=%d bar_pass=%d'
  % (len(MANIFEST['renders']), len(MANIFEST['errors']), ok))
