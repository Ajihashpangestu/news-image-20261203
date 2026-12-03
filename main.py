#!/usr/bin/env python3
"""Ship the prepared 3 December 2026 news broadsheet to /output/entry.png.

Standard library only and no network access. The shipped PNG is checked
against the competition limits (whole PNG, at most 1024x1024 pixels,
at most 1 MiB) and then copied unchanged, so both grader runs produce
byte-identical output.
"""
import hashlib
import os
import shutil
import struct

SIGNATURE = b"\x89PNG\r\n\x1a\n"
LIMIT_BYTES = 1048576
LIMIT_DIM = 1024


def png_ok(path):
    size = os.path.getsize(path)
    if size == 0 or size > LIMIT_BYTES:
        return False
    with open(path, "rb") as fh:
        head = fh.read(24)
        fh.seek(-12, os.SEEK_END)
        tail = fh.read(12)
    if len(head) < 24 or not head.startswith(SIGNATURE):
        return False
    if head[12:16] != b"IHDR" or tail[4:8] != b"IEND":
        return False
    width, height = struct.unpack(">II", head[16:24])
    return 0 < width <= LIMIT_DIM and 0 < height <= LIMIT_DIM


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not png_ok(source):
        return 1
    os.makedirs("/output", exist_ok=True)
    target = "/output/entry.png"
    shutil.copyfile(source, target)
    return 0 if digest(target) == digest(source) else 1


if __name__ == "__main__":
    raise SystemExit(main())
