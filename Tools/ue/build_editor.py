import subprocess, sys, os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue_paths import build_bat
REPO = Path(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BUILD = os.environ.get("UE_BUILD_BAT") or build_bat()
assert BUILD, "[FATAL] no UE Build.bat found (probed UE_5.9->5.8) - set UE_BUILD_BAT or UE_ROOT"
LOG = REPO / "CommandCenter" / "outputs" / "nightshift" / "build_editor_fixtures.log"
LOG.parent.mkdir(parents=True, exist_ok=True)

cmd = [BUILD, "TheCommanderGameEditor", "Win64", "Development",
       "-Project=" + str(REPO / "TheCommander.uproject"), "-WaitMutex"]
print("[BUILD] " + " ".join(cmd))
with open(LOG, "w", encoding="utf-8", errors="replace") as fh:
    p = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(REPO))
print("[BUILD] rc=%d log=%s" % (p.returncode, LOG))
tail = LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-25:]
print("\n".join(tail))
sys.exit(0 if p.returncode == 0 else 1)
