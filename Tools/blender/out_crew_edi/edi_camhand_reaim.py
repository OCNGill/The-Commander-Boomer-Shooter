import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
hand = bpy.data.objects['EDI_Hand_R_New']
emb = bpy.data.objects['Ember']
# hand center (bbox mid) + ember -> target
hc = sum((hand.matrix_world @ Vector(c) for c in hand.bound_box), Vector()) / 8
ew = emb.matrix_world.translation
target = (hc + ew) / 2
cam = bpy.data.objects['CamHand']
cam.location = target + Vector((0.3, 2.2, 0.6))
d = (target - cam.location).normalized()
cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
co = world_to_camera_view(sc, cam, ew)
px, py = int(co.x*810), int((1-co.y)*1215)
print('EMBER_PROJ_NEW px=', (px,py), 'in_frame=', 0<=px<810 and 0<=py<1215 and co.z>0)
# body rig lights
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved_state = {n: o.hide_render for n, o in lights.items()}
for n in ('Key','Fill','Rim','Rim2','HairRim','RimL'):
    if n in lights: lights[n].hide_render = False
for n in ('FKey','FFill','CatchC','FRim','FEyeFill'):
    if n in lights: lights[n].hide_render = True
if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 810, 1215
sc.render.filepath = OUT + '/stage420p_handdetail.png'
bpy.ops.render.render(write_still=True)
print('HANDDETAIL_RERENDERED')
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
