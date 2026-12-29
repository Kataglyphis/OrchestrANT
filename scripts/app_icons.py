#!/usr/bin/env python3
"""Write the app's icons from images/logo.png: `uv run --extra app python scripts/app_icons.py`."""

from __future__ import annotations

import struct
from pathlib import Path

import cv2


ROOT = Path(__file__).parents[1]
LOGO = ROOT / "images/logo.png"
ASSETS = ROOT / "orchestrant/pipeline/ui/assets"
# What Windows asks for between a title bar and a large tile.
EDGES = (16, 24, 32, 48, 64, 128)


def ico(logo: bytes) -> bytes:
    """An .ico of PNG frames, the logo itself as its 256-pixel one."""
    picture = cv2.imread(str(LOGO), cv2.IMREAD_UNCHANGED)
    if picture is None:
        message = f"{LOGO} is no picture"
        raise ValueError(message)
    frames = [
        cv2.imencode(
            ".png", cv2.resize(picture, (edge, edge), interpolation=cv2.INTER_AREA)
        )[1].tobytes()
        for edge in EDGES
    ] + [logo]
    offset = 6 + 16 * len(frames)
    entries = b""
    for edge, frame in zip((*EDGES, 256), frames, strict=True):
        # An entry stores 256 as 0.
        size = edge % 256
        entries += struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(frame), offset)
        offset += len(frame)
    return struct.pack("<HHH", 0, 1, len(frames)) + entries + b"".join(frames)


def main() -> None:
    """Write the browser's two pictures and the Windows window's icon."""
    logo = LOGO.read_bytes()
    (ASSETS / "icons").mkdir(parents=True, exist_ok=True)
    (ASSETS / "favicon.png").write_bytes(logo)
    (ASSETS / "icons/loading-animation.png").write_bytes(logo)
    (ASSETS / "orchestrant.ico").write_bytes(ico(logo))


if __name__ == "__main__":
    main()
