"""enemy_pop_matfix_verify.py — FRESH-process verification of the enemy-pop fix.

Same-session verify is cache-stale (graytide-v2 run-1 lesson), so this reads
from disk in a NEW commandlet. READ-ONLY. Proves:
  1. Each BESTIARY_<Type> mesh's body slots (CHITIN/PLATE) now reference the
     new vivid M_ENEMY_<Type>_Body material, and ACCENT_EMISSIVE slots reference
     M_ENEMY_<Type>_Glow (contrast slots PLATE_DARK/CHITIN_BONE/PLATE_OXBLOOD
     left untouched).
  2. Each new material's baked BaseColor default reads back VIVID (saturated,
     above-district luminance) — NOT the ~0.04 charcoal that caused the blob.
Writes Docs/generated/enemy_pop_matfix_verify.json
"""
import os
import sys
import json

try:
    sys.argv += ["%s-cmd" % os.path.basename(sys.executable),
                 "-Run=PythonScript"]
except Exception:
    pass

import unreal

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, "Docs", "generated", "enemy_pop_matfix_verify.json")
DEST = "/Game/Enemies/BESTIARY"
B = DEST + "/"
TYPES = ["Graytide", "Ratline", "Drifter", "Bulwark", "Harrower"]

# Vivid bar: a body albedo must be saturated AND bright enough to separate from
# the drab district. Charcoal blobs were lum<0.15, sat<0.5. We require sat>=0.6
# and lum>=0.30 for a PASS (all five type colors exceed this comfortably).
SAT_MIN = 0.60
LUM_MIN = 0.30


def L(m):
    unreal.log("[ENEMYPOPV] " + str(m))


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def sat(c):
    mx = max(c)
    return (mx - min(c)) / mx if mx > 0 else 0.0


def part_of(name):
    up = str(name).upper()
    if up.endswith("_ACCENT_EMISSIVE"):
        return "glow"
    if up.endswith("_CHITIN_BONE"):
        return "contrast"
    if up.endswith("_PLATE_DARK") or up.endswith("_PLATE_OXBLOOD"):
        return "contrast"
    if up.endswith("_CHITIN") or up.endswith("_PLATE"):
        return "body"
    return "unknown"


def read_default_vec(mat, param):
    try:
        c = unreal.MaterialEditingLibrary.get_material_default_vector_parameter_value(mat, param)
        return [round(c.r, 4), round(c.g, 4), round(c.b, 4)]
    except Exception as e:
        return ["ERR", repr(e)[:80]]


def main():
    report = {"status": "FAIL", "types": {}, "materials": {}, "errors": []}
    all_ok = True
    try:
        mel = unreal.MaterialEditingLibrary
        # ---- 1. material readback (fresh load) ----
        for t in TYPES:
            mrow = {}
            for kind, param in (("Body", "BaseColor"), ("Glow", "EmissiveColor")):
                mp = "%sM_ENEMY_%s_%s" % (B, t, kind)
                if not unreal.EditorAssetLibrary.does_asset_exist(mp):
                    mrow[kind] = "MISSING"
                    all_ok = False
                    continue
                mat = unreal.EditorAssetLibrary.load_asset(mp)
                if mat is None:
                    mrow[kind] = "load-fail"
                    all_ok = False
                    continue
                col = read_default_vec(mat, param)
                entry = {param: col}
                if kind == "Body" and isinstance(col[0], float):
                    entry["lum"] = round(lum(col), 3)
                    entry["sat"] = round(sat(col), 3)
                    entry["vivid"] = (entry["sat"] >= SAT_MIN and entry["lum"] >= LUM_MIN)
                    if not entry["vivid"]:
                        all_ok = False
                if kind == "Glow" and isinstance(col[0], float):
                    entry["hdr"] = (max(col) >= 1.0)
                mrow[kind] = entry
            report["materials"][t] = mrow

        # ---- 2. mesh slot readback (fresh load) ----
        for t in TYPES:
            mp = "%sBESTIARY_%s.BESTIARY_%s" % (B, t, t)
            mesh = unreal.EditorAssetLibrary.load_asset(mp)
            if mesh is None:
                report["types"][t] = "mesh-load-fail"
                all_ok = False
                continue
            slots = mesh.get_editor_property("static_materials")
            rows = []
            body_ok = 0
            body_total = 0
            glow_ok = 0
            glow_total = 0
            for i, s in enumerate(slots):
                try:
                    mi = s.get_editor_property("material_interface")
                    nm = str(mi.get_name()) if mi else "<none>"
                except Exception:
                    nm = "<unreadable>"
                role = part_of(nm)
                rows.append({"i": i, "mat": nm, "role": role})
                if role == "body":
                    body_total += 1
                    if nm == "M_ENEMY_%s_Body" % t:
                        body_ok += 1
                elif role == "glow":
                    glow_total += 1
                    if nm == "M_ENEMY_%s_Glow" % t:
                        glow_ok += 1
            t_ok = (body_ok == body_total and body_total > 0 and glow_ok == glow_total)
            if not t_ok:
                all_ok = False
            report["types"][t] = {
                "slots": rows, "body_ok": "%d/%d" % (body_ok, body_total),
                "glow_ok": "%d/%d" % (glow_ok, glow_total), "pass": t_ok}
            L("%s body=%d/%d glow=%d/%d pass=%s"
              % (t, body_ok, body_total, glow_ok, glow_total, t_ok))
        report["status"] = "OK" if all_ok else "PARTIAL"
    except Exception as e:
        report["errors"].append(repr(e))
        L("FAIL: %r" % (e,))
        import traceback
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
        L("report %s" % REPORT)
    except Exception:
        L("report write failed")
    L("ENEMYPOPV_DONE status=%s" % report["status"])


main()