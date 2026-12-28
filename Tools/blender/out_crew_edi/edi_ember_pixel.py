import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
ember = bpy.data.objects['Ember']
ew = ember.matrix_world.translation
rod = bpy.data.objects['Cigarette']
rw = rod.matrix_world.translation
for camname, res in (('CamFront',(810,1215)), ('CamHand',(810,1215)), ('CamHero',(810,1215)), ('CamFace',(1080,1080))):
    cam = bpy.data.objects.get(camname)
    if not cam: continue
    for label, w in (('EMBER', ew), ('ROD', rw)):
        co = world_to_camera_view(sc, cam, w)
        px, py = int(co.x * res[0]), int((1 - co.y) * res[1])
        inframe = 0 <= px < res[0] and 0 <= py < res[1] and co.z > 0
        print(f'{camname} {label} px=({px},{py}) depth={co.z:.2f} in_frame={inframe}')
