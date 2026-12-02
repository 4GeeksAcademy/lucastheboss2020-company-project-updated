"""Stop only a verified Next.js listener from this checkout before a recording build."""
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    state = subprocess.check_output(["ss", "-ltnp", "sport = :3000"], text=True)
    targets = set()
    for value in re.findall(r"pid=(\d+)", state):
        pid = int(value)
        process = Path("/proc") / str(pid)
        command = process.joinpath("cmdline").read_bytes().replace(b"\0", b" ")
        if process.joinpath("cwd").resolve() != ROOT or b"next" not in command:
            raise RuntimeError("Port 3000 belongs to another process. No process was stopped.")
        targets.add(pid)
        # Next dev can have a CLI parent. Stop it too so it cannot restart its
        # child while the production build writes the same generated folder.
        parent = int(process.joinpath("stat").read_text().rsplit(")", 1)[1].split()[1])
        ancestor = Path("/proc") / str(parent)
        if ancestor.exists() and ancestor.joinpath("cwd").resolve() == ROOT and b"/next/" in ancestor.joinpath("cmdline").read_bytes():
            targets.add(parent)
    for pid in targets:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    for _ in range(30):
        with socket.socket() as probe:
            probe.settimeout(1)
            if probe.connect_ex(("127.0.0.1", 3000)) != 0:
                print("Recording preview port is available.")
                return
        time.sleep(1)
    raise RuntimeError("Preview is still running; no production build was attempted.")


if __name__ == "__main__":
    main()
