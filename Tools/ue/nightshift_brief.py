#!/usr/bin/env python3
"""Nightshift Tier-2 round brief - The Commander Boomer Shooter. ZERO TOKENS.

MANUAL-FIRE ONLY (Commander order 2026-12-13: NO auto-fire. The Commander
says go, a session executes). Prints everything a fixing session needs to run
ONE fixed-order job: latest round report, the self-notes board, skip-log tail,
and the exact build/verify path on MAIN. Deterministic: no model calls.
"""
import datetime
from pathlib import Path

REPO = Path(r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter")
OUT = REPO / "CommandCenter" / "outputs" / "nightshift"


def main():
    reports = sorted(OUT.glob("round_*_report.md"))
    print("=" * 72)
    print("NIGHTSHIFT ROUND BRIEF - The Commander Boomer Shooter")
    print(f"Generated: {datetime.datetime.now().isoformat()} (zero-token, deterministic)")
    print("Fixed order: 1 BUGS -> 2 LOOKS -> 3 CONTENT -> 4 FUN -> 5 PLAYTHROUGH")
    print("ONE job per round. NOTES.md is the harshest review - read it first.")
    print("=" * 72)
    if reports:
        last = reports[-1]
        print(f"\n### LATEST REPORT: {last.name}\n")
        print(last.read_text(encoding="utf-8"))
    else:
        print("\n(no round reports yet)")
    notes = OUT / "NOTES.md"
    if notes.exists():
        print("\n### SELF-NOTES (board + harshest review)\n")
        print(notes.read_text(encoding="utf-8"))
    skiplog = OUT / "skip.log"
    if skiplog.exists():
        tail = skiplog.read_text(encoding="utf-8").splitlines()[-5:]
        print("\n### SKIP LOG (last 5)\n" + "\n".join(tail))
    print("\n### BUILD/VERIFY PATH (MAIN, in order)")
    print("ssh GillsystemsMain@10.0.0.164")
    print('  C:\\Users\\steph\\compile_loop.bat            -> COMPILE_OK / COMPILE_FAIL')
    print('  Tools\\ue\\package_and_smoke_win64.bat         -> PKG_OK (exe: %TEMP%\\TheCommander_Pkg\\Win64\\TheCommander\\Binaries\\Win64\\TheCommanderGame.exe)')
    print('  C:\\Users\\steph\\smoke_loop.bat               -> 75s combat-chain smoke')
    print("Then on laptop: python Tools\\ue\\nightshift_run.py   (round evidence + screenshots)")
    print("\n### COMMIT RULES")
    print("- Verse line in every commit (ESV + one-sentence why) - standing order.")
    print("- CHANGELOG.md entry for gameplay-visible changes.")
    print("- Lane board + TEMPORAL_CHECK.md updated at milestone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
