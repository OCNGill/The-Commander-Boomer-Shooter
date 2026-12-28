"""CRW_EDI v02 Phase B stage 3.7: MATERIAL-SPLIT suit (no separate mesh — kills the
alignment/melted-tube class), ColorRamp eyes, seated zip, softbox catchlight,
heroic low camera, noir contrast. World: Z up, 1 unit = 10cm, faces -Y, .R = -X.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--')+1:]
FBX = argv[0]; OUT = argv[1]
MH_DATA = r"C:\Users\Gillsystems Laptop\AppData\Local\hermes\tools\makehuman-core\data"
D = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)

def srgb(hexstr):
    hexstr = hexstr.lstrip('#')
    r,g,b = (int(hexstr[i:i+2],16)/255.0 for i in (0,2,4))
    def lin(c): return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
    return (lin(r), lin(g), lin(b), 1.0)

body = next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith("crw_edi"))
hair = next((o for o in bpy.data.objects if o.type=='MESH' and ("long01" in o.name or "bob" in o.name)), None)
arm  = next(o for o in bpy.data.objects if o.type=='ARMATURE')
print("BODY", body.name, "HAIR", hair.name if hair else None)

# ================= MATERIALS =================
skin_png = os.path.join(MH_DATA, "skins", "young_caucasian_female2", "young_lightskinned_female_diffuse2.png")
mat = body.data.materials[0]; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
tex = next((n for n in nt.nodes if n.type=='TEX_IMAGE'), None)
if tex is None:
    tex = nt.nodes.new('ShaderNodeTexImage')
    uv = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(uv.outputs['UV'], tex.inputs['Vector'])
if os.path.exists(skin_png): tex.image = bpy.data.images.load(skin_png)
mixn = nt.nodes.new('ShaderNodeMix'); mixn.data_type='RGBA'; mixn.blend_type='MULTIPLY'
mixn.inputs['Factor'].default_value = 0.30
mixn.inputs[7].default_value = srgb('#F0D8C2')
nt.links.new(tex.outputs['Color'], mixn.inputs[6])
_warm = nt.nodes.new('ShaderNodeMix'); _warm.data_type='RGBA'; _warm.blend_type='MULTIPLY'
_warm.inputs['Factor'].default_value = 0.35
_warm.inputs[7].default_value = srgb('#E8C2A6')
nt.links.new(mixn.outputs[2], _warm.inputs[6])
nt.links.new(_warm.outputs[2], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.58
try:
    bsdf.inputs['Specular IOR Level'].default_value = 0.3
    bsdf.inputs['Subsurface Weight'].default_value = 0.05
    bsdf.inputs['Subsurface Radius'].default_value = (0.006, 0.0025, 0.0015)
    bsdf.inputs['Emission Strength'].default_value = 0.0
except KeyError: pass
# pore micro-detail: two-octave Noise (OBJECT coords — Generated spans the whole body = mottle) -> Bump
_tc = nt.nodes.new('ShaderNodeTexCoord')
_pnoise = nt.nodes.new('ShaderNodeTexNoise')
_pnoise.inputs['Scale'].default_value = 60.0
_pnoise.inputs['Detail'].default_value = 8.0
_pnoise.inputs['Roughness'].default_value = 0.7
nt.links.new(_tc.outputs['Object'], _pnoise.inputs['Vector'])
_pnoise2 = nt.nodes.new('ShaderNodeTexNoise')
_pnoise2.inputs['Scale'].default_value = 150.0
_pnoise2.inputs['Detail'].default_value = 6.0
nt.links.new(_tc.outputs['Object'], _pnoise2.inputs['Vector'])
_pmix = nt.nodes.new('ShaderNodeMix'); _pmix.data_type='RGBA'; _pmix.blend_type='ADD'
_pmix.inputs['Factor'].default_value = 0.35
nt.links.new(_pnoise.outputs['Fac'], _pmix.inputs[6])
nt.links.new(_pnoise2.outputs['Fac'], _pmix.inputs[7])
_pbump = nt.nodes.new('ShaderNodeBump')
_pbump.inputs['Strength'].default_value = 0.18
_pbump.inputs['Distance'].default_value = 0.004
nt.links.new(_pmix.outputs[2], _pbump.inputs['Height'])
nt.links.new(_pbump.outputs['Normal'], bsdf.inputs['Normal'])
# roughness variation: breaks the uniform waxy sheen
_rn = nt.nodes.new('ShaderNodeTexNoise')
_rn.inputs['Scale'].default_value = 120.0
nt.links.new(_tc.outputs['Object'], _rn.inputs['Vector'])
_mr = nt.nodes.new('ShaderNodeMapRange')
_mr.inputs['From Min'].default_value = 0.35
_mr.inputs['From Max'].default_value = 0.65
_mr.inputs['To Min'].default_value = 0.48
_mr.inputs['To Max'].default_value = 0.56
nt.links.new(_rn.outputs['Fac'], _mr.inputs['Value'])
nt.links.new(_mr.outputs['Result'], bsdf.inputs['Roughness'])
print("SKIN_PORE_BUMP")

# EYES: luminance -> ColorRamp (deterministic: pupil black, iris blue-grey, sclera warm white)
eye = next((o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith("high-poly")), None)
if eye and eye.data.materials:
    em = eye.data.materials[0]; ent = em.node_tree
    eb = next((n for n in ent.nodes if n.type=='BSDF_PRINCIPLED'), None)
    # find the texture that ACTUALLY feeds Base Color (link-derived, not node order)
    bc_links = list(eb.inputs['Base Color'].links) if eb else []
    etex = bc_links[0].from_node if bc_links else None
    if eb:
        for l in bc_links: ent.links.remove(l)
        # force opaque + zero emission (kill any alpha-glass or glow contribution)
        for l in list(eb.inputs['Alpha'].links): ent.links.remove(l)
        eb.inputs['Alpha'].default_value = 1.0
        try: eb.inputs['Emission Strength'].default_value = 0.0
        except KeyError: pass
        if etex and etex.type == 'TEX_IMAGE':
            bw = ent.nodes.new('ShaderNodeRGBToBW')
            ramp = ent.nodes.new('ShaderNodeValToRGB')
            cr = ramp.color_ramp
            cr.elements[0].position = 0.0;  cr.elements[0].color = srgb('#0A0A0C')   # pupil
            cr.elements[1].position = 1.0;  cr.elements[1].color = srgb('#EAE4DA')   # sclera
            e_mid = cr.elements.new(0.30); e_mid.color = srgb('#2E3E4E')   # limbal ring (lifted off near-black)
            e_iris = cr.elements.new(0.48); e_iris.color = srgb('#5E7A94') # blue-grey iris
            e_edge = cr.elements.new(0.68); e_edge.color = srgb('#8FA8BC') # iris light edge
            ent.links.new(etex.outputs['Color'], bw.inputs['Color'])
            ent.links.new(bw.outputs['Val'], ramp.inputs['Fac'])
            # DIRECT tint (stage 4.11): NORMAL mix toward blue-grey keeps the source
            # texture's iris fibers + limbal ring intact; the luminance-ramp path collapsed
            # the iris to near-black (stop positions fought the texture distribution).
            _gam = ent.nodes.new('ShaderNodeGamma'); _gam.inputs['Gamma'].default_value = 1.7
            ent.links.new(etex.outputs['Color'], _gam.inputs['Color'])
            _tint = ent.nodes.new('ShaderNodeMix'); _tint.data_type='RGBA'; _tint.blend_type='MIX'
            _tint.inputs['Factor'].default_value = 0.45
            _tint.inputs[7].default_value = srgb('#5E7A94')
            ent.links.new(_gam.outputs['Color'], _tint.inputs[6])
            ent.links.new(_tint.outputs[2], eb.inputs['Base Color'])
            # faint emission cheat: iris stays readable inside a shadowed socket
            try:
                eb.inputs['Emission Color'].default_value = srgb('#5E7A94')
                eb.inputs['Emission Strength'].default_value = 0.22
            except KeyError: pass
            print("EYES_RAMP tex=", etex.image.name if etex.image else None)
        else:
            eb.inputs['Base Color'].default_value = srgb('#5E7A94')
            print("EYES_FLAT fallback")
        eb.inputs['Roughness'].default_value = 0.08
        try: eb.inputs['Coat Weight'].default_value = 1.0; eb.inputs['Coat Roughness'].default_value = 0.03
        except KeyError: pass

def retint_prefix(prefix, hexcol, rough=0.5, coat=0.0):
    ob = next((o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(prefix)), None)
    if not ob or not ob.data.materials: return
    m = ob.data.materials[0]; t = m.node_tree
    b = next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'), None)
    if not b: return
    for l in list(b.inputs['Base Color'].links): t.links.remove(l)
    b.inputs['Base Color'].default_value = srgb(hexcol)
    b.inputs['Roughness'].default_value = rough
    try: b.inputs['Coat Weight'].default_value = coat
    except KeyError: pass

retint_prefix("teeth", "#5E554A", rough=0.45)
retint_prefix("eyebrow", "#2E2015", rough=0.55)
retint_prefix("eyelash", "#150E09", rough=0.55)
if hair:
    m = hair.data.materials[0]; t = m.node_tree
    b = next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'), None)
    tx = next((n for n in t.nodes if n.type=='TEX_IMAGE'), None)
    if b:
        for l in list(b.inputs['Base Color'].links): t.links.remove(l)
        if tx and tx.image:
            mx = t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'
            mx.inputs['Factor'].default_value = 0.72
            mx.inputs[7].default_value = srgb('#8F3D1C')
            t.links.new(tx.outputs['Color'], mx.inputs[6])
            t.links.new(mx.outputs[2], b.inputs['Base Color'])
        else:
            b.inputs['Base Color'].default_value = srgb('#9C4221')
        b.inputs['Roughness'].default_value = 0.78
        try: b.inputs['Coat Weight'].default_value = 0.0
        except KeyError: pass
        # strand breakup: fine noise bump so the shell reads as hair, not a helmet
        _hn = nt.nodes.new('ShaderNodeTexNoise')
        _hn.inputs['Scale'].default_value = 55.0
        _hn.inputs['Detail'].default_value = 6.0
        _hb = nt.nodes.new('ShaderNodeBump')
        _hb.inputs['Strength'].default_value = 0.12
        _hb.inputs['Distance'].default_value = 0.02
        nt.links.new(_hn.outputs['Fac'], _hb.inputs['Height'])
        nt.links.new(_hb.outputs['Normal'], b.inputs['Normal'])
        _hsub = hair.modifiers.new('HairSmooth', 'SUBSURF'); _hsub.levels = 2; _hsub.render_levels = 2
        print("HAIR_COPPER+SUBSURF")

# ================= POSE (IK) =================
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
pb = arm.pose.bones

def make_empty(name, loc):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.5; e.location = loc
    bpy.context.collection.objects.link(e)
    return e

tgt_R = make_empty("IK_R", (-2.6, -3.8, 13.0))
pole_R = make_empty("POLE_R", (-10.0, -1.0, 11.0))
tgt_L = make_empty("IK_L", (2.0, -0.9, 10.9))     # ON the hip (waist half-width ~1.5-1.8)
pole_L = make_empty("POLE_L", (7.0, 7.0, 11.5))

for side, tgt, pole in (("R", tgt_R, pole_R), ("L", tgt_L, pole_L)):
    bn = f"lowerarm02.{side}"
    if bn not in pb: print("IK_SKIP", bn); continue
    c = pb[bn].constraints.new('IK')
    c.target = tgt; c.chain_count = 3
    c.pole_target = pole; c.pole_angle = 0.0
    c.use_tail = True

def rot(bone, x=0, y=0, z=0):
    if bone not in pb: return
    b = pb[bone]; b.rotation_mode='XYZ'
    b.rotation_euler = Euler((D(x),D(y),D(z)),'XYZ')

# MODERATE flexion all chains (negative = true flexion per 4.14 sign discovery); rod rides through the grip
for f in (1,2):
    rot(f"finger{f}-1.R", x=-20); rot(f"finger{f}-2.R", x=-26); rot(f"finger{f}-3.R", x=-18)
for f in (3,4):
    rot(f"finger{f}-1.R", x=-14); rot(f"finger{f}-2.R", x=-18); rot(f"finger{f}-3.R", x=-12)
for _tb in ("thumb1-1.R", "thumb1-2.R", "thumb1-3.R"):
    rot(_tb, x=26)
rot("finger5-1.R", x=-10); rot("finger5-2.R", x=-12); rot("finger5-3.R", x=-8)
for f in (1,2,3,4,5):
    rot(f"finger{f}-1.L", x=8); rot(f"finger{f}-2.L", x=10); rot(f"finger{f}-3.L", x=7)
rot("head", x=-2, z=5)
rot("neck03", x=1.5, z=2)
rot("spine03", x=1, z=-2)
rot("spine02", x=0.8, z=-1.2)

bpy.context.view_layer.update()
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.visual_transform_apply()
for b in pb:
    for c in list(b.constraints): b.constraints.remove(c)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
print("POSE_BAKED")

def bone_world(bname, tail=False):
    b = arm.pose.bones.get(bname)
    if not b: return Vector((0,0,0))
    mw = arm.matrix_world
    if tail: return mw @ (b.matrix @ Vector((0, b.length, 0)))
    return mw @ b.matrix.translation
wrist_R = bone_world("wrist.R")
wrist_L = bone_world("wrist.L")
tip_R1 = bone_world("finger1-3.R", tail=True)
tip_R2 = bone_world("finger2-3.R", tail=True)
print("WRIST_R", tuple(round(v,2) for v in wrist_R), "WRIST_L", tuple(round(v,2) for v in wrist_L))

# ================= SUIT: MATERIAL SPLIT ON THE BODY MESH =================
# slot 0 = skin (existing), slot 1 = BLACK ICE latex. Feet -> suit (bootie read).
# Hands + head -> skin.
suit_mat = bpy.data.materials.new("EDI_Suit"); suit_mat.use_nodes = True
sb = suit_mat.node_tree.nodes["Principled BSDF"]
sb.inputs['Base Color'].default_value = srgb('#0E1426')
sb.inputs['Roughness'].default_value = 0.12
try:
    sb.inputs['Coat Weight'].default_value = 1.0
    sb.inputs['Coat Roughness'].default_value = 0.06
except KeyError: pass
body.data.materials.append(suit_mat)
# slot 2: matte boot leather — material-level bootie (feet region), no box geometry
boot_mat = bpy.data.materials.new("BootMatte"); boot_mat.use_nodes = True
_btmb = boot_mat.node_tree.nodes["Principled BSDF"]
_btmb.inputs['Base Color'].default_value = srgb('#0E1426')
_btmb.inputs['Roughness'].default_value = 0.62
try:
    _btmb.inputs['Coat Weight'].default_value = 0.0
    _btmb.inputs['Specular IOR Level'].default_value = 0.30
except (KeyError, TypeError):
    pass
body.data.materials.append(boot_mat)
# boot material on ANY separate foot-zone mesh (e.g. high-polyMesh feet overlay)
for o in bpy.data.objects:
    if o.type != 'MESH' or o is body: continue
    ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    zmin = min(v.z for v in ws); zmax = max(v.z for v in ws)
    print("MESH_OBJ", o.name, len(o.data.vertices), "z[", round(zmin,2), round(zmax,2), "]")
    if zmin < 0.6:  # reaches the floor zone: contains foot geometry
        if boot_mat.name not in [m.name for m in o.data.materials if m]:
            o.data.materials.append(boot_mat)
        bi = [i for i, m in enumerate(o.data.materials) if m and m.name == boot_mat.name][0]
        n = 0
        for poly in o.data.polygons:
            wc = o.matrix_world @ poly.center
            if wc.z < 1.3:
                poly.material_index = bi; n += 1
        print("FOOT_BOOT_APPLIED", o.name, n)

HAND_PREFIX = ("finger", "metacarpal", "wrist.")
HEAD_GROUPS = {"head", "jaw", "chin", "tongue", "teeth", "eyebrow", "eyelash", "eye", "eye.L", "eye.R", "nose", "ear", "ear.L", "ear.R", "lip", "tongue01"}
# note: head/face detail lives in SEPARATE objects; on the body mesh the "head" group
# plus neck03-and-above Z handles the skull. Use head group + Z-plane 15.9.
body_vgroups = body.vertex_groups
head_idx = {g.index: g.name for g in body_vgroups}
def vert_is_skin(v):
    for g in v.groups:
        w = g.weight
        if w < 0.35: continue
        name = body_vgroups[g.group].name
        if name.startswith(HAND_PREFIX): return True
        if name == "head": return True
    return False
mw = body.matrix_world
n_suit = 0; n_skin = 0; n_boot = 0
for poly in body.data.polygons:
    c = poly.center
    wc = mw @ c
    # head Z-cut (world): above 15.9 = bare head/neck line -> skin
    if wc.z >= 15.9:
        poly.material_index = 0; n_skin += 1; continue
    is_skin = False
    for vi in poly.vertices:
        if vert_is_skin(body.data.vertices[vi]): is_skin = True; break
    if is_skin:
        poly.material_index = 0; n_skin += 1
    elif wc.z < 1.15:
        poly.material_index = 1; n_boot += 1   # zentai: feet = suit material (continuous garment)
    else:
        poly.material_index = 1; n_suit += 1
body.data.update()
print("SUIT_SPLIT faces suit=%d skin=%d boot=%d" % (n_suit, n_skin, n_boot))
# foot-zone forensics: what material index lives at low z, and what are the slots?
from collections import Counter as _C
_hist = _C()
for _p in body.data.polygons:
    _wc = mw @ _p.center
    _hist[(_p.material_index, 'low' if _wc.z < 1.3 else 'hi')] += 1
print("SPLIT_HIST", dict(_hist))
print("BODY_SLOTS", [m.name if m else None for m in body.data.materials])

# BVH of posed body (world space) for zip raycasts
deps = bpy.context.evaluated_depsgraph_get()
body_ev = body.evaluated_get(deps)
ev_mesh = body_ev.to_mesh()
from mathutils.bvhtree import BVHTree
bvh_verts = [mw @ v.co for v in ev_mesh.vertices]
bvh_polys = [list(p.vertices) for p in ev_mesh.polygons]
bvh = BVHTree.FromPolygons(bvh_verts, bvh_polys)
body_ev.to_mesh_clear()
def surface_y(x, z):
    hit = bvh.ray_cast(Vector((x, -20.0, z)), Vector((0,1,0)), 60.0)
    return hit[0].y if hit[0] else None

# ================= PROPS =================
gun = bpy.data.materials.new("Gunmetal"); gun.use_nodes = True
gb = gun.node_tree.nodes["Principled BSDF"]
gb.inputs['Base Color'].default_value = srgb('#8E96A0')
gb.inputs['Metallic'].default_value = 1.0
gb.inputs['Roughness'].default_value = 0.16

def strip(name, pts_xz, depth=0.028, lift=0.03):
    pts = []
    for x, z in pts_xz:
        y = surface_y(x, z)
        if y is None: y = -3.0
        pts.append((x, y - lift, z))
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions='3D'
    cu.bevel_depth = depth; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i,p in enumerate(pts):
        bp = sp.bezier_points[i]; bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(gun)
    bpy.context.collection.objects.link(ob)
    return ob
# deep-V zip, seated tight on the suit surface
strip("ZipV_L", [(0.5,15.3), (0.28,14.8), (0.0,14.1)])
strip("ZipV_R", [(-0.5,15.3), (-0.28,14.8), (0.0,14.1)])
strip("ZipC",  [(0.0,14.1), (0.0,12.8), (0.0,11.3), (0.0,10.2)])
# chain cuff on right wrist
cuff_loc = wrist_R + Vector((0,0,0.3))
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.055, location=cuff_loc)
cuff = bpy.context.active_object; cuff.name="Cuff"
cuff.data.materials.append(gun)
for i in range(6):
    a = i*math.pi/3
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=cuff_loc + Vector((0.3*math.cos(a), 0.3*math.sin(a), 0)))
    st = bpy.context.active_object; st.name=f"Stud{i}"
    st.data.materials.append(gun)
# gunmetal rings x2 — dedicated bright material (shared 'gun' read as flat dark bands)
ring_mat = bpy.data.materials.new("RingGunmetal")
ring_mat.use_nodes = True
_rn = ring_mat.node_tree.nodes.get("Principled BSDF")
if _rn:
    _rn.inputs['Base Color'].default_value = srgb('#B8C0C8')
    _rn.inputs['Roughness'].default_value = 0.10
    try: _rn.inputs['Metallic'].default_value = 1.0
    except KeyError: pass
for bn, rr in (("finger1-2.R", 0.085), ("finger3-2.R", 0.08)):
    b = arm.pose.bones.get(bn)
    if not b: continue
    p = arm.matrix_world @ b.matrix.translation
    bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.02, location=p)
    rg = bpy.context.active_object; rg.name = f"Ring_{bn}"
    rg.data.materials.append(ring_mat)

# (boots are material-level now — suit split slot 2 assigns the matte bootie zone)

# ================= CIGARETTE (rests ON the fingers, angled outward-forward-up) =================
pinch = (tip_R1 + tip_R2) / 2
hand_fwd = (pinch - wrist_R)
if hand_fwd.length < 0.05: hand_fwd = Vector((0,-1,-0.2))
hand_fwd = hand_fwd.normalized()
fdir = (tip_R1 - bone_world("finger1-1.R")) + (tip_R2 - bone_world("finger2-1.R"))
if fdir.length < 0.05: fdir = hand_fwd
fdir = fdir.normalized()
# cigarette: find the REAL mesh fingertips (bone tails can sit inset -> floating cig)
def bone_dir(bname):
    b = arm.pose.bones.get(bname)
    if not b: return Vector((0,0,-1))
    h = arm.matrix_world @ b.matrix.translation
    t = arm.matrix_world @ (b.matrix @ Vector((0, b.length, 0)))
    d = t - h
    return d.normalized() if d.length > 1e-6 else Vector((0,0,-1))
def mesh_tip(btail, fdir, rad=0.35):
    # search the EVALUATED (posed) mesh — body.data is rest-pose, pose lives in the armature modifier
    best = None; bp = -1e9
    for wv in bvh_verts:
        off = wv - btail
        if off.length <= rad:
            p = off.dot(fdir)
            if p > bp: bp = p; best = wv
    if best is None: return btail
    print("MESH_TIP moved", round((best-btail).length, 3))
    return best
tip_R1m = mesh_tip(tip_R1, bone_dir("finger1-3.R"))
tip_R2m = mesh_tip(tip_R2, bone_dir("finger2-3.R"))
pinch_m = (tip_R1m + tip_R2m)/2
# rod through the 3-fingertip CENTROID; back end buried in the fist mass = held read
cig_dir = (hand_fwd + Vector((0,0,0.30))).normalized()
cig_pos = (tip_R1m + tip_R2m) / 2.0
cig_len = 0.95; cig_r = 0.045
bpy.ops.mesh.primitive_cylinder_add(radius=cig_r, depth=cig_len, location=cig_pos + cig_dir*0.125)
cig = bpy.context.active_object; cig.name="Cigarette"
cm = bpy.data.materials.new("CigPaper"); cm.use_nodes=True
cb = cm.node_tree.nodes["Principled BSDF"]
cb.inputs['Base Color'].default_value = srgb('#EFECE4'); cb.inputs['Roughness'].default_value = 0.5
cig.data.materials.append(cm)
cig.rotation_euler = cig_dir.to_track_quat('Z','Y').to_euler()
tip_pos = cig_pos + cig_dir*0.62
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=tip_pos)
emb = bpy.context.active_object; emb.name="Ember"
emb.rotation_euler = cig_dir.to_track_quat('Z','Y').to_euler()
emb.scale = (1.0, 1.0, 0.5)  # flatten along rod = glowing tip face
em = bpy.data.materials.new("Ember"); em.use_nodes=True
ent2 = em.node_tree; eb2 = ent2.nodes["Principled BSDF"]
eb2.inputs['Base Color'].default_value = srgb('#2A0A00')
try:
    eb2.inputs['Emission Color'].default_value = srgb('#FF3300')
    eb2.inputs['Emission Strength'].default_value = 4.0
except KeyError: pass
emb.data.materials.append(em)
# local ember glow so the tip lights the fingers (AgX-safe at low strength)
_pl = bpy.data.lights.new("EmberGlow", 'POINT'); _pl.energy = 15; _pl.color = srgb('#FF5A1E')[:3]; _pl.shadow_soft_size = 0.12
_plo = bpy.data.objects.new("EmberGlow", _pl); _plo.location = tip_pos; bpy.context.collection.objects.link(_plo)
ash_pos = cig_pos + cig_dir*0.48
bpy.ops.mesh.primitive_cylinder_add(radius=cig_r*1.15, depth=0.14, location=ash_pos)
ash = bpy.context.active_object; ash.name="Ash"
am = bpy.data.materials.new("Ash"); am.use_nodes=True
ab = am.node_tree.nodes["Principled BSDF"]
ab.inputs['Base Color'].default_value = srgb('#9A938C'); ab.inputs['Roughness'].default_value = 0.95
ash.data.materials.append(am)
ash.rotation_euler = cig.rotation_euler
print("PROP_PLACED pinch=", tuple(round(v,2) for v in pinch), "cig_pos=", tuple(round(v,2) for v in cig_pos))

# ================= WORLD / FLOOR / LIGHTS =================
bpy.ops.mesh.primitive_plane_add(size=400, location=(0,0,0))
floor = bpy.context.active_object
mf = bpy.data.materials.new("Floor"); mf.use_nodes=True
b2 = mf.node_tree.nodes["Principled BSDF"]
b2.inputs["Base Color"].default_value = srgb('#0A0A0F'); b2.inputs["Roughness"].default_value = 0.9
floor.data.materials.append(mf)
world = bpy.data.worlds.new("W"); bpy.context.scene.world = world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value = srgb('#07090F')
world.node_tree.nodes["Background"].inputs[1].default_value = 0.06

def add_light(name, loc, energy, size, color, aim):
    ld = bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.size=size; ld.color=color
    ld.use_shadow=True
    lo = bpy.data.objects.new(name, ld); lo.location=loc; bpy.context.collection.objects.link(lo)
    d = Vector(aim)-Vector(loc)
    lo.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    return lo

# noir: hard key, low fill, strong rims
body_lights = {
 'Key':  add_light("Key",  (28,-16,22), 85000, 3, (1.0,0.97,0.92), (0,0,12)),
 'Fill': add_light("Fill", (-26,-18,10), 800, 20, (0.72,0.8,1.0), (0,0,11)),
 'Rim':  add_light("Rim",  (-5,28,26),  700000, 2, (1.0,0.87,0.72), (0,0,14)),
 'Rim2': add_light("Rim2", (16,22,12),  40000, 5, (0.88,0.94,1.0), (0,0,12)),
 # warm hair/shoulder rim from high rear-right — crisp separation edge for the hero angle
 'HairRim': add_light("HairRim", (8,26,28), 300000, 1.8, (1.0,0.82,0.6), (0,0,16)),
 'RimL':   add_light("RimL", (-22,14,22), 180000, 2.5, (0.7,0.8,1.0), (0,0,12)),
}
face_lights = {
 # Rembrandt side-key: HARD side light dominates; catchlight small+weak (crisp specular, NOT flat fill)
 'FKey':  add_light("FKey", (10,-0.5,19.5), 10000, 1.8, (1.0,0.95,0.88), (0,-0.8,17.0)),
 'FFill': add_light("FFill",(-8,-7,16.8), 2000, 5, (1.0,0.93,0.87), (0,-1,17.0)),
 'FRim':  add_light("FRim", (-3,10,18.2), 18000, 3, (0.92,0.95,1.0), (0,0,17.2)),
 'CatchC': add_light("CatchC",(3.0,-11.8,17.3), 12000, 0.8, (1,1,1), (0,-1,17.1)),
}
def set_lights(which):
    for o in body_lights.values(): o.hide_render = (which!='body')
    for o in face_lights.values(): o.hide_render = (which!='face')

# ================= CAMERAS =================
def add_cam(name, loc, look, lens=85):
    cd = bpy.data.cameras.new(name); cd.lens=lens
    co = bpy.data.objects.new(name, cd); co.location=loc; bpy.context.collection.objects.link(co)
    d = Vector(look)-Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    return co

cams = {
 "front":   (add_cam("CamFront",(0,-52,9.0),(0,0,9.8),50), 'body'),
 "side":    (add_cam("CamSide",(52,0,9.0),(0,0,9.8),50), 'body'),
 "hero34":  (add_cam("CamHero",(-34,-36,7.5),(0,0,10.6),50), 'body'),   # LOW heroic angle
 "back":    (add_cam("CamBack",(6,50,10.0),(0,0,9.8),50), 'body'),
 "face":    (add_cam("CamFace",(3.0,-13.0,17.5),(0,-0.5,17.0),85), 'face'),
 "face34":  (add_cam("CamFace34",(-8,-9.5,17.8),(0,-0.5,17.0),85), 'face'),
 "suitdetail": (add_cam("CamSuit",(-7,-15,13.5),(0,-3,13.0),85), 'body'),
 "handdetail": (add_cam("CamHand",(-7.5,-10.5,14.2),tuple(cig_pos),85), 'body'),
}

sc = bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples=64
try: sc.eevee.use_raytracing=False   # OFF: RT was producing vertical ghost streaks on skin/hand
except AttributeError: pass
sc.render.resolution_x=810; sc.render.resolution_y=1215
sc.render.image_settings.file_format='PNG'
# noir contrast: AgX Punchy look + negative exposure; fog-glow bloom so ember/catchlights bleed
try:
    sc.view_settings.view_transform = 'AgX'
    for _lk in ('AgX - Punchy', 'Punchy', 'AgX - Base'):
        try:
            sc.view_settings.look = _lk; break
        except TypeError:
            continue
except Exception:
    pass
sc.view_settings.exposure = -0.4
sc.use_nodes = True
_ct = sc.node_tree; _ct.nodes.clear()
_rl = _ct.nodes.new('CompositorNodeRLayers')
_cp = _ct.nodes.new('CompositorNodeComposite')
_ct.links.new(_rl.outputs['Image'], _cp.inputs['Image'])
print("GLARE_OFF")  # removed: FOG_GLOW bloomed suit speculars into ghost streaks + starburst ember

for tag in ("front","face","face34","hero34","suitdetail","handdetail","side","back"):
    cam, rig = cams[tag]
    sc.camera = cam; set_lights(rig)
    if tag in ("face","face34"):
        sc.render.resolution_x=1080; sc.render.resolution_y=1080
    else:
        sc.render.resolution_x=810; sc.render.resolution_y=1215
    sc.render.filepath = os.path.join(OUT, f"stage416_{tag}.png")
    bpy.ops.render.render(write_still=True)
    print("STAGE416_RENDER", tag)
# deliverable: full scene .blend (procedural materials, lights, pose, props)
try:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "CRW_EDI_BLACKICE_v02.blend"))
    print("BLEND_SAVED")
except Exception as _be:
    print("BLEND_SAVE_FAIL", _be)
print("STAGE414_DONE")