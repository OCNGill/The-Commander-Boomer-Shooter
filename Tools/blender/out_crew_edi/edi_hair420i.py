import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
mat = bpy.data.materials['long01']
b = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Roughness'].default_value = 0.85
for k in ('Specular IOR Level', 'Specular'):
    if k in b.inputs:
        b.inputs[k].default_value = 0.2
        print('HAIR_SPEC_SET', k, 0.2)
        break
print('HAIR_ROUGH_085_SPEC_02')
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
print('FACE_RENDERED')
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
