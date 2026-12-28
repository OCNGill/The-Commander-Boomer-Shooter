"""identity_kit_build.py — Plymouth identity fallback kit (Leg 3, no-login path).

Blender 4.2.23 headless. Builds six modular identity pieces, skinned with the
staged CC0 Poly Haven textures, rendered with Cycles CPU (deterministic headless;
EEVEE-Next black-frames headless on this fleet), exported as per-piece FBX.

Pieces:
  1. IDN_Lighthouse   — landmark: tapered tower, gallery, lantern, cone roof, rock base
  2. IDN_Dock         — 8m pier section: planked deck, pilings, cross braces
  3. IDN_Seawall      — 8m granite wall section: random blocks + coping course
  4. IDN_FishShack    — 4x3m clapboard shack: gable roof, door, windows, chimney
  5. IDN_Props        — crate + barrel + lobster pot + buoy + rope coil (one tray)
  6. (kit manifest + renders for all of the above)

Skin source: Tools/assets/staging/polyhaven/<slug>/<slug>_{diff,rough}_2k.jpg
Outputs:     Tools/blender/out_identity_kit/  (fbx + png + manifest)

Run: D:\\Blender\\blender-4.2.23-windows-x64\\blender.exe -b -P Tools/blender/identity_kit_build.py
"""
import bpy
import os
import math
import json
import random
import sys

random.seed(42)

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TEX = os.path.join(REPO, 'Tools', 'assets', 'staging', 'polyhaven')
OUT = os.path.join(REPO, 'Tools', 'blender', 'out_identity_kit')
os.makedirs(OUT, exist_ok=True)

REPORT = {'pieces': [], 'renders': [], 'materials': [], 'errors': []}


def L(m):
    print('[IDENTITY] ' + str(m), flush=True)
    sys.stdout.flush()


# ── scene reset ──────────────────────────────────────────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def mat_from_cc0(name, slug, tint=None, rough_scale=1.0):
    """Principled BSDF skinned with staged CC0 diff+rough. tint=(r,g,b) multiplies via Mix... keep simple: base color from texture; tint overrides when no texture."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    diff = os.path.join(TEX, slug, '%s_diff_2k.jpg' % slug)
    rough = os.path.join(TEX, slug, '%s_rough_2k.jpg' % slug)
    used = []
    if os.path.exists(diff):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(diff)
        t.location = (-600, 200)
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
        used.append('diff')
    elif tint:
        bsdf.inputs['Base Color'].default_value = (*tint, 1.0)
        used.append('tint')
    if os.path.exists(rough):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(rough)
        t.image.colorspace_settings.name = 'Non-Color'
        t.location = (-600, -100)
        nt.links.new(t.outputs['Color'], bsdf.inputs['Roughness'])
        used.append('rough')
    REPORT['materials'].append({'name': name, 'slug': slug, 'maps': used})
    L('material %s <- %s (%s)' % (name, slug, '+'.join(used) or 'flat'))
    return m


def flat_mat(name, rgb, rough=0.8, metal=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1.0)
        b.inputs['Emission Strength'].default_value = 2.0
    REPORT['materials'].append({'name': name, 'slug': None, 'maps': ['flat']})
    return m


# ── materials ────────────────────────────────────────────────────────────────
M_PLASTER = mat_from_cc0('M_IDN_plaster', 'plastered_wall_05')
M_WOOD = mat_from_cc0('M_IDN_wood', 'wood_planks')
M_MOSSY = mat_from_cc0('M_IDN_mossy_stone', 'mossy_stone_wall')
M_BRICK = mat_from_cc0('M_IDN_brick', 'patterned_brick_wall_03')
M_ROOF = mat_from_cc0('M_IDN_roof', 'roof_tiles')
M_DIRT = mat_from_cc0('M_IDN_dirt', 'dirt')
M_WHITE = flat_mat('M_IDN_tower_white', (0.82, 0.82, 0.80), rough=0.55)
M_DARK = flat_mat('M_IDN_lantern_dark', (0.08, 0.09, 0.10), rough=0.4, metal=0.3)
M_GLASS = flat_mat('M_IDN_lantern_glass', (0.9, 0.85, 0.6), rough=0.1,
                   emit=(1.0, 0.9, 0.6))
M_ROPE = flat_mat('M_IDN_rope', (0.45, 0.38, 0.26), rough=0.95)
M_BUOY = flat_mat('M_IDN_buoy', (0.65, 0.22, 0.10), rough=0.6)
M_IRON = flat_mat('M_IDN_iron', (0.25, 0.25, 0.27), rough=0.5, metal=0.7)


def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (scale[0] / 2, scale[1] / 2, scale[2] / 2)
    o.data.materials.append(mat)
    return o


def add_cyl(name, loc, r, depth, mat, verts=16, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                            location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2,
                                        depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return o


def join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o


def clear_scene_objects():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


# ── piece 1: lighthouse ──────────────────────────────────────────────────────
def build_lighthouse():
    parts = []
    # rock base
    for i in range(5):
        a = i * 1.256 + random.uniform(-0.2, 0.2)
        rr = random.uniform(1.6, 2.4)
        parts.append(add_box('rock%d' % i,
                             (math.cos(a) * rr, math.sin(a) * rr, random.uniform(0.2, 0.5)),
                             (random.uniform(1.2, 2.0), random.uniform(1.0, 1.6),
                              random.uniform(0.5, 0.9)),
                             M_MOSSY,
                             rot=(0, 0, random.uniform(0, 3.14))))
    # tapered tower 12m
    parts.append(add_cyl('tower', (0, 0, 6.0), 1.7, 12.0, M_WHITE, verts=20, r2=1.15))
    # gallery deck
    parts.append(add_cyl('gallery', (0, 0, 12.15), 1.75, 0.3, M_DARK, verts=20))
    # railing ring (thin torus-ish: use cylinder shell approximation)
    parts.append(add_cyl('rail', (0, 0, 12.7), 1.7, 0.8, M_IRON, verts=20))
    # lantern room (glass band + dark frame)
    parts.append(add_cyl('lantern_glass', (0, 0, 13.3), 1.05, 1.2, M_GLASS, verts=12))
    parts.append(add_cyl('lantern_frame', (0, 0, 13.3), 1.12, 0.15, M_DARK, verts=12))
    parts.append(add_cyl('lantern_cap', (0, 0, 14.0), 1.12, 0.15, M_DARK, verts=12))
    # cone roof
    parts.append(add_cyl('roof', (0, 0, 14.7), 1.3, 1.4, M_BUOY, verts=12, r2=0.05))
    # door
    parts.append(add_box('door', (0, -1.62, 1.0), (0.9, 0.12, 2.0), M_DARK))
    o = join(parts, 'IDN_Lighthouse')
    L('lighthouse built: %d parts joined' % len(parts))
    return o


# ── piece 2: dock section (8m x 3m) ─────────────────────────────────────────
def build_dock():
    parts = []
    # planks along X
    n = 16
    for i in range(n):
        x = -4.0 + (i + 0.5) * (8.0 / n)
        parts.append(add_box('plank%d' % i, (x, 0, 1.0),
                             (8.0 / n - 0.06, 3.0, 0.1), M_WOOD))
    # stringers
    parts.append(add_box('str_a', (0, -1.3, 0.85), (8.0, 0.25, 0.2), M_WOOD))
    parts.append(add_box('str_b', (0, 1.3, 0.85), (8.0, 0.25, 0.2), M_WOOD))
    # pilings (into water) + cross braces
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        for s, y in (('a', -1.3), ('b', 1.3)):
            parts.append(add_cyl('pile%s%d' % (s, i), (x, y, -0.6), 0.16, 3.4,
                                 M_WOOD, verts=10))
        parts.append(add_box('brace%d' % i, (x, 0, 0.2), (0.14, 2.9, 0.14), M_WOOD,
                             rot=(0.5, 0, 0)))
    o = join(parts, 'IDN_Dock')
    L('dock built: %d parts' % len(parts))
    return o


# ── piece 3: seawall section (8m) ───────────────────────────────────────────
def build_seawall():
    parts = []
    # random-ish granite blocks, 3 courses
    for course in range(3):
        z = 0.35 + course * 0.62
        x = -4.0
        row = 0
        while x < 3.9:
            w = random.uniform(0.8, 1.4)
            h = random.uniform(0.5, 0.62)
            parts.append(add_box('blk_c%d_%d' % (course, row),
                                 (x + w / 2, random.uniform(-0.08, 0.08), z),
                                 (w - 0.06, random.uniform(1.0, 1.3), h - 0.05),
                                 M_MOSSY,
                                 rot=(0, 0, random.uniform(-0.03, 0.03))))
            x += w
            row += 1
    # coping course
    x = -4.0
    i = 0
    while x < 3.9:
        w = random.uniform(1.0, 1.6)
        parts.append(add_box('cop%d' % i, (x + w / 2, 0, 2.0),
                             (w - 0.05, 1.35, 0.22), M_MOSSY))
        x += w
        i += 1
    o = join(parts, 'IDN_Seawall')
    L('seawall built: %d blocks' % len(parts))
    return o


# ── piece 4: fish shack (4 x 3 m) ───────────────────────────────────────────
def build_shack():
    parts = []
    # body
    parts.append(add_box('body', (0, 0, 1.25), (4.0, 3.0, 2.5), M_WOOD))
    # gable roof: two slabs
    parts.append(add_box('roof_a', (0, -0.85, 2.95), (4.4, 2.1, 0.12), M_ROOF,
                         rot=(math.radians(32), 0, 0)))
    parts.append(add_box('roof_b', (0, 0.85, 2.95), (4.4, 2.1, 0.12), M_ROOF,
                         rot=(math.radians(-32), 0, 0)))
    # gable ends (triangles approximated by small boxes)
    parts.append(add_box('gable_a', (0, -1.5, 2.8), (4.0, 0.1, 0.5), M_PLASTER))
    parts.append(add_box('gable_b', (0, 1.5, 2.8), (4.0, 0.1, 0.5), M_PLASTER))
    # door + windows + chimney
    parts.append(add_box('door', (0, -1.53, 1.0), (0.9, 0.08, 2.0), M_DARK))
    parts.append(add_box('win_a', (-1.3, -1.53, 1.6), (0.8, 0.08, 0.8), M_GLASS))
    parts.append(add_box('win_b', (1.3, -1.53, 1.6), (0.8, 0.08, 0.8), M_GLASS))
    parts.append(add_box('chimney', (1.2, 0.6, 3.3), (0.5, 0.5, 1.2), M_BRICK))
    o = join(parts, 'IDN_FishShack')
    L('shack built: %d parts' % len(parts))
    return o


# ── piece 5: prop tray ──────────────────────────────────────────────────────
def build_props():
    parts = []
    # crates
    parts.append(add_box('crate_a', (-2.0, 0, 0.35), (0.7, 0.7, 0.7), M_WOOD,
                         rot=(0, 0, 0.3)))
    parts.append(add_box('crate_b', (-1.2, 0.6, 0.28), (0.55, 0.55, 0.55), M_WOOD,
                         rot=(0, 0, -0.2)))
    parts.append(add_box('crate_c', (-1.75, 0.15, 0.95), (0.5, 0.5, 0.5), M_WOOD,
                         rot=(0, 0, 0.8)))
    # barrel
    parts.append(add_cyl('barrel', (0.2, -0.4, 0.45), 0.32, 0.9, M_WOOD, verts=14))
    parts.append(add_cyl('barrel_rim1', (0.2, -0.4, 0.2), 0.345, 0.06, M_IRON, verts=14))
    parts.append(add_cyl('barrel_rim2', (0.2, -0.4, 0.7), 0.345, 0.06, M_IRON, verts=14))
    # lobster pot: frame + slats
    px, py = 1.6, 0.5
    parts.append(add_box('pot_base', (px, py, 0.06), (0.8, 0.6, 0.12), M_IRON))
    for i in range(4):
        parts.append(add_box('pot_slat%d' % i, (px - 0.3 + i * 0.2, py, 0.4),
                             (0.06, 0.6, 0.6), M_WOOD))
    parts.append(add_box('pot_lid', (px, py, 0.74), (0.84, 0.64, 0.08), M_IRON,
                         rot=(0, 0.15, 0)))
    # buoy
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(2.6, -0.6, 0.28),
                                         segments=16, ring_count=8)
    o = bpy.context.active_object
    o.name = 'buoy'
    o.data.materials.append(M_BUOY)
    parts.append(o)
    # rope coil (torus)
    bpy.ops.mesh.primitive_torus_add(location=(-0.4, 1.0, 0.09),
                                     major_radius=0.3, minor_radius=0.07,
                                     major_segments=20, minor_segments=8)
    o = bpy.context.active_object
    o.name = 'rope'
    o.data.materials.append(M_ROPE)
    parts.append(o)
    o = join(parts, 'IDN_Props')
    L('props built: %d parts' % len(parts))
    return o


# ── studio rig + render ─────────────────────────────────────────────────────
def studio_rig():
    # ground
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = 'studio_ground'
    g.data.materials.append(M_DIRT)
    # backdrop
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 18, 12),
                                     rotation=(math.radians(90), 0, 0))
    b = bpy.context.active_object
    b.name = 'studio_backdrop'
    mb = flat_mat('M_IDN_backdrop', (0.10, 0.11, 0.12), rough=1.0)
    b.data.materials.append(mb)
    # lights: key/fill/rim area+sun
    bpy.ops.object.light_add(type='SUN', location=(8, -6, 12))
    k = bpy.context.active_object
    k.name = 'key'
    k.data.energy = 3.0
    k.data.angle = math.radians(12)
    k.rotation_euler = (math.radians(50), 0, math.radians(35))
    bpy.ops.object.light_add(type='AREA', location=(-8, -6, 6))
    f = bpy.context.active_object
    f.name = 'fill'
    f.data.energy = 400.0
    f.data.size = 8.0
    f.rotation_euler = (math.radians(60), 0, math.radians(-40))
    bpy.ops.object.light_add(type='SPOT', location=(0, 10, 9))
    r = bpy.context.active_object
    r.name = 'rim'
    r.data.energy = 800.0
    r.data.spot_size = math.radians(70)
    r.rotation_euler = (math.radians(-55), 0, 0)
    return [g, b, k, f, r]


def render_piece(obj, name, cam_loc, target, out_png, res=(720, 900), samples=32):
    # camera
    cam_data = bpy.data.cameras.new('cam_' + name)
    cam = bpy.data.objects.new('cam_' + name, cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = cam_loc
    # aim at target
    direction = (target[0] - cam_loc[0], target[1] - cam_loc[1], target[2] - cam_loc[2])
    import mathutils
    rot = mathutils.Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    cam.rotation_euler = rot
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = out_png
    # isolate: hide everything except obj + rig ground/backdrop handled by visibility
    vis = {}
    for o in scene.objects:
        if o.type == 'MESH':
            vis[o.name] = o.hide_render
            o.hide_render = not (o.name == obj.name or o.name.startswith('studio_'))
    bpy.ops.render.render(write_still=True)
    for o in scene.objects:
        if o.name in vis:
            o.hide_render = vis[o.name]
    REPORT['renders'].append({'piece': name, 'png': os.path.relpath(out_png, REPO),
                              'res': list(res), 'samples': samples})
    L('rendered %s -> %s' % (name, os.path.basename(out_png)))


def export_fbx(obj, path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True,
                             apply_scale_options='FBX_SCALE_ALL',
                             path_mode='COPY', embed_textures=False)
    size = os.path.getsize(path)
    REPORT['pieces'].append({'name': obj.name, 'fbx': os.path.relpath(path, REPO),
                             'fbx_kb': round(size / 1024, 1)})
    L('exported %s (%.1f KB)' % (obj.name, size / 1024))


def main():
    rig = studio_rig()
    builders = [
        ('IDN_Lighthouse', build_lighthouse, ((14, -18, 8), (0, 0, 7)),
         ((-16, -14, 10), (0, 0, 7))),
        ('IDN_Dock', build_dock, ((8, -9, 5), (0, 0, 0.8)),
         ((-9, -7, 4), (0, 0, 0.5))),
        ('IDN_Seawall', build_seawall, ((7, -9, 4), (0, 0, 1.2)),
         ((-8, -7, 3.5), (0, 0, 1.0))),
        ('IDN_FishShack', build_shack, ((8, -10, 5), (0, 0, 1.6)),
         ((-9, -8, 4.5), (0, 0, 1.6))),
        ('IDN_Props', build_props, ((4.5, -5, 3), (0.3, 0.2, 0.4)),
         ((-4, -4.5, 2.5), (0.3, 0.2, 0.4))),
    ]
    for name, builder, hero, side in builders:
        try:
            obj = builder()
            # center-ish target for cameras
            export_fbx(obj, os.path.join(OUT, name + '.fbx'))
            render_piece(obj, name + '_hero', hero[0], hero[1],
                         os.path.join(OUT, name + '_hero.png'))
            render_piece(obj, name + '_side', side[0], side[1],
                         os.path.join(OUT, name + '_side.png'))
            # move to staging offset so next piece builds at origin cleanly
            obj.location.x += 100
        except Exception as e:
            REPORT['errors'].append({'piece': name, 'error': repr(e)})
            L('ERROR %s: %r' % (name, e))
    # manifest
    with open(os.path.join(OUT, 'identity_manifest.json'), 'w') as f:
        json.dump(REPORT, f, indent=2)
    L('MANIFEST pieces=%d renders=%d materials=%d errors=%d'
      % (len(REPORT['pieces']), len(REPORT['renders']),
         len(REPORT['materials']), len(REPORT['errors'])))
    L('RESULT identity_kit complete')


if __name__ == '__main__':
    main()
