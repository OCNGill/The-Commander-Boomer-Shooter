"""night_region_analysis.py — where do the clips live? Upper/lower half + sky-band split.

For each frame: crush% and blow% in top third (sky band), middle third, bottom third.
Tells us whether blowout is SKY-dominated (clamp atmosphere/sky) or GROUND-dominated
(sun intensity / exposure), and whether crush is FLOOR-dominated (ambient lift needed).
"""
import sys, os, json
from PIL import Image

def bands(path):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    thirds = {'top': [0, 0, 0], 'mid': [0, 0, 0], 'bot': [0, 0, 0]}  # crush, blow, total
    for y in range(0, h, 2):
        band = 'top' if y < h // 3 else ('mid' if y < 2 * h // 3 else 'bot')
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            l = 0.2126 * r + 0.7152 * g + 0.0722 * b
            thirds[band][2] += 1
            if l < 40: thirds[band][0] += 1
            if l >= 200: thirds[band][1] += 1
    out = {}
    for k, (c, b_, t) in thirds.items():
        out[k] = {'crush_pct': round(100 * c / t, 2), 'blow_pct': round(100 * b_ / t, 2)}
    return out

d = sys.argv[1]
pngs = sorted(f for f in os.listdir(d) if f.lower().endswith('.png') and 'metrics' not in f)
rows = {}
for f in pngs:
    rows[f] = bands(os.path.join(d, f))
    print(f, json.dumps(rows[f]))
json.dump(rows, open(os.path.join(d, 'region_analysis.json'), 'w', encoding='utf-8'), indent=1)
print('saved region_analysis.json')