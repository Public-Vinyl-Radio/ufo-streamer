"""Exit with status 1 if the capture service has a recording open.

Groovenet windows also end in .wav.part, so only files in the recordings
folder count.
"""

import os
import subprocess
import sys
from pathlib import Path


def recording_open(proc):
    """Whether the process at `proc`, such as /proc/123, has a recording open."""
    try:
        variables = (proc / "environ").read_bytes().split(b"\0")
        environment = dict(entry.split(b"=", 1) for entry in variables if b"=" in entry)
        recordings = Path(os.fsdecode(environment.get(b"RECORDINGS_DIR", b"./recordings")))
        if not recordings.is_absolute():
            recordings = (proc / "cwd").resolve() / recordings
        recordings = recordings.resolve()
        descriptors = list((proc / "fd").iterdir())
    except (FileNotFoundError, ProcessLookupError):
        return False  # the service is not running

    for descriptor in descriptors:
        try:
            target = os.readlink(descriptor)
        except FileNotFoundError:
            continue
        if target.endswith(".wav.part") and Path(target).resolve().is_relative_to(recordings):
            return True
    return False


def main():
    command = ["systemctl", "show", "audio_activity.service", "-p", "MainPID", "--value"]
    pid = subprocess.check_output(command, text=True).strip()
    return 1 if recording_open(Path("/proc") / pid) else 0


if __name__ == "__main__":
    sys.exit(main())
