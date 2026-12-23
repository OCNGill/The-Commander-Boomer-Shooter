#!/usr/bin/env python3
"""
hand_builder.py — clean parametric hand for EDI/NYX crew assets (pass-2 prep).

Provenance audit 2026-12-20 found edi_build.py's parametric hand defects:
  1. finger spacing 0.019 vs radius 0.0088 -> tubes FUSE under subsurf ("blob lobes")
  2. thumb = 2-ring stub merged into palm ("absent thumb")
  3. straight constant-radius tubes ("no knuckle definition")
This builder fixes all three: spacing 0.21u, knuckle swells, 3-phalanx taper,
opposing 4-ring thumb, baked curl parameter for grip poses.

UNITS: blend units, 1 unit = 10 cm (matches CRW_EDI body scale; hand ~1.5u long).
CANONICAL ORIENTATION: palm faces -Y, fingers point +Z, hand width along X.

Run:  "D:/Blender/blender-4.2.23-windows-x64/blender.exe" -b -P hand_builder.py -- [out_dir]
Outputs: hand_test_relaxed.png, hand_test_grip.png, hand_test.blend + geometry stats.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- output dir
def _resolve_out():
    """Import-safe output dir: only parse '--' args when present; default beside this file."""
    argv = sys.argv
    if '--' in argv:
        i = argv.index('--')
        args = [a for a in argv[i+1:] if a and not a.startswith('-')]
        if args:
            return args[0]
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'hand_test')

# ---------------------------------------------------------------- tube loft
def tube(name, path, radii, segs=14, cap=True):
    """path: ring-center Vectors; radii: (rx, rz) per ring. Bend plane = YZ
    (rotation about X); rx axis = world X (hand width)."""
    bm = bmesh.new()
    n = len(path)
    rings = []
    for i, p in enumerate(path):
        if i == 0:
            t = (path[1] - path[0]).normalized()
        elif i == n - 1:
            t = (path[-1] - path[-2]).normalized()
        else:
            t = ((path[i+1] - path[i-1])).normalized()
        rx_ax = Vector((1, 0, 0))
        rz_ax = t.cross(rx_ax).normalized()
        rx, rz = radii[i]
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            v = p + rx_ax * (rx * math.cos(a)) + rz_ax * (rz * math.sin(a))
            ring.append(bm.verts.new(v))
        rings.append(ring)
    for i in range(n - 1):
        for j in range(segs):
            j2 = (j + 1) % segs
            bm.faces.new((rings[i][j], rings[i][j2], rings[i+1][j2], rings[i+1][j]))
    if cap:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

# ---------------------------------------------------------------- finger
def finger_ring_radii(n_rings, base_r, tip_r):
    """Knuckle swells at phalanx joints + smooth taper base->tip."""
    radii = []
    for i in range(n_rings):
        t = i / (n_rings - 1)
        r = base_r * (1 - t) + tip_r * t
        # swells at joint fractions (~0.33 and ~0.66 of the finger)
        for jf in (0.33, 0.66):
            d = abs(t - jf)
            if d < 0.08:
                r *= 1.0 + 0.14 * (1 - d / 0.08)
        radii.append((r, r * 0.92))
    return radii

def build_finger(name, base, lengths, curls, base_r=0.052, tip_r=0.036, steps=5):
    """base: Vector at knuckle; lengths: 3 phalanx lengths; curls: 3 joint angles (deg,
    positive = curl toward palm (-Y) via rotation about +X... sign verified by render)."""
    path = [base.copy()]
    p = base.copy()
    d = Vector((0, 0, 1))  # fingers start pointing +Z
    total_rings = 1
    for L, ang in zip(lengths, curls):
        for s in range(steps):
            d = (Matrix.Rotation(math.radians(ang / steps), 3, 'X') @ d).normalized()
            p = p + d * (L / steps)
            path.append(p.copy())
    radii = finger_ring_radii(len(path), base_r, tip_r)
    ob = tube(name, path, radii)
    return ob, path[-1]

# ---------------------------------------------------------------- thumb
def build_thumb(name, base, side, curls, base_r=0.062, tip_r=0.042, steps=5):
    """base: Vector at thumb MCP (radial edge of palm); side: +1 right / -1 left.
    Thumb angles across the palm toward the fingers, then curls (opposition)."""
    path = [base.copy()]
    p = base.copy()
    # initial direction: up + inward + slightly forward (toward palm center)
    d = Vector((-0.55 * side, -0.35, 0.75)).normalized()
    for L, ang in zip((0.30, 0.26), curls):
        for s in range(steps):
            # curl = rotate about the axis perpendicular to the bend plane (palm normal ~Y)
            d = (Matrix.Rotation(math.radians(ang / steps), 3, 'X') @ d).normalized()
            p = p + d * (L / steps)
            path.append(p.copy())
    radii = finger_ring_radii(len(path), base_r, tip_r)
    ob = tube(name, path, radii)
    return ob, path[-1]

# ---------------------------------------------------------------- palm
def build_palm(name, side):
    bm = bmesh.new()
    # rounded palm box: width 0.86, thickness 0.20, length 0.90 (knuckle line at z top)
    res = bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= 0.86
        v.co.y *= 0.20
        v.co.z *= 0.90
        v.co.z += 0.45  # palm center at z=0.45, knuckle line ~z=0.90
        v.co.x *= side
    # thenar bulge (thumb muscle) — offset sphere-ish bump on radial palm side
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    mod = ob.modifiers.new('Subsurf', 'SUBSURF')
    mod.levels = 2; mod.render_levels = 2
    return ob

# ---------------------------------------------------------------- full hand
def build_hand(name, side=1, curl_mode='relaxed'):
    """curl_mode: 'relaxed' = natural slight curve; 'grip' = loose fist (saddle hold)."""
    curls_map = {
        'relaxed': ([6, 8, 6], [8, 10]),          # finger joints, thumb joints
        'grip':    ([26, 34, 26], [22, 30]),
    }
    f_curls, t_curls = curls_map[curl_mode]
    parts = []
    palm = build_palm(name + '_Palm', side)
    parts.append(palm)
    knuckle_z = 0.90
    knuckle_y = 0.0
    tips = {}
    # 4 fingers: spacing 0.21u (surface gap ~0.10u — NO fusion), lengths taper index->pinky
    finger_data = [
        ('index',  -0.315 * side, (0.30, 0.24, 0.19), 0.050, 0.034),
        ('middle', -0.105 * side, (0.33, 0.26, 0.20), 0.052, 0.035),
        ('ring',   +0.105 * side, (0.30, 0.24, 0.19), 0.048, 0.033),
        ('pinky',  +0.315 * side, (0.24, 0.19, 0.15), 0.042, 0.030),
    ]
    for fname, fx, lengths, br, tr in finger_data:
        base = Vector((fx, knuckle_y, knuckle_z))
        ob, tip = build_finger(name + '_' + fname, base, lengths, f_curls, br, tr)
        parts.append(ob)
        tips[fname] = tip
    # thumb: radial MCP, opposes the fingers
    tbase = Vector((0.40 * side, -0.02, 0.42))
    tob, ttip = build_thumb(name + '_Thumb', tbase, side, t_curls)
    parts.append(tob)
    tips['thumb'] = ttip
    # join into one object
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    hand = bpy.context.active_object
    hand.name = name
    # apply subsurf on palm? (joined modifiers lost) — add uniform subsurf for smoothness
    mod = hand.modifiers.new('Subsurf', 'SUBSURF')
    mod.levels = 1; mod.render_levels = 2
    return hand, tips

# ---------------------------------------------------------------- studio + render
def setup_studio():
    sc = bpy.context.scene
    # clear default
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    # material: neutral skin-ish clay for form reading
    mat = bpy.data.materials.new('HandClay')
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.55, 0.38, 0.30, 1.0)
    b.inputs['Roughness'].default_value = 0.55
    # lights
    for lname, loc, energy, size in (
            ('Key', (2.5, -3.5, 3.0), 800, 2.0),
            ('Fill', (-3.0, -2.0, 1.5), 250, 3.0),
            ('Rim', (0.0, 3.0, 2.5), 500, 2.0)):
        ld = bpy.data.lights.new(lname, 'AREA')
        ld.energy = energy; ld.size = size
        lo = bpy.data.objects.new(lname, ld)
        lo.location = loc
        bpy.context.collection.objects.link(lo)
        # aim at origin
        direction = -lo.location.normalized()
        lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    # camera
    cd = bpy.data.cameras.new('Cam')
    cd.lens = 60
    co = bpy.data.objects.new('Cam', cd)
    co.location = (0.4, -3.2, 1.1)
    bpy.context.collection.objects.link(co)
    direction = (Vector((0, 0, 0.8)) - co.location).normalized()
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x = 900; sc.render.resolution_y = 900
    sc.render.filepath = OUT + os.sep
    # world: dark neutral
    w = bpy.data.worlds.new('W') if not sc.world else sc.world
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg: bg.inputs[0].default_value = (0.02, 0.02, 0.025, 1.0)
    return sc

def main():
    global OUT
    OUT = _resolve_out()
    os.makedirs(OUT, exist_ok=True)
    sc = setup_studio()
    results = {}
    for mode in ('relaxed', 'grip'):
        hand, tips = build_hand('Hand_' + mode, side=1, curl_mode=mode)
        hand.location = (0, 0, 0)
        hand.data.materials.clear()
        hand.data.materials.append(bpy.data.materials['HandClay'])
        # stats
        print(f'STATS {mode}: verts', len(hand.data.vertices))
        names = list(tips.keys())
        for i in range(len(names)):
            for j in range(i+1, len(names)):
                d = (tips[names[i]] - tips[names[j]]).length
                print(f'TIPDIST {mode} {names[i]}-{names[j]}: {d:.3f}')
        sc.render.filepath = OUT + os.sep + f'hand_test_{mode}.png'
        bpy.ops.render.render(write_still=True)
        print('RENDERED', mode)
        results[mode] = hand
    bpy.ops.wm.save_as_mainfile(filepath=OUT + os.sep + 'hand_test.blend')
    print('HAND_BUILDER_DONE')

if __name__ == '__main__':
    main()