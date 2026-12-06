#!/usr/bin/env python3
"""Entrypoint for the news-image Dec 5 v2 bounty entry.

The rendered front page already exists as ``entry.png`` next to this file
(it is drawn by ``render_v2.py``). This program does one small, honest job:
confirm the file really is the 1024x1024 PNG the bounty asks for, then place
an identical copy where the harness expects it.

Standard library only. No network access, no image libraries, no
re-rendering — the bytes are copied verbatim, so the delivered image is
exactly the one that was reviewed.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

# The bounty fixes the page size: one square image, 1024 pixels a side.
WANTED_WIDTH = 1024
WANTED_HEIGHT = 1024

# A PNG always starts with these eight bytes, then an IHDR chunk whose
# first eight payload bytes are the width and height (big-endian u32).
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
IHDR_TAG = b"IHDR"
IHDR_PAYLOAD_LEN = 13

SOURCE_NAME = "entry.png"
DEFAULT_DEST_DIR = "/output"


def die(reason):
    """Print an error to stderr and stop with a nonzero exit code."""
    print(f"main.py: ERROR: {reason}", file=sys.stderr)
    sys.exit(1)


def source_image_path():
    """The entry.png sitting in the same directory as this script."""
    here = Path(__file__).resolve().parent
    return here / SOURCE_NAME


def read_png_size(path):
    """Return (width, height, bit_depth, color_type) from a PNG header.

    Raises ValueError when the file is not a readable PNG. Colour type 2
    means truecolour RGB, which is what this entry must be; palette or
    greyscale images are rejected by the caller.
    """
    try:
        with open(path, "rb") as handle:
            head = handle.read(8 + 4 + 4 + IHDR_PAYLOAD_LEN)
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    if len(head) < 8 + 4 + 4 + IHDR_PAYLOAD_LEN:
        raise ValueError(f"{path} is too short to be a PNG file")
    if head[:8] != PNG_MAGIC:
        raise ValueError(f"{path} does not start with a PNG signature")
    chunk_len = struct.unpack(">I", head[8:12])[0]
    chunk_tag = head[12:16]
    if chunk_tag != IHDR_TAG or chunk_len != IHDR_PAYLOAD_LEN:
        raise ValueError(f"{path} has no valid IHDR chunk first")
    width, height = struct.unpack(">II", head[16:24])
    bit_depth = head[24]
    color_type = head[25]
    return width, height, bit_depth, color_type


def destination_dir():
    """Where the harness wants the image; /output unless overridden."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_DEST_DIR)


def main():
    src = source_image_path()
    if not src.is_file():
        die(f"source image missing: {src}")

    try:
        width, height, bit_depth, color_type = read_png_size(src)
    except ValueError as exc:
        die(str(exc))

    if (width, height) != (WANTED_WIDTH, WANTED_HEIGHT):
        die(
            f"source image is {width}x{height}, "
            f"but the bounty requires {WANTED_WIDTH}x{WANTED_HEIGHT}"
        )

    if color_type != 2 or bit_depth != 8:
        die(
            f"source image is colour type {color_type} at {bit_depth}-bit depth, "
            "but the entry must be an 8-bit truecolour (RGB) PNG"
        )

    dest_dir = destination_dir()
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        die(f"cannot create output directory {dest_dir}: {exc}")

    dest = dest_dir / SOURCE_NAME
    try:
        shutil.copyfile(src, dest)
    except OSError as exc:
        die(f"cannot copy {src} to {dest}: {exc}")

    size = dest.stat().st_size
    print(f"Wrote {dest} ({size} bytes)")


if __name__ == "__main__":
    main()
