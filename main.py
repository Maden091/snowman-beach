#!/usr/bin/env python3
"""Validate and export the 1024x1024 snowman-beach.png visual bounty entry."""

from __future__ import annotations

import os
import struct
import sys
import tempfile
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
ASSET_NAME = "snowman-beach.png"
OUTPUT_TARGETS = (
    Path("/output/entry.png"),
    Path("/output/snowman-beach.png"),
)
COLOR_TYPE_CHANNELS = {
    0: (1, (1, 2, 4, 8, 16)),
    2: (3, (8, 16)),
    3: (1, (1, 2, 4, 8)),
    4: (2, (8, 16)),
    6: (4, (8, 16)),
}


def validate_png(path: Path) -> dict[str, int]:
    """Validate PNG signature, chunk structure, CRCs, 1024x1024 IHDR, and IEND."""
    if not path.is_file():
        raise ValueError(f"Asset not found: {path}")

    data = path.read_bytes()
    if len(data) < len(PNG_SIGNATURE) + 12:
        raise ValueError("File is too small to be a valid PNG")

    if data[:8] != PNG_SIGNATURE:
        raise ValueError("Invalid PNG signature")

    pos = 8
    total = len(data)
    chunk_count = 0
    saw_ihdr = False
    saw_idat = False
    saw_iend = False
    idat_parts: list[bytes] = []
    width = 0
    height = 0
    bit_depth = 0
    color_type = 0
    interlace = 0

    while pos < total:
        if pos + 12 > total:
            raise ValueError(f"Truncated PNG chunk header at offset {pos}")

        length = struct.unpack(">I", data[pos : pos + 4])[0]
        chunk_type = data[pos + 4 : pos + 8]
        chunk_data_start = pos + 8
        chunk_data_end = chunk_data_start + length
        crc_end = chunk_data_end + 4

        if crc_end > total:
            raise ValueError(f"Truncated PNG chunk {chunk_type!r} at offset {pos}")

        chunk_data = data[chunk_data_start:chunk_data_end]
        stored_crc = struct.unpack(">I", data[chunk_data_end:crc_end])[0]
        computed_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF

        if stored_crc != computed_crc:
            raise ValueError(
                f"CRC mismatch in chunk {chunk_type!r}: "
                f"stored=0x{stored_crc:08x}, computed=0x{computed_crc:08x}"
            )

        if chunk_count == 0:
            if chunk_type != b"IHDR":
                raise ValueError(f"First chunk must be IHDR, got {chunk_type!r}")
            if length != 13:
                raise ValueError(f"IHDR chunk must be 13 bytes, got {length}")
            width, height, bit_depth, color_type, comp, flt, interlace = struct.unpack(
                ">IIBBBBB", chunk_data
            )
            if comp != 0 or flt != 0 or interlace not in (0, 1):
                raise ValueError(
                    f"Unsupported PNG header flags: comp={comp}, filter={flt}, interlace={interlace}"
                )
            if color_type not in COLOR_TYPE_CHANNELS:
                raise ValueError(f"Invalid PNG color_type: {color_type}")
            _, allowed_depths = COLOR_TYPE_CHANNELS[color_type]
            if bit_depth not in allowed_depths:
                raise ValueError(
                    f"Invalid bit_depth {bit_depth} for color_type {color_type}"
                )
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                raise ValueError(
                    f"Expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, got {width}x{height}"
                )
            saw_ihdr = True
        elif chunk_type == b"IHDR":
            raise ValueError("Duplicate IHDR chunk")
        elif chunk_type == b"IDAT":
            idat_parts.append(chunk_data)
            saw_idat = True
        elif chunk_type == b"IEND":
            if length != 0:
                raise ValueError(f"IEND chunk must have length 0, got {length}")
            saw_iend = True
            pos = crc_end
            chunk_count += 1
            break

        pos = crc_end
        chunk_count += 1

    if not saw_ihdr:
        raise ValueError("Missing IHDR chunk")
    if not saw_idat:
        raise ValueError("Missing IDAT image data chunk")
    if not saw_iend:
        raise ValueError("Missing IEND chunk")
    if pos != total:
        raise ValueError(f"Unexpected {total - pos} trailing bytes after IEND")

    try:
        raw_pixels = zlib.decompress(b"".join(idat_parts))
    except zlib.error as exc:
        raise ValueError(f"Corrupt IDAT zlib stream: {exc}") from exc

    if interlace == 0:
        channels, _ = COLOR_TYPE_CHANNELS[color_type]
        row_bytes = (width * channels * bit_depth + 7) // 8
        expected_raw_bytes = height * (1 + row_bytes)
        if len(raw_pixels) != expected_raw_bytes:
            raise ValueError(
                f"Decoded IDAT byte count mismatch: got {len(raw_pixels)}, "
                f"expected {expected_raw_bytes}"
            )

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "chunks": chunk_count,
        "bytes": total,
    }


def export_best_effort(source: Path, targets: tuple[Path, ...]) -> list[str]:
    """Atomically copy source PNG to grader output paths without failing on read-only fs."""
    copied: list[str] = []
    payload = source.read_bytes()
    for target in targets:
        tmp_path: Path | None = None
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and os.path.samefile(source, target):
                copied.append(str(target))
                continue
            with tempfile.NamedTemporaryFile(
                dir=target.parent,
                prefix=f".{target.name}.",
                suffix=".tmp",
                delete=False,
            ) as tmp_file:
                tmp_path = Path(tmp_file.name)
                tmp_file.write(payload)
            os.replace(tmp_path, target)
            tmp_path = None
            copied.append(str(target))
        except OSError as exc:
            if tmp_path is not None:
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
            print(f"note: skipped export to {target} ({exc})", file=sys.stderr)
    return copied


def main() -> int:
    root = Path(__file__).resolve().parent
    asset = root / ASSET_NAME

    try:
        info = validate_png(asset)
    except ValueError as exc:
        print(f"error: PNG validation failed: {exc}", file=sys.stderr)
        return 1

    copied = export_best_effort(asset, OUTPUT_TARGETS)
    print(
        f"ok: {asset.name} {info['width']}x{info['height']} "
        f"(bit_depth={info['bit_depth']}, color_type={info['color_type']}, "
        f"chunks={info['chunks']}, bytes={info['bytes']})"
    )
    if copied:
        print(f"exported: {', '.join(copied)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
