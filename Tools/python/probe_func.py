"""probe_func.py — what does the FBXLegacyPhong Base Color function call ACTUALLY consume?"""
import unreal
import os
import json
import traceback

REPORT = os.path.join(os.path.dirname(unreal.SystemLibrary.get_project_directory()),
                      'Docs', 'generated', 'func_probe_report.json')
BASE = '/InterchangeAssets/Materials/FBXLegacyPhongSurfaceMaterial.FBXLegacyPhongSurfaceMaterial'
mel = unreal.MaterialEditingLibrary
out = {}


def L(m):
    unreal.log('[FUNC] ' + str(m))
    out.setdefault('log', []).append(str(m))


try:
    base = unreal.EditorAssetLibrary.load_asset(BASE)
    out['base_loaded'] = base is not None
    if base is None:
        # try without object suffix
        base = unreal.EditorAssetLibrary.load_asset('/InterchangeAssets/Materials/FBXLegacyPhongSurfaceMaterial')
        out['base_loaded_retry'] = base is not None
    if base is not None:
        node = mel.get_material_property_input_node(base, unreal.MaterialProperty.MP_BASE_COLOR)
        out['basecolor_node'] = str(node.get_class().get_name()) if node else None
        if node is not None and 'FunctionCall' in str(node.get_class().get_name()):
            # which function asset?
            for pname in ('material_function', 'function', 'editor_function'):
                try:
                    f = node.get_editor_property(pname)
                    out['func_%s' % pname] = str(f.get_full_name()) if f else None
                    L('func(%s)=%s' % (pname, out['func_%s' % pname]))
                except Exception:
                    pass
            # input pin names
            try:
                names = mel.get_material_expression_input_names(node)
                out['func_inputs'] = [str(n) for n in names]
                L('func inputs: %s' % out['func_inputs'])
            except Exception as e:
                out['func_inputs_err'] = repr(e)
            # what feeds each input?
            try:
                feeds = mel.get_inputs_for_material_expression(node)
                out['func_feeders'] = [str(f.get_class().get_name()) if f else None for f in feeds]
                L('func feeders: %s' % out['func_feeders'])
            except Exception as e:
                out['func_feeder_err'] = repr(e)
        # parameter nodes in the base graph + their names
        try:
            exprs = mel.get_material_expressions(base)
            vec_params, tex_params = [], []
            for e in exprs:
                cn = str(e.get_class().get_name())
                if 'VectorParameter' in cn:
                    try:
                        vec_params.append(str(e.get_editor_property('parameter_name')))
                    except Exception:
                        vec_params.append('<unnamed-vec>')
                if 'TextureObject' in cn or 'TextureSample' in cn or 'TextureParameter' in cn:
                    try:
                        tex_params.append(str(e.get_editor_property('parameter_name')))
                    except Exception:
                        tex_params.append('<unnamed-tex:%s>' % cn)
            out['base_vec_param_nodes'] = vec_params
            out['base_tex_param_nodes'] = tex_params[:30]
            L('vec param nodes: %s' % vec_params)
            L('tex param nodes: %s' % tex_params[:15])
        except Exception as e:
            out['params_err'] = repr(e)
except Exception as e:
    out['fatal'] = repr(e)
    L(traceback.format_exc())

with open(REPORT, 'w') as fh:
    json.dump(out, fh, indent=2, default=str)
L('WROTE %s' % REPORT)
