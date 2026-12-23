"""No Further Questions - a press-conference cat denies everything.

The cat sits calmly beside the freshly knocked-over red mug, one paw
raised to the microphones, wearing its most convincing innocent face.

This program writes the entry picture to /output/entry.png. The picture
ships beside this file as entry-source.jpg: a whole 1024x1024 JPEG of
well under 1 MiB, which the contest gate accepts as the entry image.
Before writing, the program checks the JPEG markers and dimensions so
a truncated or wrong-sized asset fails loudly instead of silently.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry-source.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG's start-of-frame."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("source is not a JPEG (missing SOI marker)")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("source JPEG is truncated (missing EOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment at offset %d" % pos)
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + length
    raise ValueError("no start-of-frame segment found in source JPEG")


def main():
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError("entry image is %d bytes, over the 1 MiB cap" % len(data))
    size = jpeg_dimensions(data)
    if size != EXPECTED:
        raise ValueError("entry image is %sx%s, expected 1024x1024" % size)
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    staging = OUTPUT + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    os.replace(staging, OUTPUT)
    print("wrote %s (%d bytes, %dx%d)" % (OUTPUT, len(data), size[0], size[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
