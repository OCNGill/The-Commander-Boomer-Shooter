import bpy
from mathutils import Vector
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
body = bpy.data.objects['crw_edi_blackice_v02Mesh']
arm = bpy.data.objects['deform']

# --- A) FINGER WEIGHT + DEFORM TEST ---
print('FINGER_GROUPS', [g.name for g in body.vertex_groups if 'finger' in g.name][:12])
g = body.vertex_groups.get('finger1-2.R')
if g:
    vids = [v.index for v in body.data.vertices if any(w.group == g.index and w.weight > 0.4 for w in v.groups)]
    print('FINGER12_VERTS', len(vids))
    dg = bpy.context.evaluated_depsgraph_get()
    def evalpos():
        bme = body.evaluated_get(dg).to_mesh()
        return [tuple(round(c,3) for c in (body.matrix_world @ bme.vertices[i].co)) for i in vids[:5]]
    # current pose (grip applied: x=-40)
    cur = evalpos()
    # zero the finger bones
    saved = {}
    for bn in arm.pose.bones:
        if bn.name.startswith('finger'):
            saved[bn.name] = tuple(bn.rotation_euler)
            bn.rotation_euler = (0,0,0)
    bpy.context.view_layer.update()
    dg2 = bpy.context.evaluated_depsgraph_get()
    bme2 = body.evaluated_get(dg2).to_mesh()
    rest = [tuple(round(c,3) for c in (body.matrix_world @ bme2.vertices[i].co)) for i in vids[:5]]
    moved = sum(1 for a,b in zip(cur,rest) if (Vector(a)-Vector(b)).length > 0.01)
    print('FINGER_VERT_MOVED_UNDER_POSE', moved, '/', len(cur))
    print('FINGER_CUR', cur[:2]); print('FINGER_REST', rest[:2])
    for bn, r in saved.items(): arm.pose.bones[bn].rotation_euler = r
    bpy.context.view_layer.update()

# --- B) HAIR: blend types, output source, all hair objects ---
mat = bpy.data.materials['long01']
nt = mat.node_tree
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
surf = out.inputs['Surface'].links[0].from_node if out.inputs['Surface'].links else None
print('HAIR_OUT_FROM', surf.name if surf else None, surf.type if surf else None)
for n in nt.nodes:
    if n.type in ('MIX','ShaderNodeMix'):
        print('MIXDET', n.name, 'blend', n.blend_type, 'data', n.data_type, 'factor', round(n.inputs['Factor'].default_value,3))
    if n.type == 'BSDF_PRINCIPLED':
        print('BSDF', n.name, 'metallic', round(n.inputs['Metallic'].default_value,3))
print('HAIR_OBJECTS', [(o.name, o.hide_render, len(o.data.vertices) if o.type=='MESH' else '?') for o in bpy.data.objects if 'long' in o.name.lower() or 'hair' in o.name.lower()])

# --- C) BROW/EYELASH WORLD BOUNDS ---
for oname in ('eyebrow003Mesh', 'eyelashes03Mesh'):
    o = bpy.data.objects.get(oname)
    if o and o.type == 'MESH':
        ws = [o.matrix_world @ v.co for v in o.data.vertices]
        zs = [v.z for v in ws]; xs = [v.x for v in ws]; ys = [v.y for v in ws]
        print('BOUNDS', oname, 'x', round(min(xs),2), round(max(xs),2), 'y', round(min(ys),2), round(max(ys),2), 'z', round(min(zs),2), round(max(zs),2))
# head reference: eye bone or head bone position
for bn in ('head.R','head','eye.L','eye.R'):
    b = arm.pose.bones.get(bn)
    if b:
        p = arm.matrix_world @ (b.matrix @ Vector((0, b.length*0.5, 0)))
        print('HEAD_REF', bn, tuple(round(c,2) for c in p))
