import subprocess, sys, os
from pathlib import Path

REPO = Path(r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter")
BUILD = r"D:\Unreal_Engine\UE_5.8\Engine\Build\BatchFiles\Build.bat"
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
