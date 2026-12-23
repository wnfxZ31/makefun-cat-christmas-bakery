#!/usr/bin/env python3
"""Serve the secret Christmas bakery picture after verifying it.

Revision pass: size stays under the one-megabyte gate with headroom,
checked before the copy is written to the output folder.

After hours, a ginger cat in a baker's hat and flour-dusted apron
rolls dough on a stool while ovens glow with croissants and
gingerbread, flour paw prints cross the counter, and snow falls
outside. Nobody is around to see who really runs the place. The
shipped entry.png is checked for PNG magic, a 1024x1024 canvas
and a size under 1 MiB, then copied to /output/entry.png unless
MAKEFUN_OUTPUT_DIR points somewhere else.
"""

import hashlib
import os
import sys
from pathlib import Path

TITLE = "NOBODY KNOWS WHO RUNS THE CHRISTMAS BAKERY"
LINE = "Ovens on, flour everywhere, one ginger cat in charge."
PNG_HEAD = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
CEILING = 1_048_576
CANVAS = 1024
HERE = Path(__file__).resolve().parent


def load_checked():
    raw = (HERE / "entry.png").read_bytes()
    if raw[:8] != PNG_HEAD:
        raise ValueError("entry.png does not start with PNG magic")
    if len(raw) >= CEILING:
        raise ValueError(f"entry.png weighs {len(raw)} bytes, over 1 MiB")
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    if width != CANVAS or height != CANVAS:
        raise ValueError(f"entry.png is {width}x{height}, not 1024x1024")
    return raw


def main():
    try:
        raw = load_checked()
    except (OSError, ValueError) as err:
        print(f"bakery closed: {err}", file=sys.stderr)
        return 1
    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    if dest.resolve() != (HERE / "entry.png").resolve():
        dest.write_bytes(raw)
    assert hashlib.sha256(dest.read_bytes()).hexdigest() == hashlib.sha256(raw).hexdigest()
    print(TITLE)
    print(LINE)
    print(f"1024x1024 PNG, {len(raw)} bytes")
    print(f"sha256 {hashlib.sha256(raw).hexdigest()}")
    print(f"served to {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
