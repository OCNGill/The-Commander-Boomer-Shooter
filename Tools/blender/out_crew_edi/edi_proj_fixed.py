import bpy
from bpy_extras.object_utils import world_to_camera_view
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
bpy.context.view_layer.update()   # refresh matrices
cam = bpy.data.objects['CamHand']
ew = bpy.data.objects['Ember'].matrix_world.translation
print('CAM_LOC', tuple(round(v,2) for v in cam.matrix_world.translation))
print('EMBER_W', tuple(round(v,2) for v in ew))
co = world_to_camera_view(sc, cam, ew)
px, py = int(co.x*810), int((1-co.y)*1215)
print(f'EMBER_PROJ px=({px},{py}) depth={co.z:.2f} in_frame={0<=px<810 and 0<=py<1215 and co.z>0}')
