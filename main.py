#!/usr/bin/env python3
"""Validate and deliver the bundled 1024x1024 snowman-beach.png entry."""

from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND_CHUNK = b"\x00\x00\x00\x00IEND\xaeB`\x82"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
IMAGE_NAME = "snowman-beach.png"


def validate_png(data: bytes) -> tuple[int, int]:
    """Validate PNG signature, IHDR dimensions/CRC/format, and IEND trailer."""
    if len(data) < 45 or data[:8] != PNG_SIGNATURE:
        raise ValueError("Invalid PNG signature or truncated file")

    chunk_len, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or chunk_len != 13:
        raise ValueError(f"Expected 13-byte IHDR chunk, got {chunk_type!r} ({chunk_len} bytes)")

    ihdr_body = data[16:29]
    (stored_crc,) = struct.unpack(">I", data[29:33])
    computed_crc = zlib.crc32(b"IHDR" + ihdr_body) & 0xFFFFFFFF
    if stored_crc != computed_crc:
        raise ValueError(
            f"IHDR CRC32 mismatch: expected {computed_crc:#010x}, got {stored_crc:#010x}"
        )

    width, height, bit_depth, color_type, comp, flt, interlace = struct.unpack(
        ">IIBBBBB", ihdr_body
    )
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"Expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG, got {width}x{height}"
        )
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(f"Unsupported PNG pixel format: bit_depth={bit_depth}, color_type={color_type}")
    if (comp, flt, interlace) != (0, 0, 0):
        raise ValueError(
            f"Unsupported PNG header flags: compression={comp}, filter={flt}, interlace={interlace}"
        )
    if not data.endswith(IEND_CHUNK):
        raise ValueError("Missing or corrupted IEND trailer chunk")

    return width, height


def write_best_effort(dest: Path, data: bytes) -> bool:
    """Write bytes to dest, returning False on read-only or OS permission errors."""
    try:
        dest.write_bytes(data)
        return True
    except OSError:
        return False


def deliver_png(
    source: Path,
    output_dir: Path = Path("/output"),
    local_dir: Path | None = None,
) -> tuple[tuple[int, int], int, list[Path]]:
    """Validate bundled PNG and deliver it to /output (and safe local targets)."""
    if not source.is_file():
        raise FileNotFoundError(f"Bundled image not found at {source}")

    data = source.read_bytes()
    dims = validate_png(data)

    written: list[Path] = []
    if output_dir.is_dir():
        for name in ("entry.png", IMAGE_NAME):
            target = output_dir / name
            if write_best_effort(target, data):
                written.append(target)

    cwd = Path.cwd() if local_dir is None else local_dir
    if not output_dir.is_dir() and cwd != Path("/"):
        local_target = cwd / IMAGE_NAME
        try:
            same_file = local_target.resolve() == source.resolve()
        except OSError:
            same_file = False
        if not same_file and write_best_effort(local_target, data):
            written.append(local_target)

    return dims, len(data), written


def main() -> int:
    source = Path(__file__).resolve().parent / IMAGE_NAME
    try:
        (width, height), byte_len, written = deliver_png(source)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Validated {IMAGE_NAME} ({width}x{height}, {byte_len} bytes)")
    for path in written:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
