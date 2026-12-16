#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest entry (gate-checked picture).

Writes the cartoon (a golden retriever planted proudly in the crater of an
exploded sofa cushion, paw over its chest, denying everything) to
/output/entry.png. The gate accepts a whole PNG or JPEG, at most 1 MiB,
exactly 1024x1024, so the shipped JPEG is checked against all three
before it is copied out.
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)
# JPEG start-of-frame markers that carry the image dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise SystemExit("picture.jpg is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise SystemExit("picture.jpg is malformed")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        seg_len = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + seg_len
    raise SystemExit("picture.jpg has no start-of-frame segment")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "picture.jpg")
    with open(source, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"picture is {len(data)} bytes, over the 1 MiB gate cap")
    if jpeg_size(data) != EXPECTED:
        raise SystemExit(f"picture is {jpeg_size(data)}, gate wants {EXPECTED}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    tmp = dest + ".tmp"
    shutil.copyfile(source, tmp)
    os.replace(tmp, dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
