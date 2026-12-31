"""night_pixel_metrics.py — Rec.709 luma crush/blow measurement of shot sets.

Metric vocabulary = round-042/043 doctrine: crush = luma < 40, blow = luma >= 200.
Targets (Ebert r041 bar): 0/8 frames >25% crushed AND 0/8 frames >15% blown.
Reports per-frame + aggregate; never rounds (3 decimals kept).
Usage: python night_pixel_metrics.py <shot_dir> [label]
"""
import sys, os, json
from PIL import Image

def measure(path):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    # stride-sample for speed on 1280x720 (full res is fine too; stride 2)
    crush = blow = total = 0
    luma_sum = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            l = 0.2126 * r + 0.7152 * g + 0.0722 * b
            luma_sum += l
            total += 1
            if l < 40: crush += 1
            if l >= 200: blow += 1
    return {
        'file': os.path.basename(path),
        'size': [w, h],
        'mean_luma': round(luma_sum / total, 2),
        'crush_pct': round(100.0 * crush / total, 3),
        'blow_pct': round(100.0 * blow / total, 3),
        'crush_fail': 100.0 * crush / total > 25.0,
        'blow_fail': 100.0 * blow / total > 15.0,
    }

def main():
    d = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(d)
    pngs = sorted(f for f in os.listdir(d) if f.lower().endswith('.png'))
    rows = [measure(os.path.join(d, f)) for f in pngs]
    agg_crush = sum(r['crush_pct'] for r in rows) / max(len(rows), 1)
    agg_blow = sum(r['blow_pct'] for r in rows) / max(len(rows), 1)
    worst_crush = max((r['crush_pct'] for r in rows), default=0)
    worst_blow = max((r['blow_pct'] for r in rows), default=0)
    n_cfail = sum(r['crush_fail'] for r in rows)
    n_bfail = sum(r['blow_fail'] for r in rows)
    out = {
        'label': label, 'dir': d, 'frames': len(rows),
        'aggregate_crush_pct': round(agg_crush, 3),
        'aggregate_blow_pct': round(agg_blow, 3),
        'worst_crush_pct': round(worst_crush, 3),
        'worst_blow_pct': round(worst_blow, 3),
        'frames_crush_fail_gt25': n_cfail,
        'frames_blow_fail_gt15': n_bfail,
        'bar': '0 frames >25% crush AND 0 frames >15% blow',
        'bar_pass': (n_cfail == 0 and n_bfail == 0),
        'rows': rows,
    }
    print(json.dumps(out, indent=1))
    # sidecar report next to the shots
    rep = os.path.join(d, 'pixel_metrics_' + label + '.json')
    json.dump(out, open(rep, 'w', encoding='utf-8'), indent=1)
    print('REPORT:', rep)

if __name__ == '__main__':
    main()