#!/usr/bin/env python3
"""Hard gate before any G-code goes to the printer.

Checks the things that broke prints before:
  * unresolved CuraEngine placeholders such as {material_print_temperature_layer_0}
  * a missing or non-numeric M109 heat-and-wait
  * no extrusion moves or no layer tags
  * a tiny file

Exit code 0 = safe to print. Anything else = do not print.

    python3 .kiro/skills/scad-to-print/verify_gcode.py model.gcode
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MIN_BYTES = 10_000
PLACEHOLDER = re.compile(r"\{[a-z_]+\}")
M109 = re.compile(r"^M109\s+S([0-9.]+)\s*$", re.MULTILINE)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: verify_gcode.py FILE.gcode", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"FAIL: {path} not found")
        return 1

    text = path.read_text(errors="replace")
    problems: list[str] = []

    size = path.stat().st_size
    if size < MIN_BYTES:
        problems.append(f"file is only {size} bytes (need > {MIN_BYTES})")

    # Placeholders only matter in real commands, not in comment headers.
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.startswith(";") or line.startswith("M117"):
            continue
        hit = PLACEHOLDER.search(line)
        if hit:
            problems.append(f"line {lineno}: unresolved placeholder {hit.group(0)}")
            break

    temps = [float(m) for m in M109.findall(text)]
    if not temps:
        problems.append("no numeric 'M109 S<temp>' heat-and-wait found")
    elif max(temps) < 180:
        problems.append(f"M109 waits for only {max(temps):.0f} C")

    if "E" not in text or not re.search(r"^G1 .* E[0-9.-]+", text, re.MULTILINE):
        problems.append("no extrusion moves found")
    if ";LAYER:" not in text:
        problems.append("no ;LAYER: tags found")

    if problems:
        print(f"FAIL: {path.name}")
        for p in problems:
            print(f"  - {p}")
        return 1

    print(f"OK: {path.name} ({size} bytes, M109 max {max(temps):.0f} C)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
