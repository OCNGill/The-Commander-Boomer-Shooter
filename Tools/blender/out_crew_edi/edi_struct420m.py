import bpy
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    c = [(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
    return (*c, 1.0)
# 1) EMBER: revert to round-3 confirmed-good warm orange @5.5 (pure-red #FF4A00 @6.0 AgX-desaturated to pink-white)
em = bpy.data.materials['Ember.002']
eb = next(n for n in em.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
eb.inputs['Emission Color'].default_value = srgb('#E85D3A')
eb.inputs['Emission Strength'].default_value = 5.5
gl = bpy.data.objects['EmberGlow']
gl.data.color = (1.0, 0.42, 0.22)   # warm spill consistent with ember
gl.data.energy = 40.0
print('EMBER_REVERTED #E85D3A @5.5 + warm glow 40W')
# 2) CamHand reframe: include rod tip + ember (was cropped off top)
cam = bpy.data.objects['CamHand']
rh = Vector((-2.93, -3.83, 14.02))
ew = bpy.data.objects['Ember'].matrix_world.translation
target = (rh + ew) / 2
pos = target + Vector((0.4, 2.3, 0.7)) * 1.25
cam.location = pos
d = (target - pos).normalized()
cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
print('CAMHAND_REFRAMED target', tuple(round(v,2) for v in target), 'pos', tuple(round(v,2) for v in pos))
# 3) HAIR: mix 0.92 -> 0.97 (kill texture bleed banding)
bpy.data.materials['long01'].node_tree.nodes['Mix.001'].inputs['Factor'].default_value = 0.97
print('HAIR_MIX_097')
# 4) SUIT: rough 0.15->0.20, coat 0.3->0.20 (mitigate clipped streaks)
sb = next(n for n in bpy.data.materials['EDI_Suit'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
sb.inputs['Roughness'].default_value = 0.20
if 'Coat Weight' in sb.inputs: sb.inputs['Coat Weight'].default_value = 0.20
print('SUIT_ROUGH020_COAT020')
# 5) RENDER ALL 8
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
print('STAGE420M_DONE')
