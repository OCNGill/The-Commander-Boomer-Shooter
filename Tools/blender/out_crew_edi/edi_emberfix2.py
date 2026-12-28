import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
em = bpy.data.materials['Ember.002']
eb = next(n for n in em.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for k in ('Specular IOR Level', 'Specular'):
    if k in eb.inputs:
        eb.inputs[k].default_value = 0.0
        print('EMBER_SPEC_0', k)
        break
gl = bpy.data.objects.get('EmberGlow')
if gl and gl.type == 'LIGHT':
    gl.data.energy = 20.0
    print('GLOW_20W')
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
for n in ('Key','Fill','Rim','Rim2','HairRim','RimL'):
    if n in lights: lights[n].hide_render = False
for n in ('FKey','FFill','CatchC','FRim','FEyeFill'):
    if n in lights: lights[n].hide_render = True
if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
sc.camera = bpy.data.objects['CamHand']
sc.render.resolution_x, sc.render.resolution_y = 810, 1215
sc.render.filepath = OUT + '/stage420p_handdetail.png'
bpy.ops.render.render(write_still=True)
print('HANDDETAIL_RERENDERED')
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
