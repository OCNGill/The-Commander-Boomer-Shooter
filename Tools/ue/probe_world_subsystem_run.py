import subprocess
from pathlib import Path

REPO = Path(r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter")
UE = r"D:\Unreal_Engine\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
cmd = [UE, str(REPO / "TheCommander.uproject"), "-ExecutePythonScript=" +
       str(REPO / "Tools" / "python" / "probe_world_subsystem.py").replace("\\", "/"),
       "-unattended", "-nop4", "-nosplash"]
with open(REPO / "CommandCenter" / "outputs" / "nightshift" / "probe_world_subsystem.log", "w") as fh:
    p = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(REPO))
print("rc=%d" % p.returncode)
