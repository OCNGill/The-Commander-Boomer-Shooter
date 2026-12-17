"""probe_mat_pins.py — discover the REAL pin names for the UV-tile chain nodes
(TextureCoordinate / Multiply / Constant / TextureSample) so tiling v2 connects
for real. Dumps output names + input names per node class, and attempts a
Multiply->TextureSample.UVs connection with readback."""
import unreal, os, json, traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'mat_pins_probe.json')

def L(m):
    unreal.log('[PINS] ' + str(m))

out = {'nodes': {}, 'attempts': []}
try:
    mat_path = '/Game/Plymouth/Materials/M_MAT_wall_0'
    mat = unreal.EditorAssetLibrary.load_asset(mat_path)
    mel = unreal.MaterialEditingLibrary

    def dump(name, expr):
        d = {}
        try:
            d['outputs'] = list(mel.get_material_expression_output_names(expr))
        except Exception as e:
            d['outputs'] = 'err:%r' % (e,)
        # input names: try the mirror API, else expression input property names
        try:
            d['inputs'] = list(mel.get_material_expression_input_names(expr))
        except Exception as e:
            d['inputs'] = 'no-api:%r' % (e,)
        # property-based introspection
        try:
            d['class'] = expr.get_class().get_name()
        except Exception:
            pass
        out['nodes'][name] = d
        return d

    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -1400, -400)
    dump('TextureCoordinate', tc)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -1200, -400)
    dump('Multiply', mul)
    const = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -1200, -180)
    dump('Constant', const)
    ts = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -1000, -400)
    dump('TextureSample', ts)

    # attempt connections with discovered + candidate names, log each result
    def try_conn(src, src_name, src_outs, tgt, tgt_name, tgt_ins):
        sn = out['nodes'].get(src_name, {}).get('outputs', [])
        if isinstance(sn, str):
            sn = []
        cands = [c for c in src_outs if c in sn] + [c for c in src_outs if c not in sn] + sn + ['']
        for so in cands:
            for ti in tgt_ins:
                try:
                    r = mel.connect_material_expressions(src, so, tgt, ti)
                    out['attempts'].append('%s.%s -> %s.%s = %s' % (src_name, repr(so), tgt_name, ti, r))
                    if r:
                        return
                except Exception as e:
                    out['attempts'].append('%s.%s -> %s.%s EXC %r' % (src_name, repr(so), tgt_name, ti, e))
    # don't actually wire it (probe only) — just record what names exist
    out['note'] = 'probe-only; no persistent wiring'
    # clean up the probe nodes (delete expressions)
    for e in (tc, mul, const, ts):
        try:
            mel.delete_material_expression(e)
        except Exception:
            pass
    out['status'] = 'OK'
except Exception as e:
    out['status'] = 'FAIL'
    out['error'] = repr(e)
    L('FATAL %s' % traceback.format_exc())

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
L('PINS_DONE %s' % out.get('status'))