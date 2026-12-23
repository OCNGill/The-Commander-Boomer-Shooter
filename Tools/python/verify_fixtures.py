import json, time, unreal

MAP = "/Game/Maps/M_Blockout01"
OUT = r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter\CommandCenter\outputs\nightshift\fixture_verify.json"

def log(s):
    unreal.log("[FIXTURE_VERIFY] " + s)

def load_map():
    try:
        unreal.EditorLoadingAndSavingUtils.load_map(MAP)
        log("load_map requested")
    except Exception as e:
        log("load_map failed: %r" % e)
        try:
            unreal.EditorLevelLibrary.load_level(MAP)
            log("EditorLevelLibrary.load_level ok")
        except Exception as e2:
            log("EditorLevelLibrary failed: %r" % e2)
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
            log("LevelEditorSubsystem.load_level ok")

def enumerate_actors():
    try:
        return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    except Exception as e:
        log("EditorActorSubsystem failed: %r" % e)
    try:
        return list(unreal.EditorLevelLibrary.get_all_level_actors())
    except Exception as e:
        log("EditorLevelLibrary enumeration failed: %r" % e)
    return []

load_map()
fixtures = []
for attempt in range(10):
    time.sleep(2.0)
    actors = enumerate_actors()
    fixtures = [a for a in actors if "_Fixture" in a.get_actor_label()]
    log("attempt %d total=%d fixtures=%d" % (attempt, len(actors), len(fixtures)))
    if len(fixtures) >= 10:
        break

report = {"map": MAP, "total_actors": len(actors), "fixture_actors": []}
for a in fixtures:
    t = a.get_actor_transform()
    report["fixture_actors"].append({
        "label": a.get_actor_label(),
        "class": a.get_class().get_name(),
        "location": [round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)],
        "scale": [round(t.scale.x, 3), round(t.scale.y, 3), round(t.scale.z, 3)],
    })
lights = []
for a in actors:
    if a.get_class().get_name() in ("PointLight", "SpotLight"):
        lights.append(a.get_actor_label())
report["lights"] = lights
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(report, fh, indent=2)
log("WROTE " + OUT)
