# SPDX-License-Identifier: MIT
"""Build the original Gadget e-paper glyphs using only the Python standard library."""

import argparse
import hashlib
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / "icons" / "epd"
SCALE = 3
SIDE = 16
RETIRED_BY_SIZE = {
    417: "70e47996dbc95e47b4593f3374f8cab4bf1f5ae2dda523c3f063f93a133a8853",
    736: "3af7ce709dd08e2b60013ceff0eded08c5178429248044492bc8a57249994053",
    1026: "3408139bc8bc41859cc47ba298254624ba29aa7e0473b313896f5f15c2f59733",
    1033: "9230b3fa9102f55bd68b2008ff6c91ab7c71956eaa908d63206fa9f7e1b592c5",
    1184: "14d68f81decf969ba94ad6c4b97caa68b57bdf4a27cdbd580984560ef8ef67e8",
    1311: "822420d84fa31012435c738991ea7641ef5f7bedd8743bdaea80723cf267a051",
}


def signal_pixels(level):
    """Draw up to three rising signal bars, or a cross for no connection."""
    if level == 0:
        return {
            (x, y)
            for x in range(3, 13)
            for y in range(3, 13)
            if abs(x - y) <= 1 or abs(x + y - 15) <= 1
        }

    return {
        (x, y)
        for bar in range(level)
        for x in range(2 + 5 * bar, 5 + 5 * bar)
        for y in range(11 - 4 * bar, 15)
    }


def warning_pixels():
    """Draw a triangular border with an exclamation mark."""
    outline = set()
    for y in range(1, 15):
        half_width = y // 2
        left, right = 7 - half_width, 8 + half_width
        outline.update((x, y) for x in (left, left + 1, right - 1, right))
    outline.update((x, y) for x in range(1, 15) for y in (13, 14))
    return outline | {(x, y) for x in (7, 8) for y in (6, 7, 8, 9, 11)}


def danger_pixels():
    """Draw an octagonal stop sign with an exclamation mark."""
    outline = {
        (x, y)
        for x in range(1, 15)
        for y in range(1, 15)
        if x in (1, 2) and 5 <= y <= 10
        or x in (13, 14) and 5 <= y <= 10
        or y in (1, 2) and 5 <= x <= 10
        or y in (13, 14) and 5 <= x <= 10
        or 6 <= x + y <= 7
        or 23 <= x + y <= 24
        or 8 <= abs(x - y) <= 9
    }
    return outline | {(x, y) for x in (7, 8) for y in (5, 6, 7, 8, 9, 11)}


def png_chunk(kind, data):
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))


def png(pixels):
    width = SIDE * SCALE
    rows = bytearray()
    for y in range(SIDE):
        row = bytearray(b"\x00")
        for x in range(SIDE):
            pixel = b"\x00\x00\x00\xff" if (x, y) in pixels else b"\x00\x00\x00\x00"
            row.extend(pixel * SCALE)
        rows.extend(row * SCALE)
    header = struct.pack(">IIBBBBB", width, width, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(rows, level=0))
        + png_chunk(b"IEND", b"")
    )


def icons():
    return {
        "wifi_notconnected.png": png(signal_pixels(0)),
        "wifi_1.png": png(signal_pixels(1)),
        "wifi_2.png": png(signal_pixels(2)),
        "wifi_3.png": png(signal_pixels(3)),
        "warning.png": png(warning_pixels()),
        "danger.png": png(danger_pixels()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the shipped PNG bytes")
    args = parser.parse_args()
    for name, data in icons().items():
        path = ICON_DIR / name
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                parser.exit(1, f"{name}: missing or differs from generated icon\n")
        else:
            path.write_bytes(data)
    if args.check:
        for path in ROOT.rglob("*"):
            relative = path.relative_to(ROOT)
            if not path.is_file() or ".git" in relative.parts:
                continue
            retired = RETIRED_BY_SIZE.get(path.stat().st_size)
            if retired and hashlib.sha256(path.read_bytes()).hexdigest() == retired:
                parser.exit(1, f"{relative}: retired icon bytes in the source tree\n")


if __name__ == "__main__":
    main()
