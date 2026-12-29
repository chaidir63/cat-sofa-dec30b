"""The Cushion Did It Itself"""

import hashlib
import os
import shutil
import struct
import sys

ENTRY_NAME = "entry.png"
EXPECTED_SHA256 = "5ba83f5360c52c7cf5800c46dd05d2595bb2f4d381e479bbf278f0dce9b97e68"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_SIZE = 1048576

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def resolve_output_dir() -> str:
    """Return the first writable directory to use for the output."""
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir is not None:
        return output_dir
    for candidate in ("/output", "./output"):
        try:
            os.makedirs(candidate, exist_ok=True)
            return candidate
        except OSError:
            continue
    sys.exit(
        f"ERROR: no writable output directory found; tried "
        f"'MAKEFUN_OUTPUT_DIR', /output, ./output"
    )


def verify_png(path: str) -> None:
    with open(path, "rb") as f:
        data = f.read()

    if len(data) > MAX_SIZE:
        sys.exit(
            f"ERROR: {path} exceeds maximum size of {MAX_SIZE} bytes "
            f"(found {len(data)})"
        )

    if data[:8] != PNG_SIGNATURE:
        sys.exit(
            f"ERROR: {path} does not have a valid PNG signature "
            f"(got {data[:8]!r})"
        )

    # Parse IHDR to verify dimensions
    # PNG sig is 8 bytes, then chunks: 4(len)+4(type)+data+4(crc)
    offset = 8
    chunk_type = data[offset + 4:offset + 8]
    if chunk_type != b"IHDR":
        sys.exit(
            f"ERROR: first chunk in {path} is {chunk_type!r}, expected IHDR"
        )

    width, height = struct.unpack(">II", data[offset + 8:offset + 16])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        sys.exit(
            f"ERROR: {path} dimensions are {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    sha = hashlib.sha256(data).hexdigest()
    if sha != EXPECTED_SHA256:
        sys.exit(
            f"ERROR: sha256 of {path} is {sha}, "
            f"expected {EXPECTED_SHA256}"
        )


def copy_entry(src: str) -> str:
    dst_dir = resolve_output_dir()
    dst = os.path.join(dst_dir, ENTRY_NAME)
    shutil.copy2(src, dst)
    return dst


def main() -> None:
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), ENTRY_NAME)
    if not os.path.isfile(src):
        sys.exit(f"ERROR: {src} not found")

    verify_png(src)
    dst = copy_entry(src)
    print(f"Copied to {dst}")


if __name__ == "__main__":
    main()
