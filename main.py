#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — make.fun entry.

Writes the finished dish photograph to /output/entry.png.

The dish — "The Sunrise Nest": one perfect sunny-side-up egg, its yolk
glowing like a sunrise, cradled in a crisp nest of shredded potato rosti
made from the last potato in the kitchen, finished with chilli oil,
spring onion, wilted spinach, flaky salt and torn sourdough for dipping.
One egg, stretched by plain kitchen ingredients into a whole breakfast.

The photograph ships in this repository (assets/entry.jpg, 1024x1024,
316,294 bytes) and this program writes it out to /output/entry.png,
verifying it against the competition gate first: a whole JPEG,
at most 1 MiB and at most 1024 by 1024 pixels. The gate accepts a
whole PNG or JPEG at that path, so the JPEG bytes are written as-is.

Standard library only; no network, no secrets, deterministic.
"""

import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024

SRC = Path(__file__).resolve().parent / "assets" / "entry.jpg"
DST = Path("/output/entry.png")

# JPEG markers that carry no segment length to skip over.
_STANDALONE_MARKERS = (0xD8, 0xD9, *range(0xD0, 0xD8))
# Start-Of-Frame markers that carry the image dimensions.
_SOF_MARKERS = (0xC0, 0xC1, 0xC2)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width/height from a JPEG's Start-Of-Frame marker (stdlib only)."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    i = 2
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in _STANDALONE_MARKERS:
            i += 2
            continue
        if i + 4 > len(data):
            break
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in _SOF_MARKERS:  # SOF0/1/2: precision, height, width
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no JPEG SOF marker found")


def check_gate(data: bytes) -> tuple[int, int]:
    """Enforce the competition gate; return the image dimensions on success."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"gate FAIL: {len(data)} bytes > {MAX_BYTES}")
    width, height = jpeg_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"gate FAIL: {width}x{height} > {MAX_DIM}x{MAX_DIM}")
    return width, height


def write_entry(data: bytes) -> tuple[int, int]:
    """Write the photograph to /output/entry.png once the gate passes."""
    width, height = check_gate(data)
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(data)
    return width, height


def main() -> int:
    try:
        data = SRC.read_bytes()
        width, height = write_entry(data)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"wrote {DST}: JPEG {width}x{height}, {len(data)} bytes (gate: OK)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
