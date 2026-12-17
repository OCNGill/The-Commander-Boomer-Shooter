"""
probe_bestiary_materials.py — UE 5.8. READ-ONLY probe.

Ebert fix #2 (enemy pop): enemies render as dark charcoal blobs with "no
emissive glow". The FBX carries authored material sets (PLATE/CHITIN/
CHITIN_BONE/PLATE_DARK/ACCENT_EMISSIVE per type). Before any surgery, find
out what those assets ACTUALLY are in UE: Material vs MaterialInstanceConstant,
parent, and which vector/scalar params they expose (so a vivid tint or an
emissive lift can be applied via parameters if possible).

Writes Docs/generated/bestiary_materials_probe.json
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
REPORT = os.path.join(PROJ, "Docs", "generated", "bestiary_materials_probe.json")


def log(m):
    unreal.log("[BESTMAT] " + str(m))


def main():
    report = {"materials": [], "errors": []}
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        # scan everything, filter BESTIARY materials
        assets = ar.get_assets_by_path("/Game", recursive=True)
        for a in assets:
            try:
                name = str(a.asset_name)
                path = str(a.package_name)
                if "BESTIARY" not in name.upper():
                    continue
                cls = str(a.asset_class_path.asset_name if hasattr(a.asset_class_path, 'asset_name') else a.asset_class)
                if "Material" not in cls:
                    continue
                entry = {"name": name, "path": path, "class": cls}
                try:
                    asset = a.get_asset()
                    if asset is None:
                        entry["load"] = "none"
                        report["materials"].append(entry)
                        continue
                    # parent
                    try:
                        parent = asset.get_editor_property("parent") if "Instance" in cls else None
                        if parent is not None:
                            entry["parent"] = str(get_editor_path(parent))
                    except Exception:
                        pass
                    # editable params (MIC): vector + scalar
                    try:
                        vecs = list(asset.get_editor_property("vector_parameter_values"))
                        entry["vector_params"] = [str(v.name) for v in vecs]
                    except Exception:
                        pass
                    try:
                        scalars = list(asset.get_editor_property("scalar_parameter_values"))
                        entry["scalar_params"] = [str(v.name) for v in scalars]
                    except Exception:
                        pass
                except Exception as e:
                    entry["load_err"] = repr(e)
                report["materials"].append(entry)
            except Exception:
                report["errors"].append(traceback.format_exc(limit=1))
    except Exception:
        report["errors"].append(traceback.format_exc(limit=3))
    _write(report)


def get_editor_path(obj):
    try:
        return unreal.PathObjectPath(obj.get_outermost()) if hasattr(obj, 'get_outermost') else str(obj)
    except Exception:
        try:
            return str(obj.path_name)
        except Exception:
            return "?"


def _write(report):
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    except Exception:
        pass
    log("REPORT %s — %d materials" % (REPORT, len(report["materials"])))


main()