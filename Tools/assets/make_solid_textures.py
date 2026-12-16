#!/usr/bin/env python3
"""make_solid_textures.py — generate 16x16 solid-color BMPs for MIC DiffuseColorMap
overrides (vector-tint path proven visually dead; texture path is the candidate).
Writes to Tools/assets/staging/solid_colors/ (gitignored staging) as 24-bit BMPs."""
import os
import struct

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'assets', 'staging', 'solid_colors')
os.makedirs(OUT, exist_ok=True)

COLORS = {
    'armor_dark':   (41, 43, 48),      # 0.16,0.17,0.19 sRGB-ish
    'armor_rust':   (107, 56, 26),     # 0.42,0.22,0.10
    'metal':        (115, 117, 122),
    'backpack_yellow': (166, 122, 13),
    'coat':         (26, 26, 31),
    'hose':         (20, 20, 23),
    'undersuit':    (18, 19, 22),
    'stripe_red':   (140, 13, 18),
    'visor_red':    (255, 20, 10),
    'cyan_led':     (13, 204, 255),
}
W = H = 16
ROW = (W * 3 + 3) & ~3  # 48 bytes, already aligned

for name, (r, g, b) in COLORS.items():
    path = os.path.join(OUT, 'solid_%s.bmp' % name)
    # BMP: file header (14) + info header (40) + pixels (BGR, bottom-up)
    pix = bytes([b, g, r]) * (W * H)
    with open(path, 'wb') as f:
        f.write(b'BM')
        f.write(struct.pack('<IHHI', 14 + 40 + len(pix), 0, 0, 54))
        f.write(struct.pack('<IiiHHIIiiII', 40, W, H, 1, 24, 0, len(pix), 2835, 2835, 0, 0))
        f.write(pix)
    print('wrote %s (%d bytes)' % (path, os.path.getsize(path)))
print('SOLID TEXTURES COMPLETE: %d' % len(COLORS))
