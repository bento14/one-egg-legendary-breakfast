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

import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIM = 1024

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "entry.jpg")
DST = "/output/entry.png"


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
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        if i + 4 > len(data):
            break
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2: precision, height, width
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no JPEG SOF marker found")


def main() -> int:
    with open(SRC, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        print(f"gate FAIL: {len(data)} bytes > {MAX_BYTES}", file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        print(f"gate FAIL: {width}x{height} > {MAX_DIM}x{MAX_DIM}", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "wb") as f:
        f.write(data)

    print(f"wrote {DST}: JPEG {width}x{height}, {len(data)} bytes (gate: OK)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
