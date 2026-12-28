import bpy, random
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
print('ARMS', [(a.name, 'hide_render', a.hide_render) for a in arms])
body = bpy.data.objects['crw_edi_blackice_v02Mesh']
for m in body.modifiers:
    obj = getattr(m, 'object', None)
    print('MOD', m.type, '->', obj.name if obj else None, '| show_render', m.show_render, '| show_viewport', m.show_viewport)
print('VGROUPS', len(body.vertex_groups))
arm = arms[0]
b = arm.pose.bones['finger1-3.R']
tipw = arm.matrix_world @ (b.matrix @ Vector((0, b.length, 0)))
best = min(range(len(body.data.vertices)), key=lambda i: (body.matrix_world @ body.data.vertices[i].co - tipw).length)
v = body.data.vertices[best]
print('SAMPLE_V idx', best, 'rest_co', tuple(round(c,3) for c in v.co))
print('SAMPLE_WEIGHTS', [(body.vertex_groups[g.group].name, round(g.weight,3)) for g in v.groups])
# deformation check: evaluated vs rest
dg = bpy.context.evaluated_depsgraph_get()
bme = body.evaluated_get(dg).to_mesh()
random.seed(1)
diffs = []
for i in random.sample(range(len(body.data.vertices)), 300):
    r = body.matrix_world @ body.data.vertices[i].co
    e = body.matrix_world @ bme.vertices[i].co
    diffs.append((r - e).length)
print('DEFORM max', round(max(diffs),4), 'mean', round(sum(diffs)/len(diffs),4), 'moved(>0.01)', sum(1 for d in diffs if d > 0.01), '/', len(diffs))
# finger tip region specifically: rest vs evaluated positions of the sample vert
print('SAMPLE_EVAL', tuple(round(c,3) for c in (body.matrix_world @ bme.vertices[best].co)))
print('TIP_BONE_WORLD', tuple(round(c,3) for c in tipw))
# hair wiring
hair = bpy.data.objects.get('long01Mesh')
print('HAIR_SLOTS', [(i, s.material.name if s.material else None) for i, s in enumerate(hair.material_slots)])
mat = hair.material_slots[0].material
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
bc = bsdf.inputs['Base Color']
print('HAIR_BC linked', bc.is_linked, 'from', bc.links[0].from_node.name + '/' + bc.links[0].from_node.type if bc.is_linked else None, 'default', tuple(round(c,3) for c in bc.default_value[:3]))
for n in nt.nodes:
    if n.type in ('MIX','ShaderNodeMix') or 'Mix' in n.name:
        f = n.inputs['Factor'].default_value if 'Factor' in n.inputs else '?'
        l6 = [l.from_node.name for l in n.inputs[6].links] if len(n.inputs) > 6 else '?'
        l7 = [l.from_node.name for l in n.inputs[7].links] if len(n.inputs) > 7 else '?'
        c7 = tuple(round(c,3) for c in n.inputs[7].default_value[:3]) if len(n.inputs) > 7 and hasattr(n.inputs[7].default_value, '__len__') else n.inputs[7].default_value if len(n.inputs) > 7 else '?'
        print('MIXNODE', n.name, 'factor', f, 'in6', l6, 'in7', l7, c7)
# brow objects
for o in bpy.data.objects:
    if 'brow' in o.name.lower() or 'eyelash' in o.name.lower():
        print('BROW_OBJ', o.name, o.type, 'hide_render', o.hide_render, 'loc', tuple(round(v,3) for v in o.matrix_world.translation), 'verts', len(o.data.vertices) if o.type == 'MESH' else '?')
# skin texture (are brows painted?)
skinmat = bpy.data.materials.get('crw_edi_blackice_v02')
if skinmat and skinmat.use_nodes:
    for n in skinmat.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            print('SKIN_TEX', n.image.name, list(n.image.size))
