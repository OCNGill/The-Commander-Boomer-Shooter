import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
FACE_GROUP = ['FKey','FFill','CatchC','FRim','FEyeFill']
BODY_GROUP = ['Key','Fill','Rim','Rim2','HairRim','RimL']   # FULL body group OFF for face shots
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
for tag, cname in (('face','CamFace'), ('face34','CamFace34')):
    for n, o in lights.items():
        o.hide_render = (n in BODY_GROUP)          # body group OFF
        if n in FACE_GROUP: o.hide_render = False  # face group ON
        if n == 'EmberGlow': o.hide_render = False # prop glow stays
    sc.camera = cams[cname]
    sc.render.resolution_x = sc.render.resolution_y = 1080
    sc.render.filepath = OUT + f'/stage420_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('DONE')
