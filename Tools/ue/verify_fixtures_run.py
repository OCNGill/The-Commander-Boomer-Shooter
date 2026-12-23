import re, subprocess
from pathlib import Path

REPO = Path(r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter")
UE = r"D:\Unreal_Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
LOG = REPO / "CommandCenter" / "outputs" / "nightshift" / "verify_fixtures.log"
cmd = [UE, str(REPO / "TheCommander.uproject"), "-ExecutePythonScript=" +
       str(REPO / "Tools" / "python" / "verify_fixtures.py").replace("\\", "/"),
       "-unattended", "-nop4", "-nosplash", "-CommanderLevelFixEditor"]
print("[VERIFY] " + " ".join(cmd))
with open(LOG, "w", encoding="utf-8", errors="replace") as fh:
    p = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(REPO))
print("[VERIFY] rc=%d" % p.returncode)

# Authoritative evidence: the subsystem applies on a deferred tick AFTER the
# Python script returns (the script blocks the main thread, so the world
# cannot tick during it). Assert on the engine log, not the JSON snapshot.
engine_log = (REPO / "Saved" / "Logs" / "TheCommander.log").read_text(
    encoding="utf-8", errors="replace")
tail = engine_log[engine_log.rfind("CommanderLevelFix module started"):]
parts = re.findall(r"Practical fixture part added: (\S+)", tail)
lights = re.findall(r"Practical light added: (\S+)", tail)
applied = re.search(r"Level fixes applied: (\d+) changes", tail)
print("[VERIFY] fixture parts (%d): %s" % (len(parts), parts))
print("[VERIFY] practical lights (%d): %s" % (len(lights), lights))
print("[VERIFY] applied summary:", applied.group(0) if applied else "MISSING")
ok = len(parts) == 10 and len(lights) == 5 and bool(applied)
print("[VERIFY] " + ("PASS" if ok else "FAIL"))
