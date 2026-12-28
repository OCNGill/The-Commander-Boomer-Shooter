"""crew_rerender_cycles.py — crew v1 blockout evidence re-render (Cycles CPU).

The 2026-12 era out_crew/*_reveal.png renders are BLANK (EEVEE-headless failure
class: near-white canvas, stray magenta specks — verified by vision 2026-12-28).
"No screenshots = no score": this script re-renders the four crew FBXs with
Cycles CPU (the fleet's proven headless renderer) so the crew fixlists can be
grounded in real evidence instead of blank frames.

Outputs: Tools/blender/out_crew_rerender/
  CREW_<name>_hero.png, CREW_<name>_side.png (720x900, Cycles CPU 32 samples)
  crew_rerender_manifest.json — per render: mean luma, subject pixel fraction,
  blank-check verdict (a render is only evidence if it has a subject).
"""
import bpy
import os
import math
import json
import mathutils

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(REPO, 'Tools', 'blender', 'out_crew')
OUT = os.path.join(REPO, 'Tools', 'blender', 'out_crew_rerender')
os.makedirs(OUT, exist_ok=True)

CREW = ['CREW_HERMES', 'CREW_LIARA', 'CREW_GEORDI', 'CREW_EDI']
MANIFEST = {'renders': [], 'errors': [], 'note':
            'Cycles CPU re-render of out_crew v1 blockouts; replaces blank EEVEE '
            'reveal PNGs as the evidence set for the crew fixlist pass.'}


def L(m):
    print('[CREWRR] ' + str(m), flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'


def flat_mat(name, rgb, rough=0.8, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m


# studio: dark ground + backdrop + key/fill/rim (kitbash-proven energies)
M_GROUND = flat_mat('rr_ground', (0.07, 0.075, 0.08), rough=0.95)
M_BACK = flat_mat('rr_back', (0.09, 0.10, 0.11), rough=1.0)

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
g = bpy.context.active_object
g.name = 'rr_ground'
g.data.materials.append(M_GROUND)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 9, 7),
                                 rotation=(math.radians(90), 0, 0))
b = bpy.context.active_object
b.name = 'rr_back'
b.data.materials.append(M_BACK)

bpy.ops.object.light_add(type='SUN', location=(6, -5, 9))
k = bpy.context.active_object
k.data.energy = 2.5
k.data.angle = math.radians(15)
k.rotation_euler = (math.radians(55), 0, math.radians(40))
bpy.ops.object.light_add(type='AREA', location=(-6, -4, 4))
f = bpy.context.active_object
f.data.energy = 250.0
f.data.size = 6.0
f.rotation_euler = (math.radians(65), 0, math.radians(-45))
bpy.ops.object.light_add(type='SPOT', location=(0, 7, 6))
r = bpy.context.active_object
r.data.energy = 500.0
r.data.spot_size = math.radians(80)
r.rotation_euler = (math.radians(-60), 0, 0)


def aim(cam, target):
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def probe(path):
    """Blank-check: mean luma + fraction of pixels differing from background."""
    img = bpy.data.images.load(path)
    w, h = img.size
    px = list(img.pixels)  # RGBA flat, bottom-up
    n = w * h
    step = 7  # sample every 7th pixel — plenty for stats
    lumas = []
    diff_count = 0
    bg = (px[0], px[1], px[2])  # corner pixel ~ background
    for i in range(0, n, step):
        r_, g_, b_ = px[i * 4], px[i * 4 + 1], px[i * 4 + 2]
        lumas.append(0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_)
        if abs(r_ - bg[0]) + abs(g_ - bg[1]) + abs(b_ - bg[2]) > 0.12:
            diff_count += 1
    mean = sum(lumas) / max(1, len(lumas))
    frac = diff_count / max(1, len(lumas))
    bpy.data.images.remove(img)
    return {'mean_luma': round(mean, 1), 'subject_frac': round(frac, 4),
            'blank': frac < 0.02 or mean > 0.92}


def render(name, cam_loc, target, out_png):
    cam_data = bpy.data.cameras.new('cam_' + name)
    cam_data.lens = 50
    cam = bpy.data.objects.new('cam_' + name, cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = cam_loc
    aim(cam, target)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 32
    scene.render.resolution_x, scene.render.resolution_y = 720, 900
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    stats = probe(out_png)
    MANIFEST['renders'].append({'name': name, 'png': os.path.relpath(out_png, REPO),
                                **stats})
    L('rendered %s mean_luma=%.1f subject_frac=%.3f blank=%s'
      % (name, stats['mean_luma'], stats['subject_frac'], stats['blank']))


for crew_name in CREW:
    fbx = os.path.join(SRC, crew_name + '.fbx')
    try:
        # clean scene objects (keep rig)
        bpy.ops.object.select_all(action='SELECT')
        for o in bpy.context.selected_objects:
            if not o.name.startswith('rr_') and o.type in ('MESH',):
                o.select_set(False)
        bpy.ops.object.select_all(action='DESELECT')
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and not o.name.startswith('rr_'):
                bpy.data.objects.remove(o, do_unlink=True)
        bpy.ops.import_scene.fbx(filepath=fbx)
        imported = [o for o in bpy.context.selected_objects if o.type == 'MESH']
        if not imported:
            imported = [o for o in bpy.data.objects
                        if o.type == 'MESH' and not o.name.startswith('rr_')]
        if not imported:
            raise RuntimeError('no mesh imported from %s' % fbx)
        # frame: character ~1.75m tall at origin
        hero_png = os.path.join(OUT, crew_name + '_hero.png')
        side_png = os.path.join(OUT, crew_name + '_side.png')
        render(crew_name + '_hero', (2.2, -3.2, 1.5), (0, 0, 0.95), hero_png)
        render(crew_name + '_side', (-3.2, -1.6, 1.3), (0, 0, 0.95), side_png)
        # remove imported meshes before next crew
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and not o.name.startswith('rr_'):
                bpy.data.objects.remove(o, do_unlink=True)
    except Exception as e:
        MANIFEST['errors'].append({'crew': crew_name, 'error': repr(e)})
        L('ERROR %s: %r' % (crew_name, e))

with open(os.path.join(OUT, 'crew_rerender_manifest.json'), 'w') as f:
    json.dump(MANIFEST, f, indent=2)
blank_n = len([r for r in MANIFEST['renders'] if r.get('blank')])
L('RESULT crew_rerender renders=%d errors=%d blank=%d'
  % (len(MANIFEST['renders']), len(MANIFEST['errors']), blank_n))
