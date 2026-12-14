#!/usr/bin/env python3
"""Nightshift lane driver - The Commander Boomer Shooter. DETERMINISTIC, ZERO TOKENS.

One round = guards -> bot playtest on MAIN -> log retrieval -> marker parse ->
round report -> NOTES.md + LEDGER.md append. This script never edits game code;
it produces EVIDENCE. Fixes happen in a session (or an agent lane) that reads
the reports, one fixed-order job per round: bugs -> looks -> content -> fun ->
playthrough.

Guards (never fight the Commander for MAIN):
  1. fleet_node_status.json: Main status=off -> skip.
  2. Game launchers on MAIN (Steam/Epic/EA/Battle.net/Riot) -> skip, he is gaming.
  3. TheCommanderGame.exe already running -> skip (previous round still alive).

Exit codes: 0 = round completed or skipped clean; 2 = infra fault.
"""
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(r"C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter")
OUT = REPO / "CommandCenter" / "outputs" / "nightshift"
NOTES = OUT / "NOTES.md"
LEDGER = REPO / "CommandCenter" / "outputs" / "LEDGER.md"
NODES = Path(os.environ.get("LOCALAPPDATA", ".")) / "hermes" / "fleet_node_status.json"
MAIN = "GillsystemsMain@10.0.0.164"
MAIN_REPO = r"C:\Users\steph\source\repos\OCNGill\The_Commander_Boomer_Shooter"
MAIN_BOT_PS1 = MAIN_REPO + r"\Tools\ue\bot_playtest.ps1"
MAIN_BOT_LOG = r"C:/Users/steph/AppData/Local/Temp/TheCommander_Pkg/_bot_run.log"
MAIN_RETRIEVE_PS1 = MAIN_REPO + r"\Tools\ue\retrieve_shots.ps1"
MAIN_RETRIEVE_PS1_SCP = "C:/Users/steph/source/repos/OCNGill/The_Commander_Boomer_Shooter/Tools/ue/retrieve_shots.ps1"
BOT_SECONDS = 90
LAUNCHERS = ["Steam.exe", "Upc.exe", "EpicGamesLauncher.exe", "EADesktop.exe",
             "Battle.net.exe", "RiotClientServices.exe", "TheCommanderGame.exe"]


def ssh(cmd, timeout=120):
    p = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", MAIN, f'cmd /c "{cmd}"'],
        capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b"").decode(errors="replace"), (p.stderr or b"").decode(errors="replace")


def main_off():
    """True when the node board says MAIN is OFF."""
    try:
        data = json.loads(NODES.read_text(encoding="utf-8"))
    except Exception:
        return False  # board missing/unreadable -> default ON (doctrine)

    def walk(obj):
        if isinstance(obj, dict):
            keys = {k.lower() for k in obj.keys()}
            if ("main" in keys or any("164" in str(k) for k in obj.keys())) and "status" in keys:
                return str(obj.get("status", "")).lower() == "off"
            return any(walk(v) for v in obj.values())
        if isinstance(obj, list):
            return any(walk(v) for v in obj)
        return False

    return walk(data)


def gaming_on_main():
    """True when a game launcher (or a previous game instance) is running on MAIN."""
    rc, out, _ = ssh("tasklist", timeout=60)
    if rc != 0:
        return None  # unknown -> treat as busy (safe)
    low = out.lower()
    return [l for l in LAUNCHERS if l.lower() in low]


def round_number():
    existing = sorted(OUT.glob("round_*_report.md"))
    if not existing:
        return 1
    last = existing[-1].name  # round_007_report.md
    m = re.search(r"round_(\d+)_", last)
    return int(m.group(1)) + 1 if m else len(existing) + 1


def parse_log(text):
    ev = {}
    m = re.search(r"BOT SUMMARY: elapsed=([\d.]+) shots=(\d+) hits=(\d+) kills=(\d+) wave=(-?\d+) health=(-?\d+) won=(\d) lost=(\d)", text)
    if m:
        ev.update(dict(elapsed=float(m.group(1)), shots=int(m.group(2)), hits=int(m.group(3)),
                       kills=int(m.group(4)), wave=int(m.group(5)), health=float(m.group(6)),
                       won=int(m.group(7)), lost=int(m.group(8))))
    ev["waves_spawned"] = re.findall(r"Wave (\d+): spawned (\d+) enemies", text)
    ev["enemy_attacks"] = len(re.findall(r"Enemy attack", text))
    ev["enemy_deaths"] = len(re.findall(r"Enemy death", text))
    ev["player_death"] = "PLAYER DOWN" in text or "DIED" in text
    ev["fsr"] = bool(re.search(r"FSR", text))
    ev["errors"] = len(re.findall(r"Error:", text))
    ev["bot_heartbeats"] = len(re.findall(r"BOT: elapsed", text))
    ev["bot_shot_markers"] = len(re.findall(r"BOT SHOT:", text))
    return ev


def verdict(ev):
    shots = ev.get("shots", 0)
    hits = ev.get("hits", 0)
    kills = ev.get("kills", 0)
    if shots == 0:
        return "BOT NEVER FIRED - no live target or aim code broken; TOP BUG"
    if hits == 0:
        return "FIRE-HIT LINK BROKEN - shots land nowhere; trace channel/aim; TOP BUG"
    if kills == 0:
        return "HITS LAND BUT NO KILLS - damage/health mismatch; TOP BUG"
    if ev.get("won"):
        return f"FIRE->KILL PROVEN, ALL WAVES CLEARED (WIN) - kills={kills}"
    if ev.get("lost") or ev.get("player_death"):
        return f"FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave {ev.get('wave')}, {ev.get('elapsed')}s survived"
    return f"FIRE->KILL PROVEN - kills={kills}, run ended without win/lose (elapsed {ev.get('elapsed')}s)"


def retrieve_shots(nnn):
    """Pull fresh in-engine screenshots (HighResShot PNGs) from MAIN into
    round_NNN_shots/. Deterministic: ship the scanner, list PNGs newer than
    the run window, scp them back. Returns count pulled (0 = none found,
    -1 = scanner missing locally; markers vs pulled is the diagnosis)."""
    ps1_local = REPO / "Tools" / "ue" / "retrieve_shots.ps1"
    if not ps1_local.exists():
        return -1
    p = subprocess.run(["scp", "-o", "BatchMode=yes", str(ps1_local), f"{MAIN}:{MAIN_RETRIEVE_PS1_SCP}"],
                       capture_output=True, timeout=60)
    if p.returncode != 0:
        return -1
    rc, out, err = ssh(
        f'powershell -ExecutionPolicy Bypass -File "{MAIN_RETRIEVE_PS1}" -SinceMinutes 10', timeout=120)
    if rc != 0:
        return -1
    paths = [l.strip() for l in out.splitlines() if l.strip().lower().endswith(".png")]
    if not paths:
        return 0
    dest = OUT / f"round_{nnn:03d}_shots"
    dest.mkdir(parents=True, exist_ok=True)
    pulled = 0
    for i, rp in enumerate(paths, 1):
        local = dest / f"shot_{i:02d}.png"
        r = subprocess.run(["scp", "-o", "BatchMode=yes", f"{MAIN}:{rp.replace(chr(92), '/')}", str(local)],
                           capture_output=True, timeout=60)
        if r.returncode == 0 and local.exists():
            pulled += 1
    return pulled


def write_report(nnn, ev, raw_path):
    now = datetime.datetime.now()
    v = verdict(ev)
    lines = [
        f"# NIGHTSHIFT ROUND {nnn:03d} REPORT",
        "",
        f"- When: {now.isoformat()}",
        f"- Raw log: `{raw_path}`",
        f"- Bot seconds configured: {BOT_SECONDS}",
        "",
        "## Evidence",
        "",
        "| Marker | Value |",
        "|---|---|",
        f"| Elapsed | {ev.get('elapsed', '?')}s |",
        f"| Shots fired | {ev.get('shots', '?')} |",
        f"| Hits landed | {ev.get('hits', '?')} |",
        f"| Kills | {ev.get('kills', '?')} |",
        f"| Wave reached | {ev.get('wave', '?')} |",
        f"| Waves spawned | {ev.get('waves_spawned', '?')} |",
        f"| Enemy attacks on player | {ev.get('enemy_attacks', '?')} |",
        f"| Enemy deaths | {ev.get('enemy_deaths', '?')} |",
        f"| Player health at end | {ev.get('health', '?')} |",
        f"| Player death | {ev.get('player_death', '?')} |",
        f"| Won / Lost | {ev.get('won', '?')} / {ev.get('lost', '?')} |",
        f"| FSR engaged | {ev.get('fsr', '?')} |",
        f"| Log errors | {ev.get('errors', '?')} |",
        f"| Bot heartbeats | {ev.get('bot_heartbeats', '?')} |",
        f"| BOT SHOT markers | {ev.get('bot_shot_markers', '?')} |",
        f"| Screenshots pulled | {ev.get('shots_retrieved', '?')} |",
        "",
        "## Verdict",
        "",
        f"**{v}**",
        "",
        "## Next job (fixed order: bugs -> looks -> content -> fun -> playthrough)",
        "",
    ]
    if "TOP BUG" in v:
        lines.append(f"- BUGS: {v}")
    else:
        lines.append("- BUGS: none proven this round; look at looks/content per the board.")
    lines.append("- (The fixing session/appender reads NOTES.md first, then this report.)")
    report = OUT / f"round_{nnn:03d}_report.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    return report, v, now


def append_notes_and_ledger(nnn, ev, report, v, now):
    row = (f"| {nnn:03d} | {now.strftime('%Y-%m-%d %H:%M')} | shots={ev.get('shots','?')} "
           f"hits={ev.get('hits','?')} kills={ev.get('kills','?')} wave={ev.get('wave','?')} | {v} |\n")
    with NOTES.open("a", encoding="utf-8") as f:
        f.write(row)
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(f"NIGHT-{nnn:03d} | nightshift | {report.relative_to(REPO).as_posix()} | {v} | {now.isoformat()}\n")


def skip(reason):
    """Record a skipped round silently - stdout stays empty so a no_agent cron
    delivers nothing while the Commander games. skip.log keeps observability."""
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "skip.log").open("a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat()} SKIP {reason}\n")
    return 0


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not NOTES.exists():
        NOTES.write_text("# NIGHTSHIFT NOTES\n", encoding="utf-8")

    # --- Guard 1: node board
    if main_off():
        return skip("MAIN marked OFF on fleet_node_status.json")

    # --- Guard 2/3: Commander gaming or previous round alive
    busy = gaming_on_main()
    if busy is None:
        # SSH/tasklist unreadable = the lane is dead; that MUST notify (never
        # let a job fail silently - rebuild doctrine).
        print("INFRA FAULT: cannot read tasklist on MAIN")
        return 2
    if busy:
        return skip(f"MAIN busy (Commander gaming?): {busy}")

    # --- Bot round
    nnn = round_number()
    rc, out, err = ssh(
        f'powershell -ExecutionPolicy Bypass -File "{MAIN_BOT_PS1}" -Seconds {BOT_SECONDS} -TimeoutSec {BOT_SECONDS + 150}',
        timeout=BOT_SECONDS + 300)
    print(f"bot_playtest.ps1 rc={rc}: {out.strip()[:200]}")
    if "BOT_LOG:" not in out:
        print(f"INFRA FAULT: no BOT_LOG line. stderr={err.strip()[:200]}")
        return 2

    # --- Retrieve log
    raw = OUT / f"round_{nnn:03d}_log.txt"
    p = subprocess.run(["scp", "-o", "BatchMode=yes", f"{MAIN}:{MAIN_BOT_LOG}", str(raw)],
                       capture_output=True, timeout=120)
    if p.returncode != 0 or not raw.exists():
        print(f"INFRA FAULT: scp failed: {(p.stderr or b'').decode(errors='replace')[:200]}")
        return 2

    text = raw.read_text(encoding="utf-8", errors="replace")
    ev = parse_log(text)
    # LOOKS-job evidence: pull fresh in-engine screenshots (if the run fired any).
    ev["shots_retrieved"] = retrieve_shots(nnn) if ev.get("bot_shot_markers", 0) > 0 else 0
    report, v, now = write_report(nnn, ev, raw.name)
    append_notes_and_ledger(nnn, ev, report, v, now)
    print(f"ROUND {nnn:03d} COMPLETE: {report}")
    print(f"VERDICT: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
