import bpy
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
# Ember object state
eo = bpy.data.objects.get('Ember')
print('EMBER_OBJ', eo.name if eo else 'MISSING', '| type', eo.type if eo else '?', '| hide_render', eo.hide_render if eo else '?')
if eo:
    print('EMBER_SLOTS', [(i, s.material.name if s.material else None) for i, s in enumerate(eo.material_slots)])
    print('EMBER_LOC', tuple(round(v,3) for v in eo.matrix_world.translation))
    if eo.type == 'MESH':
        xs = [v.co.length for v in eo.data.vertices]
        print('EMBER_VERTS', len(eo.data.vertices), 'max local radius', round(max(xs),4) if xs else 0)
# Ember.002 material state
em = bpy.data.materials.get('Ember.002')
if em and em.use_nodes:
    eb = next((n for n in em.node_tree.nodes if n.type=='BSDF_PRINCIPLED'), None)
    if eb:
        print('EMBERMAT002 emission', eb.inputs['Emission Strength'].default_value, tuple(round(c,3) for c in eb.inputs['Emission Color'].default_value[:3]))
# all Ember-ish materials
for m in bpy.data.materials:
    if 'ember' in m.name.lower(): print('EMBER_MAT', m.name, 'users', m.users)
# glow light
gl = bpy.data.objects.get('EmberGlow')
if gl:
    print('GLOW', gl.type, 'energy', gl.data.energy if gl.type=='LIGHT' else '?', 'hide_render', gl.hide_render, 'loc', tuple(round(v,3) for v in gl.matrix_world.translation))
# rod/cig position + ember vs CamHand frame
rod = bpy.data.objects.get('Cigarette')
print('ROD_LOC', tuple(round(v,3) for v in rod.matrix_world.translation))
cam = bpy.data.objects.get('CamHand')
if eo and cam:
    local = cam.matrix_world.inverted() @ eo.matrix_world.translation
    print('EMBER_CAM_SPACE (x,y,z; -Z fwd)', tuple(round(v,3) for v in local.translation))
    rod_local = cam.matrix_world.inverted() @ rod.matrix_world.translation
    print('ROD_CAM_SPACE', tuple(round(v,3) for v in rod_local.translation))
# Ash object (is the ash cylinder visible? read mentioned white shaft)
ash = bpy.data.objects.get('Ash')
print('ASH_LOC', tuple(round(v,3) for v in ash.matrix_world.translation) if ash else 'MISSING')
