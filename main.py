"""Snowman Beach v5 entry validator and delivery entrypoint.

Pure-stdlib entrypoint that validates snowman-beach.png (PNG signature and
1024x1024 IHDR dimensions) and copies it to /output when available.
"""

from pathlib import Path
import shutil
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
ASSET_NAME = "snowman-beach.png"
OUTPUT_DIR = Path("/output")


def validate_png(path: Path) -> tuple[int, int]:
    """Validate PNG signature, 1024x1024 IHDR, chunk CRCs, IDAT, and IEND."""
    if not path.is_file():
        raise FileNotFoundError(f"Missing image asset: {path}")

    data = path.read_bytes()
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        raise ValueError("Invalid PNG file signature or truncated header")

    offset = 8
    width = height = 0
    saw_ihdr = False
    saw_idat = False
    saw_iend = False

    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("Truncated PNG chunk header")

        chunk_len = struct.unpack(">I", data[offset : offset + 4])[0]
        chunk_type = data[offset + 4 : offset + 8]
        chunk_end = offset + 8 + chunk_len
        crc_end = chunk_end + 4
        if crc_end > len(data):
            raise ValueError(f"Truncated PNG chunk {chunk_type!r}")

        payload = data[offset + 8 : chunk_end]
        stored_crc = struct.unpack(">I", data[chunk_end:crc_end])[0]
        computed_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        if stored_crc != computed_crc:
            raise ValueError(f"CRC mismatch in chunk {chunk_type!r}")

        if not saw_ihdr:
            if chunk_type != b"IHDR" or chunk_len != 13:
                raise ValueError(f"First chunk must be 13-byte IHDR, got {chunk_type!r}")
            width, height, bit_depth, color_type = struct.unpack(">IIBB", payload[:10])
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                raise ValueError(
                    f"Expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, got {width}x{height}"
                )
            if bit_depth not in (1, 2, 4, 8, 16) or color_type not in (0, 2, 3, 4, 6):
                raise ValueError(
                    f"Invalid PNG format (bit_depth={bit_depth}, color_type={color_type})"
                )
            saw_ihdr = True
        elif chunk_type == b"IDAT" and chunk_len > 0:
            saw_idat = True
        elif chunk_type == b"IEND":
            if chunk_len != 0:
                raise ValueError("IEND chunk must have zero length")
            saw_iend = True
            offset = crc_end
            break

        offset = crc_end

    if not (saw_ihdr and saw_idat and saw_iend):
        raise ValueError("Incomplete PNG structure (missing IHDR, IDAT, or IEND)")

    return width, height


def deliver_to_output(src: Path, output_dir: Path = OUTPUT_DIR) -> Path | None:
    """Best-effort copy of the validated asset to /output when present."""
    try:
        if not output_dir.is_dir():
            return None
        dest = output_dir / src.name
        if dest.resolve() != src.resolve():
            shutil.copyfile(src, dest)
        return dest
    except OSError:
        return None


def main() -> int:
    asset_path = Path(__file__).resolve().parent / ASSET_NAME
    width, height = validate_png(asset_path)
    delivered = deliver_to_output(asset_path)
    if delivered is not None:
        print(f"OK {ASSET_NAME} ({width}x{height}) -> {delivered}")
    else:
        print(f"OK {ASSET_NAME} ({width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
