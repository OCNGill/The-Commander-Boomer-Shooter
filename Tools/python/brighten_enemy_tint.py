"""
brighten_enemy_tint.py — Ebert round-040 fix #2 (ENEMY POP), UE 5.8.

Ebert measured: "Enemies read as dark-gray blobs — black/gray is the dominant
quantized color in 6 of 8 frames... threats do not separate from the drab
district." Root cause traced: ALL five enemy types share ONE material
(M_BESTIARY_Chitin) tinted dark olive LinearColor(0.35,0.42,0.18) — low
luminance, low saturation, same warm-drab band as the district.

Fix: re-tint the shared MIC to a VIVID saturated orange-red
(0.88,0.38,0.12) — high saturation + slightly-above-district luminance, so
enemy albedo reads clearly above the environment band (Ebert's target:
"a 20m enemy identifiable in under a second"). The five types still differ by
SILHOUETTE (distinct meshes), so identifiability is preserved.

Sets BOTH 'BaseColor' and 'Color' vector params (whichever the parent exposes
wins; the other is a harmless no-op) — matches import_bestiary_fbx.ensure_material.
"""

import os
import sys
import json
import traceback

try:
    sys.argv += ["%s-cmd" % os.path.basename(sys.executable),
                 "-Run=PythonScript"]
except Exception:
    pass

import unreal

PROJ = "C:/Users/steph/source/repos/OCNGill/The_Commander_Boomer_Shooter"
MAT_PATH = "/Game/Enemies/BESTIARY/M_BESTIARY_Chitin"
REPORT = os.path.join(PROJ, "Docs", "generated", "enemy_tint_report.json")
# Vivid orange-red: saturated, hostile, pops against the muted olive/brown/tan
# district. Luminance ~0.48 sits above the environment band (~0.35-0.45).
VIVID = unreal.LinearColor(0.88, 0.38, 0.12, 1.0)


def log(m):
    unreal.log("[ENEMYTINT] " + str(m))


def main():
    report = {"mat": MAT_PATH, "tint": [0.88, 0.38, 0.12], "params_set": [],
              "ok": False}
    try:
        if not unreal.EditorAssetLibrary.does_asset_exist(MAT_PATH):
            log("FATAL: %s not found" % MAT_PATH)
            report["error"] = "mat-missing"
            _write(report)
            return
        mat = unreal.EditorAssetLibrary.load_asset(MAT_PATH)
        if mat is None:
            log("FATAL: load returned None")
            report["error"] = "load-none"
            _write(report)
            return
        for pname in ("BaseColor", "Color"):
            try:
                unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
                    mat, pname, VIVID)
                report["params_set"].append(pname)
                log("set %s -> vivid orange-red" % pname)
            except Exception as e:
                log("param %s not settable: %r" % (pname, e))
        try:
            unreal.EditorAssetLibrary.save_asset(MAT_PATH)
            log("saved")
        except Exception as e:
            log("save failed: %r" % e)
        report["ok"] = len(report["params_set"]) > 0
    except Exception:
        report["error"] = traceback.format_exc(limit=3)
        log("EXC " + report["error"])
    _write(report)


def _write(report):
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    except Exception:
        pass
    log("REPORT %s" % REPORT)


main()