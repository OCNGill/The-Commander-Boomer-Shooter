import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    c = [(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
    return (*c, 1.0)
mat = bpy.data.materials['long01']
nt = mat.node_tree
mix = nt.nodes['Mix.001']
mix.inputs[7].default_value = srgb('#5E2E14')   # deep auburn (survives AgX compression)
mix.inputs['Factor'].default_value = 0.95
print('MIX_B_SET', tuple(round(c,3) for c in mix.inputs[7].default_value[:3]), 'factor', mix.inputs['Factor'].default_value)
# verify link intact
print('A_LINK', [l.from_node.name for l in mix.inputs[6].links], 'OUT_LINK', [l.to_node.name for l in mix.outputs[2].links])
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
BODY_GROUP = ['Key','Fill','Rim','Rim2','HairRim','RimL']
FACE_GROUP = ['FKey','FFill','CatchC','FRim','FEyeFill']
for n, o in lights.items():
    o.hide_render = (n in BODY_GROUP)
    if n in FACE_GROUP: o.hide_render = False
    if n == 'EmberGlow': o.hide_render = False
sc.camera = bpy.data.objects['CamFace']
sc.render.resolution_x = sc.render.resolution_y = 1080
sc.render.filepath = OUT + '/stage420_face.png'
bpy.ops.render.render(write_still=True)
print('FACE_RENDERED_AUBURN_TEST')
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
