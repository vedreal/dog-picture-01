"""Cutest Dog Picture Showdown entry.

Writes the AI-generated dog portrait (entry.png, shipped in this repo)
to the grader's output directory as /output/entry.png, after validating
it against the competition gate: a whole PNG, at most 1 MiB and at most
1024 by 1024 pixels.

Deterministic: no network, no clock, no randomness. Every run writes
the exact same bytes.
"""

import os
import shutil
import struct
import sys
import zlib
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def entry_path() -> Path:
    """The portrait shipped next to this file (never a relative path,
    because the grader runs with its working directory at /)."""
    return Path(__file__).resolve().parent / "entry.png"


def read_png_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width/height out of the PNG IHDR chunk."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    # IHDR chunk: length (4) + type (4) + width (4) + height (4) + ...
    length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("missing or malformed IHDR chunk")
    # The CRC covers the chunk type plus its 13 data bytes.
    stored_crc = struct.unpack(">I", data[29:33])[0]
    actual_crc = zlib.crc32(data[12:29]) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        raise ValueError("IHDR chunk CRC mismatch: file is corrupt")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data: bytes) -> tuple[int, int]:
    """Check the gate. Raises ValueError on any failure."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB cap")
    width, height = read_png_dimensions(data)
    if width <= 0 or height <= 0:
        raise ValueError("image has a zero dimension")
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image is {width}x{height}, over the 1024x1024 cap")
    return width, height


def main() -> int:
    src = entry_path()
    if not src.is_file():
        print(f"entry.png not found next to main.py ({src})", file=sys.stderr)
        return 1
    data = src.read_bytes()
    width, height = validate(data)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    # Byte-exact copy of the validated portrait.
    shutil.copyfile(src, dest)
    # Read the output back and confirm it is byte-identical to the source.
    written = dest.read_bytes()
    if written != data:
        print("output does not match entry.png", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({width}x{height}, {len(data)} bytes, verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
