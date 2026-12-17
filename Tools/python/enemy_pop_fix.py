"""
enemy_pop_fix.py — Ebert round-040 fix #2 (ENEMY POP), UE 5.8.

Ebert: enemies are "dark-gray blobs... no emissive glow... matte, low
saturation"; threats don't separate from the drab district. Probe confirmed the
enemy materials are MaterialInstanceConstants (BESTIARY_<Type>_<Part>) under
/Game/Enemies/BESTIARY — editable.

Fix: give every enemy a VIVID per-type identity so albedo+luminance sit clearly
above the environment band (Ebert target: 20m enemy identifiable <1s), and make
the ACCENT_EMISSIVE parts actually glow. Per-type hues keep threats
identifiable; silhouettes already differ by mesh.

Defensive: reads each MIC's existing vector params (multiple API attempts), then
tries to set BaseColor/Color (body parts) and Emissive params (ACCENT_EMISSIVE).
Reports per-MIC exactly which params existed and which sets succeeded, so we
know if the parent exposes the knobs at all.

Writes Docs/generated/enemy_pop_fix_report.json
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
REPORT = os.path.join(PROJ, "Docs", "generated", "enemy_pop_fix_report.json")
DEST = "/Game/Enemies/BESTIARY"

# Per-type vivid IDENTITY for the main body (CHITIN + PLATE). The FBX authored
# these near-black (DiffuseColor ~0.04-0.12 = charcoal) — that IS the "dark-gray
# blob". Saturated, above-district-luminance hues so the body reads at 20m.
TYPE_COLORS = {
    "Graytide": (0.62, 0.11, 0.09),   # crimson carapace
    "Ratline":  (0.80, 0.42, 0.07),   # amber swarm
    "Drifter":  (0.09, 0.46, 0.54),   # teal floater
    "Bulwark":  (0.72, 0.30, 0.07),   # rust-heavy
    "Harrower": (0.52, 0.58, 0.09),   # sickly yellow-green
}
# ACCENT_EMISSIVE glow, type-hued, HDR (>1.0 = bloom). Accents already glow
# green; re-hue them to the type so threats are identifiable by colour too.
TYPE_GLOW = {
    "Graytide": (1.40, 0.25, 0.20),
    "Ratline":  (1.60, 0.85, 0.15),
    "Drifter":  (0.20, 1.10, 1.30),
    "Bulwark":  (1.50, 0.62, 0.15),
    "Harrower": (1.10, 1.25, 0.20),
}


def log(m):
    unreal.log("[ENEMYPOP] " + str(m))


def read_vector_params(mat):
    """Best-effort read of a MIC's vector parameter names."""
    names = []
    for prop in ("vector_parameter_values", "VectorParameterValues"):
        try:
            vals = mat.get_editor_property(prop)
            for v in vals:
                nm = None
                for attr in ("parameter_name", "name", "ParameterName"):
                    try:
                        nm = str(getattr(v, attr))
                        break
                    except Exception:
                        nm = None
                names.append(nm or str(v))
            if names:
                break
        except Exception:
            continue
    return names


def try_set(mat, param, color):
    try:
        ok = unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
            mat, param, unreal.LinearColor(color[0], color[1], color[2], 1.0))
        return (bool(ok), None)
    except Exception as e:
        return (False, repr(e)[:200])


def type_of(name):
    for t in TYPE_COLORS:
        if ("_%s_" % t) in name or name.endswith("_%s" % t):
            return t
    return None


def main():
    report = {"mics": [], "set_ok": 0, "set_fail": 0, "errors": []}
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        assets = ar.get_assets_by_path("/Game", recursive=True)
        for a in assets:
            try:
                name = str(a.asset_name)
                if "BESTIARY" not in name.upper():
                    continue
                try:
                    cls = str(a.asset_class_path.asset_name)
                except Exception:
                    cls = str(a.asset_class)
                if "MaterialInstance" not in cls and "Material" not in cls:
                    continue
                if "Material" not in cls:
                    continue
                mat = a.get_asset()
                if mat is None:
                    continue
                entry = {"name": name, "existing_params": read_vector_params(mat),
                         "set": []}
                t = type_of(name)
                if not t:
                    entry["role"] = "no-type"
                    report["mics"].append(entry)
                    continue
                up = name.upper()
                # Part role -> which knob. The FBX MICs expose DiffuseColor (body)
                # + EmissiveColor (glow) — NOT BaseColor/Color. CHITIN+PLATE are the
                # near-black main body (the "blob"); ACCENT_EMISSIVE already glows.
                # PLATE_DARK / CHITIN_BONE / PLATE_OXBLOOD are intentional contrast
                # details — left untouched so the vivid body still has structure.
                if "ACCENT_EMISSIVE" in up:
                    role, param, col = "emissive", "EmissiveColor", TYPE_GLOW[t]
                elif up.endswith("_CHITIN") or up.endswith("_PLATE"):
                    role, param, col = "body", "DiffuseColor", TYPE_COLORS[t]
                else:
                    role, param, col = "contrast-skip", None, None
                entry["role"] = role
                if param:
                    ok, err = try_set(mat, param, col)
                    if ok:
                        entry["set"].append(param)
                        report["set_ok"] += 1
                    else:
                        report["set_fail"] += 1
                        entry["err"] = err
                try:
                    unreal.EditorAssetLibrary.save_asset(str(a.package_name) + "." + name)
                except Exception:
                    try:
                        unreal.EditorAssetLibrary.save_loaded_asset(mat)
                    except Exception:
                        pass
                report["mics"].append(entry)
                log("%s params=%s set=%s" % (name, entry["existing_params"], entry["set"]))
            except Exception:
                report["errors"].append(traceback.format_exc(limit=1))
    except Exception:
        report["errors"].append(traceback.format_exc(limit=3))
    _write(report)


def _write(report):
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    except Exception:
        pass
    log("REPORT %s — set_ok=%d set_fail=%d mics=%d"
        % (REPORT, report["set_ok"], report["set_fail"], len(report["mics"])))


main()