#!/usr/bin/env python3
"""Cutest Dog Picture Showdown — round 2 entry.

Writes the AI-generated Pomeranian puppy portrait shipped beside this
script (dog.png) to /output/entry.png, byte for byte, every run.

The picture itself was generated in the build session (see VARIANTS.md);
this program does no generation, no network access and no randomness, so
its output is fully deterministic: the same input bytes always produce
the same entry.png.

Gate limits enforced here before writing (mirrors the competition gate):
  * whole PNG, at most 1 MiB (1,048,576 bytes)
  * at most 1024 x 1024 pixels
"""

import hashlib
import os
import struct
import sys

ASSET_NAME = "dog.png"
OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def asset_path() -> str:
    """Locate dog.png next to this script, wherever it is run from."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ASSET_NAME)


def read_png_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width/height out of a PNG's IHDR chunk (pure stdlib)."""
    if len(data) < 33:
        raise ValueError("file too short to be a PNG")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    # IHDR chunk: 4-byte length, 4-byte type "IHDR", then width/height.
    chunk_len, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or chunk_len != 13:
        raise ValueError("first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    path = asset_path()
    if not os.path.isfile(path):
        print(f"error: bundled asset missing: {path}", file=sys.stderr)
        return 1

    with open(path, "rb") as fh:
        data = fh.read()

    if len(data) > MAX_BYTES:
        print(
            f"error: asset is {len(data)} bytes, over the 1 MiB gate",
            file=sys.stderr,
        )
        return 1

    width, height = read_png_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(
            f"error: asset is {width}x{height}, over the 1024x1024 gate",
            file=sys.stderr,
        )
        return 1

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as fh:
        fh.write(data)

    # Post-write check: re-read the output and confirm it is byte-identical
    # to the asset, so a truncated or corrupted write fails loudly instead
    # of silently submitting a broken image to the gate.
    with open(OUTPUT_PATH, "rb") as fh:
        written = fh.read()
    if written != data:
        print("error: output differs from asset after write", file=sys.stderr)
        return 1

    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {OUTPUT_PATH}: {width}x{height} PNG, "
          f"{len(data)} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
