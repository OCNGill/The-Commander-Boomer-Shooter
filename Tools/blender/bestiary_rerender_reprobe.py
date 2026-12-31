#!/usr/bin/env python
"""bestiary_rerender_reprobe.py — re-probe a rig_retune_manifest.json with the
CORRECTED probe math (2026-12-31).

The retune probe shipped with two bugs (both fixed at the source in
bestiary_v4_rig_retune.py probe() the same day):
  1. row indexing (i // 4) // w — computed rows only reached h/4, so the
     top-20% background band was ALWAYS empty (bg mean = 0 from empty stats);
  2. luma computed from 0-1 float pixels against 0-255 thresholds (clip/dark/
     band) — every fraction and band check mis-scaled (the v4 manifest carried
     a post-hoc 'probe_scale_fix' note for the same class).

This tool re-reads the ALREADY-RENDERED PNGs (no re-render) with PIL, applies
the corrected 0-255-scale Rec.709 zone probes (top-down row convention:
bottom5% = last 5% of rows, top20% = first 20% of rows), rewrites the manifest
in place with a 'probe_corrected' note, and prints the bar verdicts.

Usage:  python Tools/blender/bestiary_rerender_reprobe.py \
          Tools/blender/out_bestiary_v5_rerender/rig_retune_manifest.json
"""
import sys, os, json
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def probe_png(path):
    """Corrected zone probes on 0-255 scale. Returns the same dict shape the
    retune manifest records."""
    img = Image.open(path).convert('RGB')
    w, h = img.size
    px = img.load()
    step = 3  # same sampling stride as the retune probe, for comparability
    bot, top, allc = [], [], []
    clip_all = bot_clip = bot_dark = 0
    for y in range(0, h, 1):
        # band membership by row (top-down)
        is_bot = y >= h - int(h * 0.05)
        is_top = y < int(h * 0.20)
        if not (is_bot or is_top):
            # whole-frame sample still needs every 3rd pixel across all rows
            if y % step == 0:
                for x in range(0, w, step):
                    r, g, b = px[x, y]
                    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
                    allc.append(lum)
                    if lum > 250.0:
                        clip_all += 1
            continue
        for x in range(0, w, step):
            r, g, b = px[x, y]
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            allc.append(lum)
            if lum > 250.0:
                clip_all += 1
            if is_bot:
                bot.append(lum)
                if lum > 250.0:
                    bot_clip += 1
                if lum < 40.0:
                    bot_dark += 1
            else:
                top.append(lum)

    def stats(arr):
        if not arr:
            return {'min': 0, 'mean': 0, 'p05': 0, 'p95': 0}
        s = sorted(arr)
        m = len(s)
        return {'min': round(s[0], 1), 'mean': round(sum(s) / m, 1),
                'p05': round(s[int(m * 0.05)], 1), 'p95': round(s[int(m * 0.95)], 1)}

    bs, ts = stats(bot), stats(top)
    whole = stats(allc)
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
        'background_not_black': ts['mean'] > 8.0,
        'floor_mean_in_band': 45.0 <= bs['mean'] <= 175.0,
    }
    return res


def main():
    manifest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        REPO, 'Tools', 'blender', 'out_bestiary_v5_rerender', 'rig_retune_manifest.json')
    with open(manifest, encoding='utf-8') as f:
        man = json.load(f)
    bar_pass = 0
    for rec in man.get('renders', []):
        png = rec.get('png', '')
        path = png if os.path.isabs(png) else os.path.join(REPO, png)
        if not os.path.exists(path):
            print('MISSING', path)
            continue
        res = probe_png(path)
        rec.update(res)
        ok = all(res['bar'].values())
        bar_pass += 1 if ok else 0
        print('%s: bottom5 mean=%.1f clip=%.4f dark=%.3f | bg_top20=%.1f | '
              'whole clip=%.4f | frame_mean=%.1f | bar=%s %s'
              % (rec['name'], res['bottom5']['mean'], res['bottom5_clip_frac'],
                 res['bottom5_dark_frac'], res['background_top20_mean'],
                 res['clip_frac_whole'], res['frame_mean'], res['bar'],
                 'PASS' if ok else 'FAIL'))
    man['probe_corrected'] = ('2026-12-31 re-probe with corrected math (row indexing + '
                              'x255 scale; same class as v4 probe_scale_fix). Source probe() '
                              'fixed in bestiary_v4_rig_retune.py. Renders untouched.')
    with open(manifest, 'w', encoding='utf-8') as f:
        json.dump(man, f, indent=1)
    print('RESULT renders=%d bar_pass=%d/5' % (len(man.get('renders', [])), bar_pass))


if __name__ == '__main__':
    main()