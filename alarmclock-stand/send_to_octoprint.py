#!/usr/bin/env python3
"""Upload a G-code file to OctoPrint and start the print.

Run this yourself: the agent's shell is blocked from uploading files.

    python3 send_to_octoprint.py esp32_stand_fixed.gcode

Key is read from ../.env (OCTOPRINT_KEY) or the OCTOPRINT_KEY env var.
"""
import os
import sys
from pathlib import Path

import requests

HOST = os.environ.get("OCTOPRINT_HOST", "http://localhost:5000")


def load_key() -> str:
    key = os.environ.get("OCTOPRINT_KEY")
    if key:
        return key
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("OCTOPRINT_KEY"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("OCTOPRINT_KEY not found in env or ../.env")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("usage: send_to_octoprint.py FILE.gcode [--no-start]")
    path = Path(sys.argv[1]).expanduser().resolve()
    if not path.exists():
        sys.exit(f"no such file: {path}")
    start = "--no-start" not in sys.argv

    key = load_key()
    headers = {"X-Api-Key": key}

    with open(path, "rb") as fh:
        r = requests.post(
            f"{HOST}/api/files/local",
            headers=headers,
            files={"file": (path.name, fh, "application/octet-stream")},
            data={"select": "true"},
            timeout=120,
        )
    r.raise_for_status()
    print("uploaded:", r.json()["files"]["local"]["name"])

    if start:
        r = requests.post(
            f"{HOST}/api/files/local/{path.name}",
            headers={**headers, "Content-Type": "application/json"},
            json={"command": "select", "print": True},
            timeout=60,
        )
        r.raise_for_status()
        print("print started")


if __name__ == "__main__":
    main()
