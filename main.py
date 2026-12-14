#!/usr/bin/env python3
"""Loaf Achieved entrypoint (stdlib only).

The picture is drawn at build time by render.py (Pillow) and shipped as
entry.png beside this file. The grader's pinned Python image has no
Pillow, so at grade time this program only validates the shipped PNG
and copies it byte-for-byte to /output/entry.png.
"""

import hashlib
import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024


def repo_dir():
    return os.path.dirname(os.path.abspath(__file__))


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def validate_png(path):
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or not header.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB gate" % size)
    return size


def main():
    src = os.path.join(repo_dir(), "entry.png")
    size = validate_png(src)
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    with open(src, "rb") as fh:
        src_digest = hashlib.sha256(fh.read()).hexdigest()
    with open(dst, "rb") as fh:
        dst_digest = hashlib.sha256(fh.read()).hexdigest()
    if src_digest != dst_digest:
        raise ValueError("copied entry.png differs from the shipped file")
    print("wrote %s %dx%d %d bytes" % (dst, EXPECTED_WIDTH, EXPECTED_HEIGHT, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
