import bpy
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
cam = bpy.data.objects['CamHand']
rh = Vector((-2.93, -3.83, 14.02))
# dorsal 3/4 view: palm faces -Y (viewer), so dorsal = +Y side; camera behind-hand, above, slight radial offset
cam.location = rh + Vector((0.4, 2.3, 0.7))
d = (rh - cam.location).normalized()
cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
# body rig lights (saved state)
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
for n in ('Key','Fill','Rim','Rim2','HairRim','RimL'):
    if n in lights: lights[n].hide_render = False
for n in ('FKey','FFill','CatchC','FRim','FEyeFill'):
    if n in lights: lights[n].hide_render = True
if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 810, 1215
sc.render.filepath = OUT + '/stage420_handdetail.png'
bpy.ops.render.render(write_still=True)
print('HANDDETAIL_RERENDERED_DORSAL')
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
