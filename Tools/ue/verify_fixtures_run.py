import re, subprocess
from pathlib import Path

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue_paths import editor_cmd
REPO = Path(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
UE = os.environ.get("UE_EDITOR") or editor_cmd()
assert UE, "[FATAL] no Unreal Editor found (probed UE_5.9->5.8, F:/D:/C:) - set UE_EDITOR"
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
# The hook fires once per world (Untitled startup world + M_Blockout01), so
# assert on UNIQUE names and the LAST applied summary, not raw counts.
uniq_parts = sorted(set(parts))
uniq_lights = sorted(set(lights))
print("[VERIFY] unique fixture parts (%d): %s" % (len(uniq_parts), uniq_parts))
print("[VERIFY] unique practical lights (%d): %s" % (len(uniq_lights), uniq_lights))
applied_list = re.findall(r"Level fixes applied: (\d+) changes", tail)
print("[VERIFY] applied summaries:", applied_list)
ok = len(uniq_parts) == 10 and len(uniq_lights) == 5 and bool(applied_list) \
    and int(applied_list[-1]) >= 21
print("[VERIFY] " + ("PASS" if ok else "FAIL"))
