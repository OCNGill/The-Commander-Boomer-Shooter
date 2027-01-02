r"""Version-agnostic Unreal Engine resolution for The Commander toolchain.

Probe order (first match wins), each verified by a real marker file:
  1. $UE_ROOT                (explicit override; wins over everything)
  2. THIS repo's .uproject EngineAssociation (e.g. "5.8" -> UE_5.8 root if
     present) — the project's own association decides its engine, so the
     live 5.8 repo never silently packages against 5.9 and the 5.9 test
     copy never falls back to 5.8. Auto-discovered from the repo root;
     callers need no changes.
  3. F:\\Unreal_engine\\UE_5.9   (Main - current engine node)
  4. F:\\Unreal_engine\\UE_5.8   (Main - legacy)
  5. D:\\Unreal_Engine\\UE_5.9   (laptop - if the engine is ever restored)
  6. D:\\Unreal_Engine\\UE_5.8   (laptop - legacy)
  7. C:\\Unreal_engine\\UE_5.9 / UE_5.8

Engine-version policy (2027-01-02): UE 5.9 is the forward lane (installed on
Main 2026-12-30, promoted build 5.9.0 changelist 61469031). Official upscaler
plugin coverage as of that date: FSR <= 5.8 only (AMD v4.1.2, Nov 2026);
DLSS 4.5 = 5.5-5.8 retail + 5.9-preview beta only; XeSS v3.2.2 changelog
advertises UE 5.9 asset support but published compiled trees stopped at 5.7
at release time - re-verify before relying on it. The project ships on engine
TSR (r.AntiAliasingMethod=2, engine built-in) when no upscaler plugin tree is
present, so a 5.9 package works with FSR/DLSS/XeSS all disabled in the uproject.
5.9 migration status: see CommandCenter/outputs/nightshift/UE59_MIGRATION_PROOF_2027-01-02.md
(windowed RHI boot needs VRAM headroom; -RenderOffScreen is the bridged lane).

Every script in Tools/ should resolve engines through here so a version bump
or node move never requires editing N scripts again.
"""

import json
import os

_CANDIDATES = (
    r"F:\Unreal_engine\UE_5.9",
    r"F:\Unreal_engine\UE_5.8",
    r"D:\Unreal_Engine\UE_5.9",
    r"D:\Unreal_Engine\UE_5.8",
    r"C:\Unreal_engine\UE_5.9",
    r"C:\Unreal_engine\UE_5.8",
)

_ENGINE_DRIVES = (r"F:\Unreal_engine", r"D:\Unreal_Engine", r"C:\Unreal_engine")


def _marker(root, kind):
    if kind == "build":
        return os.path.join(root, "Engine", "Build", "BatchFiles", "Build.bat")
    return os.path.join(root, "Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe")


def _auto_uproject():
    """The .uproject at this repo's root (Tools/ue/ue_paths.py -> repo root)."""
    try:
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for f in os.listdir(repo):
            if f.endswith(".uproject"):
                return os.path.join(repo, f)
    except Exception:
        pass
    return None


def _association_root(assoc, kind):
    """Map an EngineAssociation string (e.g. '5.8') to a candidate root."""
    if not assoc or not assoc.replace(".", "").isdigit():
        return None  # GUIDs, 'UE5', source-build tags: not a version tag
    # Engine dirs on every fleet node are named with the DOT (UE_5.8, UE_5.9).
    # The underscore form ("UE_5_8") never existed on disk — building it alone
    # silently voided the whole association layer and fell through to the
    # 5.9-first candidate scan (2027-01-02 root cause). Dot first, underscore
    # kept only as a fallback for hypothetical renamed installs.
    for tag in ("UE_" + assoc, "UE_" + assoc.replace(".", "_")):
        for drive in _ENGINE_DRIVES:
            root = os.path.join(drive, tag)
            if os.path.exists(_marker(root, kind)):
                return root
    return None


def resolve_root(kind="editor", uproject=None):
    """Return the first existing engine root, or None."""
    env = os.environ.get("UE_ROOT")
    if env and os.path.exists(_marker(env, kind)):
        return env
    if uproject is None:
        uproject = _auto_uproject()
    if uproject:
        try:
            with open(uproject, encoding="utf-8") as fh:
                d = json.load(fh)
            root = _association_root(d.get("EngineAssociation", ""), kind)
            if root:
                return root
        except Exception:
            pass
    for root in _CANDIDATES:
        if os.path.exists(_marker(root, kind)):
            return root
    return None


def editor_cmd():
    root = resolve_root("editor")
    if not root:
        return None
    return os.path.join(root, "Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe")


def editor_gui():
    root = resolve_root("editor")
    if not root:
        return None
    return os.path.join(root, "Engine", "Binaries", "Win64", "UnrealEditor.exe")


def build_bat():
    root = resolve_root("build")
    if not root:
        return None
    return os.path.join(root, "Engine", "Build", "BatchFiles", "Build.bat")


def engine_version(root=None):
    """(major, minor, patch) from Engine/Build/Build.version, or None."""
    root = root or resolve_root("editor")
    if not root:
        return None
    try:
        with open(os.path.join(root, "Engine", "Build", "Build.version"),
                  encoding="utf-8") as fh:
            d = json.load(fh)
        return (d.get("MajorVersion"), d.get("MinorVersion"), d.get("PatchVersion"))
    except Exception:
        return None


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2 and sys.argv[1] == "root":
        # Single-line mode for batch-script consumers:
        #   python ue_paths.py root [editor|build]  -> prints root (empty if none)
        kind = sys.argv[2] if len(sys.argv) >= 3 else "editor"
        print(resolve_root(kind) or "")
        sys.exit(0)
    print("root(editor):", resolve_root("editor"))
    print("root(build): ", resolve_root("build"))
    print("editor_cmd:  ", editor_cmd())
    print("version:     ", engine_version())
