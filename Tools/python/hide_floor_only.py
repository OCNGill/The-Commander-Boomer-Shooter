# hide_floor_only.py — THE HIDES TEST: is the visible ground the BO_Floor slabs?
#
# Five material-swap rounds rendered identical off-white striped ground; all
# caches purged (DDC, Zen, pkg Saved, pkg dir); runtime subsystem cleared of
# floor/wall overrides. Remaining question: WHAT surface is the visible ground?
# This hides EVERY actor except: BO_Floor_N/S/E/W, BO_PitFloor, BO_PlayerStart,
# BO_Sun, LGT_Fog. Saves the map (hidden state cooks). Then:
#   ground = cobblestone  -> slabs ARE the visible ground (swap lane works)
#   ground = stripes      -> slabs render stripes despite cobble M_MAT_road
#   ground = void/skybox  -> slabs never rendered; something else was the ground
# Also dumps the FULL actor census (classes included) — the Landscape question.
# RESTORE: unhide_floor_only.py reverses this.
import json
import os

import unreal

MAP_PATH = '/Game/Maps/M_Blockout01'
KEEP = {
    'BO_Floor_N', 'BO_Floor_S', 'BO_Floor_E', 'BO_Floor_W', 'BO_PitFloor',
    'BO_PlayerStart', 'BO_Sun', 'LGT_Fog',
}

out = {'steps': [], 'census': [], 'hidden': [], 'kept': []}
try:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()
    out['steps'].append('map loaded, actors=%d' % len(actors))

    for a in actors:
        if a is None:
            continue
        name = a.get_actor_label() or a.get_name()
        cls = a.get_class().get_name()
        out['census'].append({'name': name, 'class': cls})
        if name in KEEP:
            out['kept'].append(name)
            continue
        # Cookable hide: SetActorHiddenInGame persists + cooks (the editor
        # 'eye' temporary-hide does NOT cook).
        try:
            a.set_actor_hidden_in_game(True)
            out['hidden'].append(name)
        except Exception as ex:
            out['steps'].append('hide err %s: %s' % (name, str(ex)[:80]))

    out['steps'].append('hidden=%d kept=%d' % (len(out['hidden']), len(out['kept'])))

    # Save the map so the hidden state cooks. Round 1 used save_loaded_asset
    # and the uasset NEVER changed (mtime frozen, git clean) — SetActorHiddenInGame
    # does not dirty the package by itself. Now: explicit dirty marks + save_map.
    map_asset = unreal.EditorAssetLibrary.load_asset(MAP_PATH)
    dirty_marked = 0
    for a in actors:
        if a is None:
            continue
        try:
            a.mark_package_dirty()
            dirty_marked += 1
        except Exception:
            pass
    out['steps'].append('mark_package_dirty on %d actors' % dirty_marked)
    saved = False
    try:
        saved = unreal.EditorLoadingAndSavingUtils.save_map(map_asset)
    except Exception as ex:
        out['steps'].append('save_map err: %s' % str(ex)[:100])
    if not saved:
        try:
            saved = unreal.EditorAssetLibrary.save_loaded_asset(map_asset)
        except Exception:
            saved = False
    out['steps'].append('map saved: %r' % (saved,))

    # Read-back verification: reload the map and check a sample actor's hidden
    # state persisted.
    try:
        unreal.EditorLoadingAndSavingUtils.load_map(MAP_PATH)
        eas2 = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        sample = None
        for a in eas2.get_all_level_actors():
            if a is not None and (a.get_actor_label() or a.get_name()) == 'BO_Wall_N':
                sample = a
                break
        if sample is not None:
            try:
                out['readback_hidden'] = bool(sample.get_editor_property('hidden'))
            except Exception:
                try:
                    out['readback_hidden'] = bool(sample.hidden)
                except Exception:
                    out['readback_hidden'] = 'unknown'
        else:
            out['readback_hidden'] = 'actor-not-found'
    except Exception as ex:
        out['readback_hidden'] = 'readback-err: %s' % str(ex)[:80]

    out['verdict'] = 'SAVED' if saved else 'SAVE_FAILED'
except Exception as e:  # noqa: BLE001
    import traceback
    out['verdict'] = 'FAIL'
    out['fatal'] = '%s: %s' % (type(e).__name__, e)
    out['trace'] = traceback.format_exc()

path = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Docs',
    'generated', 'hide_floor_only.json'))
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
unreal.log('[HIDEFLOOR] verdict=%s census=%d kept=%r'
           % (out.get('verdict'), len(out['census']), out.get('kept')))
print('[HIDEFLOOR_DONE]', out.get('verdict'))
