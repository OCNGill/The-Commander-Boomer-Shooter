import bpy
from bpy_extras.object_utils import world_to_camera_view
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
ew = bpy.data.objects['Ember'].matrix_world.translation
for camname, res in (('CamHand',(810,1215)), ('CamFront',(810,1215)), ('CamHero',(810,1215))):
    cam = bpy.data.objects[camname]
    co = world_to_camera_view(sc, cam, ew)
    px, py = int(co.x*res[0]), int((1-co.y)*res[1])
    print(f'EMBER_PROJ {camname} px=({px},{py}) in_frame={0<=px<res[0] and 0<=py<res[1] and co.z>0}')
