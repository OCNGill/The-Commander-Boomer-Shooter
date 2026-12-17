"""probe_district_components.py — component-level truth: what do the floor/wall/cover
actors ACTUALLY carry (mesh, material overrides, slot-0 material)? Settles where the
editor->package chain breaks for the gray district."""
import unreal, os, json

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'district_components_probe.json')
MAP = '/Game/Maps/M_Blockout01'
LABELS = ['BO_Floor_N', 'BO_Floor_S', 'BO_Wall_N', 'BO_Wall_S', 'BO_Cover_00',
          'BO_Cover_05', 'BO_Pillar_Center', 'BO_Platform_NE']

out = {'actors': [], 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
        except Exception:
            continue
        if lbl not in LABELS:
            continue
        row = {'label': lbl}
        comp = None
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
        except Exception:
            pass
        if comp is None:
            try:
                comp = a.static_mesh_component
            except Exception:
                comp = None
        if comp is None:
            row['state'] = 'no-component'
            out['actors'].append(row)
            continue
        # mesh
        try:
            m = comp.get_editor_property('static_mesh')
            row['mesh'] = m.get_name() if m else '<none>'
        except Exception as e:
            row['mesh'] = '<err:%r>' % (e,)
        # overrides
        try:
            ov = comp.get_editor_property('override_materials')
            row['override_count'] = len(ov) if ov is not None else 0
            row['overrides'] = [o.get_name() if o else '<null>' for o in (ov or [])]
        except Exception as e:
            row['overrides'] = '<err:%r>' % (e,)
        # slot-0 material on the component (multiple read attempts)
        for api in ['get_material', 'k2_get_material']:
            try:
                mat = getattr(comp, api)(0)
                row['slot0_' + api] = mat.get_name() if mat else '<null>'
                break
            except Exception as e:
                row['slot0_' + api] = '<err:%r>' % (e,)
        # mesh's own slot-0 (for comparison)
        try:
            m = comp.get_editor_property('static_mesh')
            if m:
                smats = m.get_editor_property('static_materials')
                if smats and len(smats) > 0:
                    mi = smats[0].material_interface
                    row['mesh_slot0'] = mi.get_name() if mi else '<null>'
        except Exception as e:
            row['mesh_slot0'] = '<err:%r>' % (e,)
        out['actors'].append(row)
    n = len(out['actors'])
    out['status'] = 'OK' if n >= 6 else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
unreal.log('[PROBE-COMPS] %s' % json.dumps(out))
unreal.log('PROBE_COMPS_DONE status=%s' % out['status'])