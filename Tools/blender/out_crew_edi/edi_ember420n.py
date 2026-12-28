import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
# ember radius 1.8x for distance legibility (~8px at hero distance)
eo = bpy.data.objects['Ember']
eo.scale = (1.8, 1.8, 1.8)
gl = bpy.data.objects['EmberGlow']
gl.data.shadow_soft_size = 0.08
print('EMBER_SCALED_1.8x glow_soft 0.08')
# project ember for verification
sc = bpy.context.scene
ew = eo.matrix_world.translation
for camname, res in (('CamHand',(810,1215)), ('CamFront',(810,1215)), ('CamHero',(810,1215))):
    cam = bpy.data.objects[camname]
    co = world_to_camera_view(sc, cam, ew)
    px, py = int(co.x*res[0]), int((1-co.y)*res[1])
    print(f'EMBER_PROJ {camname} px=({px},{py}) in_frame={0<=px<res[0] and 0<=py<res[1] and co.z>0}')
# re-render all 8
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
print('STAGE420N_DONE')
