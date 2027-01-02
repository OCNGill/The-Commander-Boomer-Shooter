import subprocess
from pathlib import Path

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue_paths import editor_cmd
REPO = Path(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
UE = os.environ.get("UE_EDITOR") or editor_cmd()
assert UE, "[FATAL] no Unreal Editor found (probed UE_5.9->5.8, F:/D:/C:) - set UE_EDITOR"
cmd = [UE, str(REPO / "TheCommander.uproject"), "-ExecutePythonScript=" +
       str(REPO / "Tools" / "python" / "probe_world_subsystem.py").replace("\\", "/"),
       "-unattended", "-nop4", "-nosplash"]
with open(REPO / "CommandCenter" / "outputs" / "nightshift" / "probe_world_subsystem.log", "w") as fh:
    p = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(REPO))
print("rc=%d" % p.returncode)
