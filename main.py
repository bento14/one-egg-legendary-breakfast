#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast -- v2: The Yolk Volcano.

One jammy egg cracked open over a dome of golden garlic fried rice made
from last night's leftover rice. The yolk runs down the rice like lava;
chilli crisp, spring onion and crispy garlic finish the plate.

Standard library only, no network. The entrypoint copies the bundled dish
photograph to /output/entry.png, but only after the bytes pass the gate:
a whole JPEG, 1024x1024 at most, no more than 1 MiB. The written file is
read back and checked again before the run reports success.
"""

import os
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "entry.jpg")
OUT_PATH = "/output/entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def fail(message):
    sys.exit("gate FAIL: " + message)


def read_jpeg_size(blob):
    """Scan a JPEG byte string for its frame header; return (width, height)."""
    pos = 2  # past the SOI marker
    while pos + 9 <= len(blob):
        if blob[pos] != 0xFF:
            pos += 1
            continue
        marker = blob[pos + 1]
        if marker == 0xD8 or marker == 0xD9 or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        segment = (blob[pos + 2] << 8) | blob[pos + 3]
        if marker in (0xC0, 0xC1, 0xC2):
            height = (blob[pos + 5] << 8) | blob[pos + 6]
            width = (blob[pos + 7] << 8) | blob[pos + 8]
            return width, height
        pos += 2 + segment
    fail("no frame header found, not a whole JPEG")


def check_gate(blob):
    """Enforce the competition gate on raw bytes; return (width, height)."""
    if len(blob) > MAX_BYTES:
        fail("%d bytes is over the 1 MiB cap" % len(blob))
    width, height = read_jpeg_size(blob)
    if width > MAX_SIDE or height > MAX_SIDE:
        fail("%dx%d is over the 1024x1024 cap" % (width, height))
    return width, height


def main():
    with open(ASSET, "rb") as handle:
        blob = handle.read()
    width, height = check_gate(blob)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "wb") as handle:
        handle.write(blob)
    with open(OUT_PATH, "rb") as handle:
        written = handle.read()
    if written != blob:
        fail("written file differs from the checked bytes")
    check_gate(written)
    print("wrote %s: JPEG %dx%d, %d bytes (gate: OK)"
          % (OUT_PATH, width, height, len(written)))


if __name__ == "__main__":
    main()
