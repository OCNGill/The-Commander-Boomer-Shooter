import bpy
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
body = bpy.data.objects['crw_edi_blackice_v02Mesh']
arm = bpy.data.objects['deform']

# --- 1) CamHand probe: which hand is it framing? ---
def hand_center(suffix):
    g = body.vertex_groups.get('finger1-2.' + suffix)
    if not g: return None
    vids = [v.index for v in body.data.vertices if any(w.group == g.index and w.weight > 0.4 for w in v.groups)]
    if not vids: return None
    dg = bpy.context.evaluated_depsgraph_get()
    bme = body.evaluated_get(dg).to_mesh()
    pts = [body.matrix_world @ bme.vertices[i].co for i in vids[:20]]
    return sum(pts, Vector()) / len(pts)
rh, lh = hand_center('R'), hand_center('L')
cam = bpy.data.objects['CamHand']
cp = cam.matrix_world.translation
print('CAMHAND_POS', tuple(round(v,2) for v in cp), '| RH', tuple(round(v,2) for v in rh) if rh else None, '| LH', tuple(round(v,2) for v in lh) if lh else None)
if rh and lh:
    dR, dL = (cp-rh).length, (cp-lh).length
    print('CAMHAND_DIST R', round(dR,2), 'L', round(dL,2), '->', 'AIMED_RIGHT' if dR < dL else 'AIMED_LEFT(MISAIRED)')
    if dL < dR:
        # re-aim to right hand: offset front-right, track hand
        cam.location = rh + Vector((0.5, -2.4, 0.5))
        d = (rh - cam.location).normalized()
        cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
        print('CAMHAND_REAIMED_TO_RIGHT', tuple(round(v,2) for v in cam.location))

# --- 2) HAIR: bypass MULTIPLY Mix, Tex -> copper Mix.001 @ 0.85 ---
mat = bpy.data.materials['long01']
nt = mat.node_tree
tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
mix_new = nt.nodes['Mix.001']
nt.links.new(tex.outputs['Color'], mix_new.inputs[6])
mix_new.inputs['Factor'].default_value = 0.85
old = nt.nodes.get('Mix')
if old: nt.nodes.remove(old)
print('HAIR_REWIRED tex->Mix.001@0.85 copper, old MULTIPLY removed')

# --- 3) BROWS: forward shift + darken ---
br = bpy.data.objects['eyebrow003Mesh']
print('BROW_PARENT', br.parent.name if br.parent else None)
br.location.y -= 0.025
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    c = [(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
    return (*c, 1.0)
bm = bpy.data.materials['eyebrow003']
bb = next(n for n in bm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bb.inputs['Base Color'].default_value = srgb('#2E1F12')
bb.inputs['Roughness'].default_value = 0.5
print('BROW_SHIFTED_DARKENED')

# --- 4) SUIT: true black latex (coat 0.3, rough 0.15) ---
sm = bpy.data.materials['EDI_Suit']
sb = next(n for n in sm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
sb.inputs['Base Color'].default_value = (0.0015, 0.0015, 0.002, 1.0)
sb.inputs['Roughness'].default_value = 0.15
if 'Coat Weight' in sb.inputs: sb.inputs['Coat Weight'].default_value = 0.3
print('SUIT_TRUEBLACK_COAT03_ROUGH015')

# --- 5) EMBER: emission boost + glow light ---
for ename in ('Ember', 'Ember.002'):
    em = bpy.data.materials.get(ename)
    if em and em.use_nodes:
        eb = next((n for n in em.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if eb:
            try:
                eb.inputs['Emission Color'].default_value = srgb('#FF4A00')
                eb.inputs['Emission Strength'].default_value = 6.0
                print('EMBER_MAT', ename, 'emission 6.0 #FF4A00')
            except KeyError: pass
gl = bpy.data.objects.get('EmberGlow')
if gl and gl.type == 'LIGHT':
    print('EMBERGLOW_OLD_ENERGY', gl.data.energy)
    gl.data.energy = 40.0
    if hasattr(gl.data, 'shadow_soft_size'): gl.data.shadow_soft_size = 0.05
    print('EMBERGLOW_SET_40W')

# --- 6) RENDER ALL 8 ---
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
FACE_GROUP = ['FKey','FFill','CatchC','FRim','FEyeFill']
BODY_GROUP = ['Key','Fill','Rim','Rim2','HairRim','RimL']
def rig(which):
    for n, o in lights.items(): o.hide_render = saved[n]
    if which == 'face':
        for n in BODY_GROUP:
            if n in lights: lights[n].hide_render = True
        for n in FACE_GROUP:
            if n in lights: lights[n].hide_render = False
        if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
JOBS = [('front','CamFront','body',(810,1215)), ('face','CamFace','face',(1080,1080)),
        ('face34','CamFace34','face',(1080,1080)), ('hero34','CamHero','body',(810,1215)),
        ('suitdetail','CamSuit','body',(810,1215)), ('handdetail','CamHand','body',(810,1215)),
        ('side','CamSide','body',(810,1215)), ('back','CamBack','body',(810,1215))]
for tag, cname, which, res in JOBS:
    rig(which); sc.camera = cams[cname]
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + f'/stage420_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('STAGE420E_DONE')
