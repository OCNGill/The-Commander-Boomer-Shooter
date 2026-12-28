import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
BODY_GROUP = ['Key','Fill','Rim','Rim2','HairRim','RimL']
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
for tag, cname in (('front','CamFront'), ('hero34','CamHero')):
    for n, o in lights.items(): o.hide_render = saved[n]
    if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
    sc.camera = cams[cname]
    sc.render.resolution_x, sc.render.resolution_y = 810, 1215
    sc.render.filepath = OUT + f'/stage420p_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('CONSISTENCY_DONE')
