# probe_atmosphere2.py — Sun intensity + fog color (the v1 probe missed both).
# v1: BO_Sun intensity failed (get_light_component not on actor), fog color
# never dumped. This walks COMPONENTS directly and tries every property
# spelling. READ-ONLY. Report -> Docs/generated/probe_atmosphere2.json
import json
import os

import unreal

REPORT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'probe_atmosphere2.json')

out = {'steps': [], 'sun': [], 'fog': [], 'camera': []}

PROP_NAMES = [
    'fog_density', 'fog_max_opacity', 'fog_height_falloff', 'start_height',
    'in_scattering_color', 'in_scattering_intensity', 'fog_color',
    'fog_in_scattering_color', 'enable_fog', 'b_enabled',
    'aerial_perspective', 'translucency',
]


def grab(obj, rec, prefix=''):
    for n in PROP_NAMES:
        try:
            v = obj.get_editor_property(n)
            rec[prefix + n] = str(v)[:140]
            continue
        except Exception:
            pass
        try:
            v = getattr(obj, n)
            rec[prefix + n] = str(v)[:140]
        except Exception:
            pass


try:
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Maps/M_Blockout01')
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()

    for a in actors:
        if a is None:
            continue
        cls = a.get_class().get_name()
        name = a.get_actor_label() or a.get_name()

        if 'DirectionalLight' in cls:
            rec = {'name': name, 'class': cls}
            try:
                comps = a.get_components_by_class(unreal.DirectionalLightComponent)
                if comps:
                    c = comps[0]
                    try:
                        rec['intensity'] = c.get_intensity()
                    except Exception as e:
                        rec['intensity_err'] = str(e)[:80]
                    try:
                        rec['light_color'] = str(c.light_color)[:80]
                    except Exception:
                        pass
                    try:
                        rec['atmosphere_name'] = str(c.atmosphere_name)[:60]
                    except Exception:
                        pass
            except Exception as e:
                rec['comp_err'] = str(e)[:80]
            out['sun'].append(rec)

        elif 'Fog' in cls:
            rec = {'name': name, 'class': cls}
            try:
                comps = a.get_components_by_class(unreal.ExponentialHeightFogComponent)
                if comps:
                    grab(comps[0], rec)
            except Exception as e:
                rec['comp_err'] = str(e)[:80]
            out['fog'].append(rec)

        elif 'Camera' in cls or 'PlayerStart' in cls:
            rec = {'name': name, 'class': cls}
            try:
                rec['fov'] = a.get_editor_property('fov') if 'Camera' in cls else None
            except Exception:
                pass
            out['camera'].append(rec)

    out['status'] = 'OK'
except Exception as e:  # noqa: BLE001
    import traceback
    out['status'] = 'FAIL'
    out['fatal'] = '%s: %s' % (type(e).__name__, e)
    out['trace'] = traceback.format_exc()

path = os.path.normpath(REPORT)
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
unreal.log('[PROBEATMO2] status=%s sun=%d fog=%d' % (out.get('status'), len(out['sun']), len(out['fog'])))
print('[PROBEATMO2_DONE]', out.get('status'))
