"""
probe_enemy_parent.py — UE 5.8. READ-ONLY recon for the enemy-pop fix.

The 24 bestiary MICs expose DiffuseColor/EmissiveColor but with
`association: GlobalParameter` — the per-instance setter returns False, so the
body can't be retinted per-MIC. Before choosing the fix, find out:
  1. What IS the parent of each enemy MIC? (shared base material, or per-part?)
  2. Does the parent graph expose an editable base-color the whole family
     inherits (-> edit parent once, keep texture detail), or is color baked?
  3. Are the ACCENT_EMISSIVE MICs' parents different (glow path)?

Tries multiple parent-access APIs (the first probe's str() conversion failed
but the parent object clearly EXISTS). Writes
Docs/generated/enemy_parent_probe.json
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
REPORT = os.path.join(PROJ, "Docs", "generated", "enemy_parent_probe.json")
DEST = "/Game/Enemies/BESTIARY"
SAMPLES = ["BESTIARY_Bulwark_CHITIN", "BESTIARY_Bulwark_PLATE",
           "BESTIARY_Bulwark_ACCENT_EMISSIVE", "BESTIARY_Graytide_CHITIN",
           "BESTIARY_Harrower_ACCENT_EMISSIVE"]


def log(m):
    unreal.log("[ENEMYPARENT] " + str(m))


def obj_path(o):
    """Best-effort object path/name, several fallbacks."""
    for meth in ("get_path_name", "get_full_name", "get_name"):
        try:
            return str(getattr(o, meth)())
        except Exception:
            continue
    try:
        return str(o.path_name)
    except Exception:
        try:
            return str(o)
        except Exception:
            return "?"


def read_parent(mat):
    """Try every known way to get a MIC's parent."""
    out = {}
    for prop in ("parent", "material_parent"):
        try:
            p = mat.get_editor_property(prop)
            if p is not None:
                out[prop] = obj_path(p)
                try:
                    out[prop + "_class"] = str(p.get_class().get_name())
                except Exception:
                    pass
        except Exception as e:
            out[prop] = "err:%r" % (e,)
    return out


def parent_expressions(mat):
    """If parent is a Material, list its expression node classes."""
    try:
        p = mat.get_editor_property("parent")
    except Exception:
        return None
    if p is None:
        return None
    exprs = []
    for fn in ("get_material_expression", ):
        pass
    try:
        # MaterialEditingLibrary can enumerate expressions on a Material
        exprs = unreal.MaterialEditingLibrary.get_material_expression_names(p) \
            if hasattr(unreal.MaterialEditingLibrary, "get_material_expression_names") else None
    except Exception:
        exprs = None
    if exprs is None:
        # fallback: try the editor property
        try:
            lst = p.get_editor_property("expression_collection")
            exprs = [str(e.__class__.__name__) for e in lst]
        except Exception:
            exprs = ["<unreadable>"]
    return exprs


def main():
    report = {"samples": [], "errors": []}
    try:
        for name in SAMPLES:
            path = "%s/%s" % (DEST, name)
            entry = {"name": name, "path": path}
            try:
                if not unreal.EditorAssetLibrary.does_asset_exist(path):
                    entry["exists"] = False
                    report["samples"].append(entry)
                    continue
                entry["exists"] = True
                mat = unreal.EditorAssetLibrary.load_asset(path)
                entry["class"] = str(mat.get_class().get_name())
                entry["parent"] = read_parent(mat)
                entry["parent_expressions"] = parent_expressions(mat)
            except Exception:
                entry["err"] = traceback.format_exc(limit=2)
            report["samples"].append(entry)
            log("%s parent=%s" % (name, entry.get("parent")))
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
    log("REPORT %s" % REPORT)


main()