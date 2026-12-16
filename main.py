"""Entrypoint for Snowman Beach v6 (make.fun visual bounty).

Validates the bundled 1024x1024 PNG artwork from raw bytes using only the
Python standard library, then exports a best-effort copy to /output without
failing on read-only filesystems or arbitrary working directories.
"""

import hashlib
from pathlib import Path
import struct
import sys
from typing import NamedTuple
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
ARTWORK_NAME = "snowman-beach.png"
DEFAULT_OUTPUT_DIR = Path("/output")
VALID_COLOR_TYPES = {0: "L", 2: "RGB", 3: "P", 4: "LA", 6: "RGBA"}
VALID_BIT_DEPTHS = {1, 2, 4, 8, 16}


class PngInfo(NamedTuple):
    width: int
    height: int
    bit_depth: int
    color_mode: str
    chunk_count: int
    sha256_short: str


def validate_png(data: bytes) -> PngInfo:
    """Validate PNG signature, IHDR dimensions, chunk CRCs, IDAT, and IEND from raw bytes."""
    if len(data) < 33:
        raise ValueError(f"PNG payload too short ({len(data)} bytes)")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("Invalid PNG file signature")

    offset = 8
    chunk_count = 0
    has_idat = False
    seen_iend = False
    width = height = bit_depth = 0
    color_mode = ""

    while offset < len(data):
        if seen_iend:
            raise ValueError("Unexpected trailing data after IEND chunk")
        if offset + 12 > len(data):
            raise ValueError(f"Truncated PNG chunk header at byte {offset}")

        chunk_len, chunk_type = struct.unpack(">I4s", data[offset : offset + 8])
        payload_start = offset + 8
        payload_end = payload_start + chunk_len
        crc_end = payload_end + 4
        if crc_end > len(data):
            raise ValueError(f"Truncated PNG chunk {chunk_type!r} at byte {offset}")

        payload = data[payload_start:payload_end]
        (stored_crc,) = struct.unpack(">I", data[payload_end:crc_end])
        computed_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        if computed_crc != stored_crc:
            raise ValueError(
                f"CRC mismatch in {chunk_type!r} chunk: "
                f"stored=0x{stored_crc:08x}, computed=0x{computed_crc:08x}"
            )

        if chunk_count == 0:
            if chunk_type != b"IHDR" or chunk_len != 13:
                raise ValueError(
                    f"First chunk must be 13-byte IHDR, got {chunk_type!r} ({chunk_len} bytes)"
                )
            width, height, bit_depth, color_type = struct.unpack(">IIBB", payload[:10])
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                raise ValueError(
                    f"Unexpected PNG dimensions {width}x{height}; "
                    f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
                )
            if bit_depth not in VALID_BIT_DEPTHS or color_type not in VALID_COLOR_TYPES:
                raise ValueError(
                    f"Unsupported PNG header format: bit_depth={bit_depth}, color_type={color_type}"
                )
            color_mode = VALID_COLOR_TYPES[color_type]
        elif chunk_type == b"IDAT" and chunk_len > 0:
            has_idat = True
        elif chunk_type == b"IEND":
            if chunk_len != 0:
                raise ValueError(f"IEND chunk must be empty, got {chunk_len} bytes")
            seen_iend = True

        chunk_count += 1
        offset = crc_end

    if not has_idat:
        raise ValueError("PNG contains no image data (missing IDAT chunk)")
    if not seen_iend:
        raise ValueError("PNG is incomplete (missing IEND chunk)")

    return PngInfo(
        width=width,
        height=height,
        bit_depth=bit_depth,
        color_mode=color_mode,
        chunk_count=chunk_count,
        sha256_short=hashlib.sha256(data).hexdigest()[:12],
    )


def export_best_effort(data: bytes, output_dir: Path = DEFAULT_OUTPUT_DIR) -> Path | None:
    """Copy PNG bytes to output_dir, ignoring OSError on read-only environments."""
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        destination = output_dir / ARTWORK_NAME
        destination.write_bytes(data)
        return destination
    except OSError:
        return None


def main() -> int:
    artwork_path = Path(__file__).resolve().parent / ARTWORK_NAME
    try:
        raw_bytes = artwork_path.read_bytes()
        info = validate_png(raw_bytes)
    except (OSError, ValueError) as exc:
        print(f"Validation failed for {artwork_path}: {exc}", file=sys.stderr)
        return 1

    exported = export_best_effort(raw_bytes)
    status = (
        f"exported to {exported}"
        if exported is not None
        else "export skipped (read-only/unavailable /output)"
    )
    print(
        f"OK: {artwork_path.name} "
        f"({info.width}x{info.height} {info.color_mode} {info.bit_depth}-bit, "
        f"{info.chunk_count} chunks CRC-OK, {len(raw_bytes)} bytes, sha256:{info.sha256_short}) "
        f"— {status}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
