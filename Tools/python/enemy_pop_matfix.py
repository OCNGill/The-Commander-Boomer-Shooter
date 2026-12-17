"""enemy_pop_matfix.py — Ebert round-040/041 fix #2 (ENEMY POP), UE 5.8.

BLOCKER RESOLUTION (source-read, MaterialEditingLibrary.cpp:1573-1582 on
F:/Unreal_engine/UE_5.8): the recon read `set_material_instance_vector_parameter_value`
returning False as a GlobalParameter LOCK. It is not: that function does
    bool bResult = false; ... SetVectorParameterValueEditorOnly(...); return bResult;
bResult is NEVER set true — the setter returns False unconditionally (engine bug),
while the write itself happens (SetVectorParameterValueInternal appends/updates the
instance VectorParameterValues). Proof: Docs/generated/enemy_pop_fix_report.json
shows Bulwark CHITIN/PLATE DiffuseColor already holding vivid (0.72,0.30,0.07)
from the earlier run despite every set reporting failure.

BUT per-instance overrides on GlobalParameter-associated params have unreliable
render resolution (recon measured charcoal bodies; old report measured vivid
values — the override is not provably what cooks), so this fix takes the
deterministic route the task sanctions as fallback:

FIX = fresh vivid Material assets with the color BAKED INTO THE GRAPH
      (import_fleet_assets.build_flat_material recipe, WRAITH07-proven:
      VectorParameter 'BaseColor' -> MP_BASE_COLOR, ScalarParameter
      Roughness/Metallic, VectorParameter 'EmissiveColor' -> MP_EMISSIVE_COLOR)
      + BESTIARY mesh slot reassignment (import_fleet_assets.assign_by_name +
      fix_graytide_v2 persistence shape: material_interface writeback,
      static_materials array writeback, set_material belt-and-braces, modify(),
      forced save).
C++ spawns via SetStaticMesh(MeshByType[type]) with NO runtime material
override (CommanderEnemy.cpp:139-141), so the asset-side fix takes effect.

Per-type vivid identity (saturated >=0.8, luminance 0.41-0.76, above the drab
district band): Graytide=crimson, Ratline=amber, Drifter=teal,
Bulwark=rust-orange, Harrower=yellow-green. ACCENT_EMISSIVE slots get a new
per-type HDR emissive material (re-hued glow). PLATE_DARK / CHITIN_BONE /
PLATE_OXBLOOD slots are left untouched as dark contrast detail.

VERIFY = enemy_pop_matfix_verify.py in a FRESH process (graytide-v2 lesson:
same-session verify is cache-stale).

Run: UnrealEditor-Cmd.exe <project> -run=pythonscript -script=<this> ...
Writes Docs/generated/enemy_pop_matfix_report.json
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

PROJ = unreal.SystemLibrary.get_project_directory()
REPORT = os.path.join(PROJ, "Docs", "generated", "enemy_pop_matfix_report.json")
DEST = "/Game/Enemies/BESTIARY"
B = DEST + "/"

TYPES = ["Graytide", "Ratline", "Drifter", "Bulwark", "Harrower"]

# Vivid saturated body albedo (linear). lum = 0.2126R+0.7152G+0.0722B.
TYPE_BODY = {
    "Graytide": (1.00, 0.26, 0.18),   # crimson   lum~0.41 sat~0.82
    "Ratline":  (1.00, 0.60, 0.12),   # amber     lum~0.65 sat~0.88
    "Drifter":  (0.14, 0.82, 0.92),   # teal      lum~0.68 sat~0.85
    "Bulwark":  (0.95, 0.42, 0.13),   # rust-orng lum~0.51 sat~0.86
    "Harrower": (0.66, 0.85, 0.14),   # ylw-grn   lum~0.76 sat~0.84
}
# HDR emissive for ACCENT_EMISSIVE (re-hued per type; >1.0 -> bloom).
TYPE_GLOW = {
    "Graytide": (2.00, 0.35, 0.25),
    "Ratline":  (2.20, 1.20, 0.20),
    "Drifter":  (0.30, 1.70, 2.00),
    "Bulwark":  (2.10, 0.85, 0.22),
    "Harrower": (1.60, 2.00, 0.30),
}
ROUGH_BODY = 0.62
ROUGH_GLOW = 0.40
EM_STR = 1.5


def L(m):
    unreal.log("[ENEMYPOP2] " + str(m))


def sset(obj, prop, val):
    try:
        obj.set_editor_property(prop, val)
        return True
    except Exception:
        return False


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def sat(c):
    mx = max(c)
    return (mx - min(c)) / mx if mx > 0 else 0.0


def lc3(c):
    return unreal.LinearColor(c[0], c[1], c[2], 1.0)


def connect_to_prop(mat, expr, prop_name, out_candidates):
    """Proven 5.8 shape (import_fleet_assets.connect_to_prop):
    connect_material_property(from_expr, from_output_name, MaterialProperty)."""
    mel = unreal.MaterialEditingLibrary
    prop = None
    try:
        prop = getattr(unreal.MaterialProperty, prop_name)
    except Exception:
        pass
    if prop is None:
        return False, "no-prop"
    outs = []
    try:
        outs = list(mel.get_material_expression_output_names(expr))
    except Exception:
        pass
    for o in list(outs) + [c for c in out_candidates if c not in outs]:
        try:
            if mel.connect_material_property(expr, o, prop):
                return True, o
        except Exception:
            continue
    return False, "connect-failed(outs=%s)" % (outs,)


def build_flat_material(mat_name, base, rough, emissive=None, em_str=0.0):
    """Create M_<mat_name> under DEST with color baked into the graph.
    Existing asset deleted + rebuilt (import_fleet run-2 lesson: an 'existing'
    early-return keeps a stale unconnected grey material)."""
    mat_path = "%s/%s" % (DEST, mat_name)
    if unreal.EditorAssetLibrary.does_asset_exist(mat_path):
        try:
            unreal.EditorAssetLibrary.delete_asset(mat_path)
        except Exception:
            pass
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    try:
        mat = tools.create_asset(mat_name, DEST, unreal.Material,
                                 unreal.MaterialFactoryNew())
    except Exception as e:
        return None, ["create-fail:%r" % (e,)]
    if mat is None:
        return None, ["create-failed"]
    mel = unreal.MaterialEditingLibrary
    note = []
    # BaseColor (VectorParameter, dual default-property set; verify reads back)
    try:
        bp = mel.create_material_expression(mat,
                                            unreal.MaterialExpressionVectorParameter,
                                            -300, 0)
        sset(bp, "parameter_name", "BaseColor")
        ok_dc = sset(bp, "default_color", lc3(base))
        ok_dv = sset(bp, "default_value", lc3(base))
        ok, how = connect_to_prop(mat, bp, "MP_BASE_COLOR",
                                  ("RGB", "Color", "Out"))
        note.append("base:%s(%s,dc=%s,dv=%s)"
                    % ("ok" if ok else "FAIL", how, ok_dc, ok_dv))
    except Exception as e:
        note.append("base-fail:%r" % (e,))
    # Roughness
    try:
        mrp = mel.create_material_expression(mat,
                                             unreal.MaterialExpressionScalarParameter,
                                             -300, 220)
        sset(mrp, "parameter_name", "Roughness")
        sset(mrp, "default_value", rough)
        ok, how = connect_to_prop(mat, mrp, "MP_ROUGHNESS",
                                  ("RGB", "Out", "Value"))
        note.append("rough:%s(%s)" % ("ok" if ok else "FAIL", how))
    except Exception as e:
        note.append("rough-fail:%r" % (e,))
    # Metallic = 0 (dielectric carapace)
    try:
        mmp = mel.create_material_expression(mat,
                                             unreal.MaterialExpressionScalarParameter,
                                             -300, 440)
        sset(mmp, "parameter_name", "Metallic")
        sset(mmp, "default_value", 0.0)
        ok, how = connect_to_prop(mat, mmp, "MP_METALLIC",
                                  ("RGB", "Out", "Value"))
        note.append("metal:%s(%s)" % ("ok" if ok else "FAIL", how))
    except Exception as e:
        note.append("metal-fail:%r" % (e,))
    # Emissive (HDR glow)
    if emissive is not None:
        try:
            ec = mel.create_material_expression(mat,
                                                unreal.MaterialExpressionVectorParameter,
                                                -300, -220)
            sset(ec, "parameter_name", "EmissiveColor")
            sset(ec, "default_color", lc3(emissive))
            sset(ec, "default_value", lc3(emissive))
            ok, how = connect_to_prop(mat, ec, "MP_EMISSIVE_COLOR",
                                      ("RGB", "Color", "Out"))
            note.append("emis:%s(%s)" % ("ok" if ok else "FAIL", how))
        except Exception as e:
            note.append("emis-fail:%r" % (e,))
        try:
            es = mel.create_material_expression(mat,
                                                unreal.MaterialExpressionScalarParameter,
                                                -300, -440)
            sset(es, "parameter_name", "EmissiveStrength")
            sset(es, "default_value", em_str)
            ok, how = connect_to_prop(mat, es, "MP_EMISSIVE_STRENGTH",
                                      ("RGB", "Out", "Value"))
            note.append("emstr:%s(%s)" % ("ok" if ok else "FAIL", how))
        except Exception as e:
            note.append("emstr-fail:%r" % (e,))
    # Recompile + save
    for fn in ("recompile_material_attributes", "recompile_material",
               "force_recompile_material"):
        f2 = getattr(mel, fn, None)
        if f2:
            try:
                f2(mat)
                break
            except Exception:
                continue
    try:
        unreal.EditorAssetLibrary.save_asset(mat_path)
        note.append("saved")
    except Exception as e:
        note.append("save-fail:%r" % (e,))
    return mat, note


def slot_rows(mesh):
    rows = []
    try:
        slots = mesh.get_editor_property("static_materials")
    except Exception:
        return ["static_materials-unreadable"]
    for i, s in enumerate(slots):
        try:
            mi = s.get_editor_property("material_interface")
            nm = mi.get_name() if mi else "<none>"
        except Exception:
            nm = "<unreadable>"
        rows.append({"i": i, "mat": str(nm)})
    return rows


def part_of(name):
    """Map a slot material NAME to its part role. Works for prior cross-type
    swaps too (all names end in the part suffix). Order matters: check the
    longer/more-specific suffixes first."""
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


def reassign_mesh(mesh, mesh_path, t, body_mat, glow_mat):
    """Proven persistence shape: material_interface writeback + array writeback
    + set_material belt-and-braces + modify() + forced save."""
    rows_out = []
    assigned = 0
    try:
        slots = mesh.get_editor_property("static_materials")
    except Exception as e:
        return {"error": "static_materials-unreadable:%r" % (e,)}
    resolved = []
    for i, s in enumerate(slots):
        try:
            mi = s.get_editor_property("material_interface")
            nm = str(mi.get_name()) if mi else "<none>"
        except Exception:
            nm = "<unreadable>"
        role = part_of(nm)
        target = None
        if role == "body":
            target = body_mat
        elif role == "glow":
            target = glow_mat
        if target is not None:
            try:
                s.set_editor_property("material_interface", target)
                rows_out.append({"i": i, "was": nm, "now": target.get_name(),
                                 "role": role})
                resolved.append(target)
                assigned += 1
            except Exception as e:
                rows_out.append({"i": i, "was": nm, "err": "iface-fail:%r" % (e,)})
                resolved.append(None)
        else:
            rows_out.append({"i": i, "was": nm, "role": role, "kept": True})
            resolved.append(None)
    try:
        mesh.set_editor_property("static_materials", slots)
    except Exception as e:
        rows_out.append({"err": "writeback-fail:%r" % (e,)})
    for i, target in enumerate(resolved):
        if target is None:
            continue
        try:
            mesh.set_material(i, target)
        except Exception:
            pass
    try:
        mesh.modify()
    except Exception:
        pass
    saved = None
    try:
        saved = unreal.EditorAssetLibrary.save_asset(mesh_path,
                                                     only_if_is_dirty=False)
    except Exception as e:
        rows_out.append({"err": "save-fail:%r" % (e,)})
    return {"slots": rows_out, "assigned": assigned, "saved": str(saved)}


def probe_mics(report):
    """Record the CURRENT on-disk DiffuseColor/EmissiveColor of all 24 BESTIARY
    MICs (getter returns real values — unlike the buggy setter's return)."""
    mics = []
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        assets = ar.get_assets_by_path("/Game/Enemies/BESTIARY", recursive=False)
        for a in assets:
            name = str(a.asset_name)
            if "BESTIARY" not in name.upper():
                continue
            try:
                cls = str(a.asset_class_path.asset_name)
            except Exception:
                continue
            if "MaterialInstance" not in cls:
                continue
            try:
                mat = a.get_asset()
                if mat is None:
                    continue
                mel = unreal.MaterialEditingLibrary
                d = mel.get_material_instance_vector_parameter_value(mat, "DiffuseColor")
                e = mel.get_material_instance_vector_parameter_value(mat, "EmissiveColor")
                mics.append({"name": name,
                             "diffuse": [round(d.r, 4), round(d.g, 4), round(d.b, 4)],
                             "emissive": [round(e.r, 4), round(e.g, 4), round(e.b, 4)]})
            except Exception as ex:
                mics.append({"name": name, "err": repr(ex)[:120]})
    except Exception as e:
        report["mic_probe_error"] = repr(e)[:200]
    report["mics_before"] = mics
    L("MIC probe: %d mics" % len(mics))


def main():
    report = {"status": "FAIL", "materials": {}, "meshes": {}, "errors": []}
    try:
        # ---- Phase 0: BEFORE state (evidence for the report) ----
        for t in TYPES:
            mp = "%sBESTIARY_%s.BESTIARY_%s" % (B, t, t)
            mesh = unreal.EditorAssetLibrary.load_asset(mp)
            report["meshes"][t] = {"path": mp,
                                   "before": slot_rows(mesh) if mesh else "load-fail"}
        probe_mics(report)

        # ---- Phase 1: build 10 vivid materials ----
        body_mats = {}
        glow_mats = {}
        for t in TYPES:
            base = TYPE_BODY[t]
            glow = TYPE_GLOW[t]
            dark = tuple(g * 0.30 for g in glow)
            bm, bnote = build_flat_material("M_ENEMY_%s_Body" % t, base,
                                            ROUGH_BODY)
            gm, gnote = build_flat_material("M_ENEMY_%s_Glow" % t, dark,
                                            ROUGH_GLOW, emissive=glow,
                                            em_str=EM_STR)
            body_mats[t] = bm
            glow_mats[t] = gm
            rb = None
            if bm is not None:
                try:
                    c = unreal.MaterialEditingLibrary.get_material_default_vector_parameter_value(
                        bm, "BaseColor")
                    rb = [round(c.r, 3), round(c.g, 3), round(c.b, 3)]
                except Exception:
                    pass
            report["materials"]["M_ENEMY_%s_Body" % t] = {
                "base": list(base), "lum": round(lum(base), 3),
                "sat": round(sat(base), 3), "notes": bnote, "readback": rb}
            report["materials"]["M_ENEMY_%s_Glow" % t] = {
                "emissive": list(glow), "notes": gnote}
            if bm is None or gm is None:
                report["errors"].append("mat-create-fail:%s" % t)

        # ---- Phase 2: reassign mesh slots ----
        ok_meshes = 0
        for t in TYPES:
            mp = "%sBESTIARY_%s.BESTIARY_%s" % (B, t, t)
            mesh = unreal.EditorAssetLibrary.load_asset(mp)
            if mesh is None or body_mats.get(t) is None or glow_mats.get(t) is None:
                report["meshes"].setdefault(t, {})["error"] = "mesh-or-mat-missing"
                continue
            res = reassign_mesh(mesh, mp, t, body_mats[t], glow_mats[t])
            res["after"] = slot_rows(mesh)
            report["meshes"][t].update(res)
            if res.get("assigned", 0) > 0 and res.get("saved") == "True":
                ok_meshes += 1
            L("%s: assigned=%s saved=%s" % (t, res.get("assigned"), res.get("saved")))

        # ---- Phase 3: same-session readback (best effort; verify script is
        # the authoritative fresh-process proof) ----
        for t in TYPES:
            report["meshes"].setdefault(t, {})["same_session_after"] = None
        report["ok_meshes"] = ok_meshes
        report["status"] = "OK" if (ok_meshes == 5 and not report["errors"]
                                    and len(report["materials"]) == 10) else "PARTIAL"
    except Exception as e:
        report["errors"].append(repr(e))
        L("FAIL: %r" % (e,))
        unreal.log(traceback.format_exc())
    try:
        os.makedirs(os.path.dirname(REPORT), exist_ok=True)
        with open(REPORT, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
        L("report %s" % REPORT)
    except Exception:
        L("report write failed")
    L("ENEMYPOP2_DONE status=%s" % report["status"])


main()