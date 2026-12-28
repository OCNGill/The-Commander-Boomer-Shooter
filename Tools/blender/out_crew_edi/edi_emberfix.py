import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    c = [(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
    return (*c, 1.0)
em = bpy.data.materials['Ember.002']
eb = next(n for n in em.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
eb.inputs['Emission Strength'].default_value = 3.0
eb.inputs['Emission Color'].default_value = srgb('#E85D3A')
sc = bpy.context.scene
gl_nodes = [n for n in sc.node_tree.nodes if n.type == 'GLARE']
for g in gl_nodes:
    g.mix = -0.5
    g.threshold = 2.5
print('EMBER_3.0 GLARE mix -0.5 threshold 2.5')
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
FACE_GROUP = ['FKey','FFill','CatchC','FRim','FEyeFill']
BODY_GROUP = ['Key','Fill','Rim','Rim2','HairRim','RimL']
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
for tag, cname, res in (('handdetail','CamHand',(810,1215)), ('front','CamFront',(810,1215)), ('hero34','CamHero',(810,1215))):
    for n, o in lights.items(): o.hide_render = saved[n]
    if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
    sc.camera = cams[cname]
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + f'/stage420p_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('EMBERFIX_DONE')
