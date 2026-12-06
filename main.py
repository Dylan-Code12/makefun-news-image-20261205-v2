#!/usr/bin/env python3
"""Write the entry image to the make.fun output directory.

The entry image (entry.png, a newspaper front page summing up the world
news of Saturday 5 December 2026) is stored in this repository next to
this program. This program only validates it and copies it to the output
location make.fun expects: $MAKEFUN_OUTPUT_DIR/entry.png, or
/output/entry.png when that variable is unset.

Standard library only, no network, no randomness: the same input file
always produces the same output bytes, so the two grader runs agree.
"""
import os
import sys

MAX_BYTES = 1_048_576  # 1 MiB, the competition's file-size cap
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    try:
        with open(source, "rb") as handle:
            image = handle.read()
    except OSError as exc:
        fail("cannot read %s: %s" % (source, exc))

    if not image.startswith(PNG_SIGNATURE):
        fail("entry.png is not a PNG file (bad signature)")
    if len(image) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB cap" % len(image))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory %s: %s" % (out_dir, exc))

    destination = os.path.join(out_dir, "entry.png")
    try:
        with open(destination, "wb") as handle:
            handle.write(image)
    except OSError as exc:
        fail("cannot write %s: %s" % (destination, exc))

    print("wrote %s (%d bytes)" % (destination, len(image)))


if __name__ == "__main__":
    main()
