import bpy
from mathutils import Vector
import math
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['crw_edi_blackice_v02Mesh']

# ---- 1) GRIP POSE: loose fist (saddle hold). Pinch proven geometrically impossible (rest splay 8.9cm, tips stay >=7.9cm).
def setchain(f, x, z=0):
    for j in (1,2,3):
        arm.pose.bones[f+'-'+str(j)+'.R'].rotation_euler = (math.radians(x), 0, math.radians(z))
setchain('finger1', -40); setchain('finger2', -40)
setchain('finger3', -18); setchain('finger4', -18)
setchain('finger5', -30, -25)   # thumb curls over the saddle
bpy.context.view_layer.update()

def bmid(bn, frac=0.5):
    b = arm.pose.bones[bn]
    return arm.matrix_world @ (b.matrix @ Vector((0, b.length*frac, 0)))
def btip(bn): return bmid(bn, 1.0)
wrist_w = arm.matrix_world @ arm.pose.bones['wrist.R'].matrix.translation
hand_dir = ((bmid('finger1-1.R') - wrist_w)).normalized()

# ---- 2) SADDLE ROD: rest the cigarette across the dorsal side of the curled mid-phalanges.
# dorsal-most vertices near the two mid-phalanx bones = the saddle where a loose hold rests a cig
dg = bpy.context.evaluated_depsgraph_get()
bme = body.evaluated_get(dg).to_mesh()
m1, m2 = bmid('finger1-2.R'), bmid('finger2-2.R')
palm_c = wrist_w + hand_dir*0.55           # palm-side reference point
cand = []
for v in bme.vertices:
    wv = body.matrix_world @ v.co
    d1, d2 = (wv-m1).length, (wv-m2).length
    if min(d1,d2) < 0.32:
        # dorsal = farther from palm reference than the bone mid itself
        if (wv-palm_c).length > min((m1-palm_c).length,(m2-palm_c).length) + 0.02:
            cand.append(wv)
if len(cand) >= 6:
    cen = sum(cand, Vector())/len(cand)
    out = (cen - wrist_w).normalized()
    rod_c = cen + out*0.040                # rod radius 0.045 -> ~0.005 penetration = contact
    print('SADDLE verts', len(cand), 'cen', tuple(round(v,3) for v in cen))
else:
    # fallback: midpoint of the two mid-phalanx bones, pushed outward from wrist
    rod_c = (m1+m2)/2 + ((m1+m2)/2 - wrist_w).normalized()*0.06
    print('SADDLE fallback (verts', len(cand), ')')
cig_dir = hand_dir                          # rod lies along the hand's forward axis
print('ROD_C', tuple(round(v,3) for v in rod_c), 'DIR', tuple(round(v,3) for v in cig_dir))

# ---- 3) REPOSITION EXISTING PROPS (materials/meshes stay; transforms update)
rod = bpy.data.objects['Cigarette']
rod.rotation_euler = cig_dir.to_track_quat('Z','Y').to_euler()
rod.location = rod_c + cig_dir*0.125        # rod center slightly forward of saddle
ash = bpy.data.objects['Ash']
ash.rotation_euler = cig_dir.to_track_quat('Z','Y').to_euler()
ash.location = rod_c + cig_dir*0.48
emb = bpy.data.objects['Ember']
emb.location = rod_c + cig_dir*0.62
gl = bpy.data.objects.get('EmberGlow')
if gl: gl.location = rod_c + cig_dir*0.62
# rings: re-seat on phalanx mids (bones moved with new curl)
for rn, bn in (('Ring_finger1-2.R','finger1-2.R'), ('Ring_finger3-2.R','finger3-2.R')):
    r = bpy.data.objects.get(rn)
    if r:
        r.location = bmid(bn)
        bdir = ((arm.matrix_world @ arm.pose.bones[bn].matrix).to_3x3() @ Vector((0,1,0))).normalized()
        r.rotation_euler = bdir.to_track_quat('Z','Y').to_euler()
# cuff + studs: re-place along forearm
_handb = arm.pose.bones['finger1-1.R']
cuff_dir = hand_dir
cuff_loc = wrist_w - cuff_dir*0.12
cuff = bpy.data.objects['Cuff']
cuff.location = cuff_loc
cuff.rotation_euler = cuff_dir.to_track_quat('Z','Y').to_euler()
if abs(cuff_dir.z) > 0.9: u = Vector((1,0,0))
else: u = cuff_dir.cross(Vector((0,0,1))).normalized()
vv = cuff_dir.cross(u).normalized()
stud_names = sorted([o.name for o in bpy.data.objects if o.name.startswith('Stud')])
for i, sn in enumerate(stud_names):
    a = 2*math.pi*i/max(1,len(stud_names))
    bpy.data.objects[sn].location = cuff_loc + (u*math.cos(a) + vv*math.sin(a))*0.3

# ---- 4) HAIR: copper-auburn lock (kill blonde/ombre drift; keep fiber variation)
hair = bpy.data.objects.get('long01Mesh')
if hair:
    mat = hair.material_slots[0].material
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    src = bsdf.inputs['Base Color'].links[0].from_node if bsdf.inputs['Base Color'].links else None
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
    mix.inputs['Factor'].default_value = 0.72
    def srgb(h):
        h = h.lstrip('#'); c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
        c = [(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
        return (*c, 1.0)
    mix.inputs[7].default_value = srgb('#96502E')   # copper auburn
    if src: nt.links.new(src.outputs[0], mix.inputs[6])
    else: mix.inputs[6].default_value = srgb('#96502E')
    nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    print('HAIR_LOCK copper-auburn #96502E f=0.72')

# ---- 5) RENDER FULL SET (same scene state = pose-consistent views)
sc = bpy.context.scene
sc.render.resolution_x = 810; sc.render.resolution_y = 1215
cams = {o.name: o for o in bpy.data.objects if o.type == 'CAMERA'}
print('CAMS', list(cams.keys()))
def render(tag, camname, res=(810,1215)):
    cam = cams.get(camname)
    if not cam: print('NO_CAM', camname); return
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + f'/stage420_{tag}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', tag)
# map existing stage419 cameras; find by name pattern
for tag, cname in (('front','cam_front'),('face','cam_face'),('face34','cam_face34'),('hero34','cam_hero34'),
                   ('suitdetail','cam_suitdetail'),('handdetail','cam_handdetail'),('side','cam_side'),('back','cam_back')):
    render(tag, cname)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('STAGE420_DONE')
