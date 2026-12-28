"""import_identity_kit.py — import the 5 Plymouth identity FBXs into UE.

Source: Tools/blender/out_identity_kit/*.fbx (kitbash fallback kit, 2026-12-28)
Dest:   /Game/Plymouth/Identity (fresh folder — never clobbers shipping assets)
Read-only w.r.t. Content/Maps/. Writes Docs/generated/identity_kit_import_report.json.

Run:
  UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
    -script=Tools/python/import_identity_kit.py -nullrhi -unattended \
    -nosplash -NoSound -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json

PROJ = unreal.SystemLibrary.get_project_directory()
FBX_DIR = os.path.join(PROJ, 'Tools', 'blender', 'out_identity_kit')
DEST = '/Game/Plymouth/Identity'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'identity_kit_import_report.json')

PIECES = ['IDN_Lighthouse', 'IDN_Dock', 'IDN_Seawall', 'IDN_FishShack', 'IDN_Props']


def L(m):
    unreal.log('[IDNIMPORT] ' + str(m))


out = {'imported': [], 'errors': []}
try:
    for name in PIECES:
        fbx = os.path.join(FBX_DIR, name + '.fbx')
        if not os.path.exists(fbx):
            out['errors'].append({'piece': name, 'error': 'missing fbx'})
            L('MISSING %s' % fbx)
            continue
        try:
            task = unreal.AssetImportTask()
            task.filename = fbx
            task.destination_path = DEST
            task.destination_name = name
            task.replace_existing = True
            task.save = True
            task.automated = True
            options = unreal.FbxImportUI()

            def sset(obj, prop, val):
                try:
                    obj.set_editor_property(prop, val)
                    return True
                except Exception:
                    return False

            sset(options, 'import_mesh', True)
            sset(options, 'import_as_skeletal', False)
            sset(options, 'import_materials', True)
            sset(options, 'import_textures', False)
            task.options = options
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            paths = list(task.imported_object_paths)
            L('%s imported_object_paths=%s' % (name, paths))
            mesh_path = ''
            tris = -1
            for p in paths:
                obj = unreal.EditorAssetLibrary.load_asset(p)
                if isinstance(obj, unreal.StaticMesh):
                    mesh_path = p
                    try:
                        tris = obj.get_num_triangles()
                    except Exception:
                        tris = -1
                    break
            out['imported'].append({'piece': name, 'mesh': mesh_path, 'tris': tris})
            L('OK %s -> %s tris=%s' % (name, mesh_path, tris))
        except Exception as e:
            out['errors'].append({'piece': name, 'error': repr(e)})
            L('ERROR %s: %r' % (name, e))
    out['status'] = 'OK' if len(out['imported']) == len(PIECES) and not out['errors'] else 'PARTIAL'
    L('RESULT imported=%d errors=%d status=%s'
      % (len(out['imported']), len(out['errors']), out['status']))
except Exception as e:
    out['error'] = repr(e)
    L('FATAL %r' % e)

try:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w') as f:
        json.dump(out, f, indent=2)
    L('report written %s' % REPORT)
except Exception as e:
    L('report write fail %r' % e)
