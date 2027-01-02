r"""Version-agnostic Unreal Engine resolution for The Commander toolchain.

Probe order (first match wins), each verified by a real marker file:
  1. $UE_ROOT                (explicit override; wins over everything)
  2. F:\Unreal_engine\UE_5.9   (Main - current engine node)
  3. F:\Unreal_engine\UE_5.8   (Main - legacy)
  4. D:\Unreal_Engine\UE_5.9   (laptop - if the engine is ever restored)
  5. D:\Unreal_Engine\UE_5.8   (laptop - legacy)
  6. C:\Unreal_engine\UE_5.9 / UE_5.8

Engine-version policy (2027-01-02): UE 5.9 is the forward lane (installed on
Main 2026-12-30, promoted build 5.9.0 changelist 61469031). Official upscaler
plugin coverage as of that date: FSR <= 5.8 only (AMD v4.1.2, Nov 2026);
DLSS 4.5 = 5.5-5.8 retail + 5.9-preview beta only; XeSS v3.2.2 changelog
advertises UE 5.9 asset support but published compiled trees stopped at 5.7
at release time - re-verify before relying on it. The project ships on engine
TSR (r.AntiAliasingMethod=2, engine built-in) when no upscaler plugin tree is
present, so a 5.9 package works with FSR/DLSS/XeSS all disabled in the uproject.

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


def _marker(root, kind):
    if kind == "build":
        return os.path.join(root, "Engine", "Build", "BatchFiles", "Build.bat")
    return os.path.join(root, "Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe")


def resolve_root(kind="editor"):
    """Return the first existing engine root, or None."""
    env = os.environ.get("UE_ROOT")
    if env and os.path.exists(_marker(env, kind)):
        return env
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
    print("root(editor):", resolve_root("editor"))
    print("root(build): ", resolve_root("build"))
    print("editor_cmd:  ", editor_cmd())
    print("version:     ", engine_version())
