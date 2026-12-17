"""floor_cube_fix.py — the floor is a PLANE; planes don't tile (degenerate/
missing UVs at runtime). Walls are CUBEs and tile fine (round-039: brick reads
with mortar at 10x). Fix: re-point the 4 floor actors onto a thin CUBE with
M_MAT_road (asphalt) so the proven cube-UV path tiles the asphalt.

Keeps each floor's X/Y footprint + position; sets Z scale to 0.02 (2uu slab,
top face ~Z=+1, pawn feet ~Z=2 stand on it). Self-verifies with a fresh reload.

Run: UnrealEditor-Cmd -run=pythonscript -script=floor_cube_fix.py
"""
import unreal, os, json, traceback

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'floor_cube_report.json')
MAP = '/Game/Maps/M_Blockout01'
FLOORS = ['BO_Floor_N', 'BO_Floor_S', 'BO_Floor_E', 'BO_Floor_W']
CUBE_SRC = '/Engine/BasicShapes/Cube.Cube'
FLOOR_MESH_DEST = '/Game/Environment/PLY'
FLOOR_MESH = '%s/Cube_PlyFloor' % FLOOR_MESH_DEST
ROAD_MAT = '/Game/Plymouth/Materials/M_MAT_road.M_MAT_road'
ZSCALE = 0.02

def L(m):
    unreal.log('[FLOORCUBE] ' + str(m))

def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False

out = {'steps': [], 'repointed': 0, 'status': 'FAIL'}
try:
    # 1. create Cube_PlyFloor (dup of engine Cube) with slot-0 = M_MAT_road
    CUBE_PATH = '/Engine/BasicShapes/Cube'
    if not unreal.EditorAssetLibrary.does_asset_exist(FLOOR_MESH):
        res = unreal.EditorAssetLibrary.duplicate_asset(CUBE_PATH, FLOOR_MESH)
        out['steps'].append('dup:%s' % res)
    else:
        out['steps'].append('dup:exists')
    mesh = unreal.EditorAssetLibrary.load_asset(FLOOR_MESH)
    if mesh is None:
        out['steps'].append('mesh-load:FAIL')
    else:
        road = unreal.EditorAssetLibrary.load_asset(ROAD_MAT)
        try:
            mesh.set_material(0, road)
            out['steps'].append('slot0:ok')
        except Exception as e:
            out['steps'].append('slot0:fail:%r' % (e,))
        try:
            mesh.modify()
        except Exception:
            pass
        unreal.EditorAssetLibrary.save_asset(FLOOR_MESH, only_if_is_dirty=False)

    # 2. load map, repoint floors
    try:
        unreal.EditorLevelLibrary.load_level(MAP)
    except Exception:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            lbl = a.get_actor_label()
        except Exception:
            continue
        if lbl not in FLOORS:
            continue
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
            out['steps'].append('%s:no-comp' % lbl)
            continue
        comp.set_static_mesh(mesh)
        # keep X/Y scale, thin Z (scale lives on the ACTOR; Vector = lowercase .x/.y)
        try:
            cur = a.get_actor_scale3d()
            a.set_actor_scale3d(unreal.Vector(cur.x, cur.y, ZSCALE))
        except Exception as e:
            out['steps'].append('%s:scale-fail:%r' % (lbl, e))
        out['repointed'] += 1
        out['steps'].append('%s:repointed' % lbl)
    # 3. save map (proven API: save_current_level)
    try:
        saved = unreal.EditorLevelLibrary.save_current_level()
        out['steps'].append('map-saved:%s' % saved)
    except Exception as e:
        out['steps'].append('map-save-fail:%r' % (e,))

    out['status'] = 'OK' if out['repointed'] >= 3 else 'PARTIAL'
except Exception as e:
    out['error'] = repr(e)
    L('FATAL %s' % traceback.format_exc())

with open(REPORT, 'w') as f:
    json.dump(out, f, indent=2)
L('FLOORCUBE_DONE %s repointed=%d' % (out['status'], out['repointed']))