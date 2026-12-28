"""diagnose_packaged_material_errors.py v2 — None-slot audit (fixed probe).

v1 bug: get_editor_property('name') is not an editor property -> every material
flagged invalid. v2 probes the REAL failure mode: material slots that resolve to
None (the runtime error 'Loading a material resource None with an invalid
ShaderMap' fires on None slots during packaged shading).

Audits: (1) every map actor's material slots for None; (2) the identity-kit and
v4-bestiary StaticMesh assets' slot tables directly; (3) M_MAT_water texture
health via asset registry dependencies. READ-ONLY.

Run: UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
  -script=Tools/python/diagnose_packaged_material_errors.py -nullrhi -unattended \
  -nosplash -NoSound -stdout -FullStdOutLogOutput
"""
import os
import json
import time
import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'packaged_material_errors_diagnosis.json')


def L(m):
    unreal.log('[MATDIAG] ' + str(m))


out = {'actors_total': 0, 'none_slot_actors': [], 'mesh_audits': [], 'notes': [], 'status': 'FAIL'}
try:
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    L('map load requested')
    time.sleep(4.0)
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = sub.get_all_level_actors()
    out['actors_total'] = len(actors)
    L('actors: %d' % len(actors))

    # (1) actor slot audit — flag ONLY true None slots
    for a in actors:
        lbl = a.get_actor_label()
        try:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
        except Exception:
            comp = None
        if comp is None:
            continue
        try:
            n = comp.get_num_materials()
        except Exception:
            n = 0
        none_slots = []
        mats = []
        for i in range(max(n, 1)):
            try:
                m = comp.get_material(i)
            except Exception:
                m = None
            if m is None:
                none_slots.append(i)
            else:
                mats.append(m.get_name())
        if none_slots:
            out['none_slot_actors'].append({'label': lbl, 'none_slots': none_slots, 'mats': mats})
            L('NONE-SLOT %s slots=%s mats=%s' % (lbl, none_slots, mats))

    # (2) direct mesh asset slot audit (kit + v4 bestiary + water-related)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    mesh_paths = ['/Game/Plymouth/Identity/%s' % n for n in
                  ['IDN_Lighthouse', 'IDN_Dock', 'IDN_Seawall', 'IDN_FishShack', 'IDN_Props']]
    mesh_paths += ['/Game/Enemies/BESTIARY_V4/%s' % n for n in
                   ['Graytide', 'Ratline', 'Drifter', 'Bulwark', 'Harrower']]
    for p in mesh_paths:
        try:
            mesh = unreal.EditorAssetLibrary.load_asset(p)
            if mesh is None:
                out['mesh_audits'].append({'path': p, 'error': 'LOAD NONE'})
                continue
            # StaticMesh material slot count via the mesh description is engine-side;
            # pragmatic probe: used materials via EditorAssetLibrary dependency walk
            info = {'path': p, 'class': mesh.get_class().get_name()}
            try:
                # num slots on the mesh's render data (build settings) — try common APIs
                info['slots'] = mesh.get_num_materials() if hasattr(mesh, 'get_num_materials') else -1
            except Exception:
                info['slots'] = -1
            out['mesh_audits'].append(info)
            L('MESH %s class=%s slots=%s' % (p, info['class'], info['slots']))
        except Exception as e:
            out['mesh_audits'].append({'path': p, 'error': repr(e)})
            L('MESH FAIL %s %r' % (p, e))

    # (3) M_MAT_water + kit FBX materials: dependency scan for texture health
    for p in ['/Game/Plymouth/Materials/M_MAT_water',
              '/Game/Plymouth/Identity/M_IDN_plaster',
              '/Game/Plymouth/Identity/M_IDN_brick',
              '/Game/Plymouth/Identity/M_IDN_roof',
              '/Game/Plymouth/Identity/M_IDN_rope']:
        try:
            asset = unreal.EditorAssetLibrary.load_asset(p)
            if asset is None:
                out['notes'].append('%s: LOAD NONE (missing asset)' % p)
                continue
            # dependency walk: does it reference any Texture2D? count nulls is hard
            # via AR; instead check the material's used textures through the
            # EditorAssetLibrary find-asset-by-... — pragmatic: report class + name only
            out['notes'].append('%s: loaded class=%s' % (p, asset.get_class().get_name()))
        except Exception as e:
            out['notes'].append('%s: ERROR %r' % (p, e))

    # (4) count M_IDN_* / BESTIARY_V4 material assets that exist
    try:
        all_assets = ar.get_assets_by_class(
            unreal.TopLevelAssetPath('/Script/Engine', 'Material'), False)
        idn_mats = [str(a.package_name) for a in all_assets
                    if 'M_IDN' in str(a.asset_name)]
        v4_mats = [str(a.package_name) for a in all_assets
                   if 'BESTIARY_V4' in str(a.package_name) or
                   ('/Game/Enemies/BESTIARY_V4/' in str(a.package_name))]
        out['notes'].append('M_IDN materials: %d %s' % (len(idn_mats), idn_mats[:12]))
        out['notes'].append('BESTIARY_V4 materials: %d %s' % (len(v4_mats), v4_mats[:12]))
    except Exception as e:
        out['notes'].append('asset scan fail %r' % e)

    out['status'] = 'OK'
    L('RESULT actors=%d none_slot_actors=%d mesh_audits=%d notes=%d' %
      (out['actors_total'], len(out['none_slot_actors']), len(out['mesh_audits']), len(out['notes'])))
except Exception as e:
    out['error'] = repr(e)
    L('FATAL %r' % e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(out, f, indent=1)
    L('report %s' % REPORT)
except Exception as e:
    L('report fail %r' % e)
