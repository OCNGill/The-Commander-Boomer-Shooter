import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
print('LIGHTS', sorted(lights.keys()))
print('SAVED_VIS', {n: saved[n] for n in sorted(lights)})
FACE_GROUP = ['FKey','FFill','CatchC','FRim','FEyeFill']
BODY_GROUP = ['HairRim','RimL']
def rig(which):
    for n, o in lights.items(): o.hide_render = saved[n]
    if which == 'face':
        for n in FACE_GROUP:
            if n in lights: lights[n].hide_render = False
        for n in BODY_GROUP:
            if n in lights: lights[n].hide_render = True
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
JOBS = [('front','CamFront','body',(810,1215)), ('face','CamFace','face',(1080,1080)),
        ('face34','CamFace34','face',(1080,1080)), ('hero34','CamHero','body',(810,1215)),
        ('suitdetail','CamSuit','body',(810,1215)), ('handdetail','CamHand','body',(810,1215)),
        ('side','CamSide','body',(810,1215)), ('back','CamBack','body',(810,1215))]
for tag, cname, which, res in JOBS:
    cam = cams.get(cname)
    if not cam: print('NO_CAM', cname); continue
    rig(which)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + f'/stage420_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('STAGE420B_DONE')
