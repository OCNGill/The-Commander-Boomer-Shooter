"""retune_reprobe.py — correct the probe scale bug in rig_retune_manifest.json.

The retune run's probe read Blender image.pixels (floats 0-1) against 0-255
thresholds, so every stat was mis-scaled (bottom5 mean 0.7, bg 0.0, dark 1.0).
This re-probes the five ALREADY-RENDERED PNGs with x255 scaling and rewrites
the manifest probes. No rendering — pure measurement.

Run: blender -b -P Tools/blender/retune_reprobe.py
"""
import bpy
import os
import json

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(REPO, 'Tools', 'blender', 'out_bestiary_v4_rerender')
MAN = os.path.join(OUT, 'rig_retune_manifest.json')


def L(m):
    print('[REPROBE] ' + str(m), flush=True)


with open(MAN) as f:
    man = json.load(f)


def probe(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = img.pixels[:]  # RGBA floats 0-1, bottom-up
    n = w * h
    step = 3
    bot, top, allc = [], [], []
    clip_all = bot_clip = bot_dark = 0
    # FIX 2026-12-28: iterate PIXEL indices and multiply by 4 for the float
    # offset — the first version iterated i over pixel-count range against the
    # 4x-longer float array, sampling only the bottom quarter (top zone read 0.0).
    for pi in range(0, n, step):
        i = pi * 4
        r_, g_, b_ = px[i] * 255.0, px[i + 1] * 255.0, px[i + 2] * 255.0
        lum = 0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_
        allc.append(lum)
        if lum > 250.0:
            clip_all += 1
        row = pi // w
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

    bs, ts, whole = stats(bot), stats(top), stats(allc)
    res = {
        'bottom5': bs,
        'bottom5_clip_frac': round(bot_clip / max(1, len(bot)), 4),
        'bottom5_dark_frac': round(bot_dark / max(1, len(bot)), 4),
        'background_top20_mean': ts['mean'],
        'clip_frac_whole': round(clip_all / max(1, len(allc)), 4),
        'frame_mean': whole['mean'],
    }
    res['bar'] = {
        'clipped': res['clip_frac_whole'] < 0.005,
        'background_not_black': res['background_top20_mean'] >= 40.0,
        'floor_mean_in_band': 20.0 <= bs['mean'] <= 200.0,
    }
    bpy.data.images.remove(img)
    return res


for rec in man['renders']:
    path = os.path.join(REPO, rec['png'].replace('\\', os.sep))
    if not os.path.exists(path):
        L('MISSING %s' % path)
        continue
    rec.update(probe(path))
    rec['probe_scale_fix'] = '2026-12-28 x255 correction (original run read 0-1 floats against 0-255 thresholds)'
    L('%s: bottom5 mean=%.1f clip=%.4f | bg_top20=%.1f | whole clip=%.4f | bar=%s'
      % (rec['name'], rec['bottom5']['mean'], rec['bottom5_clip_frac'],
         rec['background_top20_mean'], rec['clip_frac_whole'], rec['bar']))

with open(MAN, 'w') as f:
    json.dump(man, f, indent=2)
ok = len([r for r in man['renders'] if all(r.get('bar', {}).values())])
L('RESULT reprobe renders=%d bar_pass=%d' % (len(man['renders']), ok))
