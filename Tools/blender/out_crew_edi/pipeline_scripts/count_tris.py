import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
dg = bpy.context.evaluated_depsgraph_get()
base = ev = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        me = o.data
        me.calc_loop_triangles()
        base += len(me.loop_triangles)
        em = o.evaluated_get(dg).to_mesh()
        em.calc_loop_triangles()
        ev += len(em.loop_triangles)
print('TRIS_BASE', base, 'TRIS_EVAL', ev)
