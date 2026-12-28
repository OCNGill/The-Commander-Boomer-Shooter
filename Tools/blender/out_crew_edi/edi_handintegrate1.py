import bpy, sys, math
from mathutils import Vector, Matrix
REPO = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender'
OUT = REPO + r'/out_crew_edi'
sys.path.insert(0, REPO)
import hand_builder as hb

bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = bpy.data.objects['deform']
body = bpy.data.objects['crw_edi_blackice_v02Mesh']

# --- posed hand frame from armature ---
wb = arm.pose.bones['wrist.R']
wrist_w = arm.matrix_world @ wb.matrix.translation
knb_w = arm.matrix_world @ (arm.pose.bones['finger1-1.R'].matrix @ Vector((0, arm.pose.bones['finger1-1.R'].length, 0)))
hand_dir = (knb_w - wrist_w).normalized()
print('WRIST', tuple(round(v,2) for v in wrist_w), 'HAND_DIR', tuple(round(v,2) for v in hand_dir))
# palm normal: viewer-side (-Y world) projected perpendicular to hand_dir
ref = Vector((0,-1,0))
palm = (ref - hand_dir * ref.dot(hand_dir)).normalized()
print('PALM_NORMAL', tuple(round(v,2) for v in palm))
# basis: new-hand canonical = fingers +Z, palm -Y  =>  Z_col=hand_dir, Y_col=-palm, X_col=Y cross Z
Zc = hand_dir
Yc = -palm
Xc = Yc.cross(Zc).normalized()
Yc = Zc.cross(Xc).normalized()
rot = Matrix(((Xc.x, Yc.x, Zc.x), (Xc.y, Yc.y, Zc.y), (Xc.z, Yc.z, Zc.z))).to_4x4()
# position: hand root (palm bottom) slightly inside the wrist
pos = wrist_w + hand_dir * 0.15

# --- build grip hand ---
hand, tips = hb.build_hand('EDI_Hand_R_New', side=1, curl_mode='grip')
hand.matrix_world = Matrix.Translation(pos) @ rot @ Matrix.Scale(1.0, 4)
# smart UV + skin material (body slot 0)
bpy.ops.object.select_all(action='DESELECT')
hand.select_set(True); bpy.context.view_layer.objects.active = hand
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
skinmat = body.material_slots[0].material
hand.data.materials.clear()
hand.data.materials.append(skinmat)
print('HAND_PLACED loc', tuple(round(v,2) for v in hand.matrix_world.translation), 'mats', [m.name for m in hand.data.materials], 'uv', len(hand.data.uv_layers))

# --- quick handdetail render checkpoint ---
sc = bpy.context.scene
lights = {o.name: o for o in bpy.data.objects if o.type == 'LIGHT'}
saved = {n: o.hide_render for n, o in lights.items()}
for n, o in lights.items(): o.hide_render = saved[n]   # body rig (saved state)
if 'EmberGlow' in lights: lights['EmberGlow'].hide_render = False
sc.camera = bpy.data.objects['CamHand']
sc.render.resolution_x, sc.render.resolution_y = 810, 1215
sc.render.filepath = OUT + '/stage420_handdetail_INTPROBE.png'
bpy.ops.render.render(write_still=True)
print('PROBE_RENDERED')
# do NOT save yet — checkpoint render first
print('INTSTEP1_DONE')
