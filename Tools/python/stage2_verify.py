"""stage2_verify.py — FRESH-RELOAD readback of record for the stage-2 pass.

Separate process, fresh map load. Dumps:
- WRAITH07_MEGA_0..5 material slots (12 each): gate = slot10 MAT_ground kept,
  slot11 == BESTIARY_Bulwark_PLATE_DARK (no WorldGridMaterial), zero None slots.
- Ground actors (BO_Floor_*, BO_PitFloor, BO_PitRim_*): mesh + material names.
- Wall actors: BO_Wall_* == M_MAT_wall_concrete; cover/platform/ramp dump.
- EMSV_LampHead_* positions + material.
- IDN_* labels + positions (expect 12 = 9 existing + 3 new).
- Total actor count. Writes Docs/generated/stage2_verify.json.

Run: UnrealEditor-Cmd.exe TheCommander.uproject -run=pythonscript \
     -script=Tools/python/stage2_verify.py -nullrhi -unattended \
     -nosplash -NoSound -stdout -FullStdOutLogOutput
"""
import unreal
import os
import json
import time
import traceback

PROJ = unreal.SystemLibrary.get_project_directory()
MAP = '/Game/Maps/M_Blockout01'
REPORT = os.path.join(PROJ, 'Docs', 'generated', 'stage2_verify.json')

GROUND_LABELS = ['BO_Floor_N', 'BO_Floor_S', 'BO_Floor_E', 'BO_Floor_W',
                 'BO_PitFloor', 'BO_PitRim_W', 'BO_PitRim_N', 'BO_PitRim_S',
                 'BO_PitRim_E1', 'BO_PitRim_E2']
FLAT_WALL_LABELS = ['BO_Wall_N', 'BO_Wall_S', 'BO_Wall_E', 'BO_Wall_W']
OTHER_WALL_LABELS = (['BO_Cover_%02d' % k for k in range(8)] +
                     ['BO_Platform_NE', 'BO_Ramp_NE', 'BO_Ramp_Pit'])
MEGA_LABELS = ['WRAITH07_MEGA_%d' % k for k in range(6)]
EMSV_LABELS = ['EMSV_LampHead_E', 'EMSV_LampHead_W', 'EMSV_LampHead_S',
               'EMSV_LampHead_NE', 'EMSV_LampHead_NW']


def L(m):
    unreal.log('[STAGE2VERIFY] ' + str(m))


def comp_of(actor):
    try:
        c = actor.static_mesh_component
        if c is not None:
            return c
    except Exception:
        pass
    try:
        lst = actor.get_component_by_class(unreal.StaticMeshComponent)
        if lst:
            return lst[0]
    except Exception:
        pass
    return None


def slot_dump(comp):
    names = []
    try:
        n = comp.get_num_materials()
    except Exception:
        return names, -1
    for i in range(n):
        try:
            m = comp.get_material(i)
            names.append(m.get_name() if m else None)
        except Exception:
            names.append('<err>')
    return names, n


def main():
    out = {'status': 'FAIL', 'checks': {}, 'errors': []}
    try:
        try:
            unreal.EditorLevelLibrary.load_level(MAP)
        except Exception:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
        time.sleep(5.0)
        sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        actors = sub.get_all_level_actors()
        out['actor_total'] = len(actors)
        L('fresh load, actors=%d' % len(actors))
        by_label = {}
        for a in actors:
            try:
                lbl = a.get_actor_label()
                if lbl:
                    by_label[lbl] = a
            except Exception:
                continue

        # ---- mega slots ----
        mega = {}
        mega_ok = True
        for lbl in MEGA_LABELS:
            a = by_label.get(lbl)
            if a is None:
                mega[lbl] = {'error': 'missing'}
                mega_ok = False
                continue
            comp = comp_of(a)
            if comp is None:
                mega[lbl] = {'error': 'no-comp'}
                mega_ok = False
                continue
            names, n = slot_dump(comp)
            row = {'slots': names, 'count': n}
            if n != 12:
                row['fail_count'] = True
                mega_ok = False
            if len(names) >= 12:
                if names[10] != 'MAT_ground':
                    row['fail_slot10'] = names[10]
                    mega_ok = False
                if names[11] != 'BESTIARY_Bulwark_PLATE_DARK':
                    row['fail_slot11'] = names[11]
                    mega_ok = False
            if any(x is None for x in names):
                row['none_slots'] = [i for i, x in enumerate(names) if x is None]
                mega_ok = False
            mega[lbl] = row
        out['mega'] = mega
        out['checks']['mega_slots_ok'] = mega_ok
        L('mega slots ok=%s (slot10=MAT_ground, slot11=PLATE_DARK, no Nones)' % mega_ok)

        # ---- ground actors ----
        ground = {}
        ground_ok = True
        for lbl in GROUND_LABELS:
            a = by_label.get(lbl)
            if a is None:
                ground[lbl] = {'error': 'missing'}
                ground_ok = False
                continue
            comp = comp_of(a)
            row = {}
            if comp is None:
                row['error'] = 'no-comp'
                ground_ok = False
            else:
                try:
                    msh = comp.get_static_mesh()
                    row['mesh'] = msh.get_name() if msh else ''
                except Exception:
                    pass
                names, n = slot_dump(comp)
                row['materials'] = names
                if any(m is None for m in names):
                    row['none_slots'] = True
                    ground_ok = False
                if 'M_MAT_road' not in [m for m in names if m]:
                    row['warn_not_road'] = names
            ground[lbl] = row
        out['ground'] = ground
        out['checks']['ground_ok'] = ground_ok
        L('ground ok=%s' % ground_ok)

        # ---- walls ----
        walls = {}
        walls_ok = True
        for lbl in FLAT_WALL_LABELS:
            a = by_label.get(lbl)
            row = {}
            if a is None:
                row['error'] = 'missing'
                walls_ok = False
            else:
                comp = comp_of(a)
                names, n = slot_dump(comp) if comp else ([], -1)
                row['materials'] = names
                if 'M_MAT_wall_concrete' not in [m for m in names if m]:
                    row['fail_not_concrete'] = names
                    walls_ok = False
            walls[lbl] = row
        for lbl in OTHER_WALL_LABELS:
            a = by_label.get(lbl)
            if a is None:
                walls[lbl] = {'error': 'missing'}
                continue
            comp = comp_of(a)
            names, n = slot_dump(comp) if comp else ([], -1)
            row = {'materials': names}
            if any(m is None for m in names):
                row['none_slots'] = True
                walls_ok = False
            walls[lbl] = row
        out['walls'] = walls
        out['checks']['walls_ok'] = walls_ok
        L('walls ok=%s' % walls_ok)

        # ---- emissive heads ----
        emsv = {}
        emsv_ok = True
        for lbl in EMSV_LABELS:
            a = by_label.get(lbl)
            if a is None:
                emsv[lbl] = {'error': 'missing'}
                emsv_ok = False
                continue
            try:
                loc = a.get_actor_location()
                pos = [round(float(loc.x), 1), round(float(loc.y), 1), round(float(loc.z), 1)]
            except Exception:
                pos = None
            comp = comp_of(a)
            names, n = slot_dump(comp) if comp else ([], -1)
            row = {'loc': pos, 'materials': names}
            if 'M_IDN_lantern_glass' not in [m for m in names if m]:
                row['warn_mat'] = names
            emsv[lbl] = row
        out['emissive'] = emsv
        out['checks']['emissive_ok'] = emsv_ok
        L('emissive ok=%s' % emsv_ok)

        # ---- identity ----
        idn = {}
        for a in actors:
            try:
                lbl = a.get_actor_label()
            except Exception:
                continue
            if lbl and lbl.startswith('IDN_'):
                try:
                    loc = a.get_actor_location()
                    idn[lbl] = [round(float(loc.x), 1), round(float(loc.y), 1),
                                round(float(loc.z), 1)]
                except Exception:
                    idn[lbl] = 'loc-fail'
        out['identity'] = idn
        idn_ok = len(idn) >= 12
        out['checks']['identity_ok'] = idn_ok
        L('identity count=%d ok=%s' % (len(idn), idn_ok))

        if not mega_ok:
            out['errors'].append('mega')
        if not ground_ok:
            out['errors'].append('ground')
        if not walls_ok:
            out['errors'].append('walls')
        if not emsv_ok:
            out['errors'].append('emissive')
        if not idn_ok:
            out['errors'].append('identity')
        out['status'] = 'OK' if not out['errors'] else 'PARTIAL'
    except Exception as e:
        out['fatal'] = repr(e)
        L('FATAL %r' % (e,))
        L(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, 'w') as fh:
            json.dump(out, fh, indent=1)
        L('report: %s' % REPORT)
    except Exception as e:
        L('report write failed: %r' % (e,))
    L('VERIFY_DONE status=%s errors=%s actor_total=%s' %
      (out.get('status'), out.get('errors'), out.get('actor_total')))


main()