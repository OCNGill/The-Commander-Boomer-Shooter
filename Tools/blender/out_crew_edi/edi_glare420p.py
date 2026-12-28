import bpy
OUT = r'C:/Users/Gillsystems Laptop/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/blender/out_crew_edi'
bpy.ops.wm.open_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
sc = bpy.context.scene
# compositor glare: bloom/hot-core on the ember ONLY (threshold 3.0 > suit speculars ~1.5, < ember emission 5.5)
sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
rl = nt.nodes.new('CompositorNodeRLayers')
glare = nt.nodes.new('CompositorNodeGlare')
glare.glare_type = 'FOG_GLOW'
glare.threshold = 3.0
glare.size = 8
glare.mix = 0.0   # 0 = only glare, -1 = only original... actually mix: -1 original, 0 balanced, +1 glare only
glare.mix = -0.35 # mostly original + glare halo
comp = nt.nodes.new('CompositorNodeComposite')
nt.links.new(rl.outputs['Image'], glare.inputs['Image'])
nt.links.new(glare.outputs['Image'], comp.inputs['Image'])
print('GLARE_FOG_GLOW threshold 3.0 size 8 mix -0.35')
bpy.ops.wm.save_as_mainfile(filepath=OUT + r'/CRW_EDI_BLACKICE_v02.blend')
print('GLARE_SAVED_NO_RENDER_YET')
