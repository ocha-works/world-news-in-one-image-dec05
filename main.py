#!/usr/bin/env python3
"""Entry point for the news-image-20261205 competition.

Reads the entry.png shipped in this repository, validates the PNG
structure (signature, chunk CRCs, 1024x1024 dimensions, IEND present),
and writes the exact bytes to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).

A corrupt PNG exits 1. Runs with no network. Deterministic: two runs
produce identical bytes, because the file is copied byte for byte.
"""

import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))

PNG_SIG = b"\x89PNG\r\n\x1a\n"
EXPECTED_W, EXPECTED_H = 1024, 1024


def validate_png(data):
    """Return (width, height) or raise ValueError on any structural flaw."""
    if len(data) < 8 or data[:8] != PNG_SIG:
        raise ValueError("bad PNG signature")
    pos = 8
    width = height = None
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("truncated chunk %r" % ctype)
        body = data[pos + 8:pos + 8 + length]
        crc_stored = struct.unpack(">I", data[pos + 8 + length:end])[0]
        crc_actual = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if crc_stored != crc_actual:
            raise ValueError("bad CRC in chunk %r" % ctype)
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("bad IHDR length")
            width, height = struct.unpack(">II", body[:8])
            bit_depth, color_type = body[8], body[9]
            if bit_depth != 8 or color_type not in (2, 6):
                raise ValueError("unsupported PNG format")
        elif ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                raise ValueError("trailing data after IEND")
            break
        pos = end
    if width is None:
        raise ValueError("missing IHDR")
    if not seen_iend:
        raise ValueError("missing IEND")
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        raise ValueError("wrong size %dx%d" % (width, height))
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = os.path.join(out_dir, "entry.png")
    src_path = os.path.join(HERE, "entry.png")
    try:
        with open(src_path, "rb") as f:
            data = f.read()
        validate_png(data)
    except (OSError, ValueError) as exc:
        print("invalid PNG: %s" % exc, file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
