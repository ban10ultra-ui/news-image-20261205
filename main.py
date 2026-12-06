"""Entry program: check entry.png, then publish a byte-exact copy.

Standard library only; no network access. The image beside this file
must be a complete PNG of at most 1024x1024 pixels and at most
1048576 bytes (1 MiB). Every chunk is walked and its CRC32 verified,
the IHDR dimensions are read, the stream must end with an empty IEND
chunk, and no bytes may follow it. The copy is written to the output
directory (MAKEFUN_OUTPUT_DIR if set, else /output when present,
else ./output), then read back and compared byte-for-byte with the
source. Any failure exits nonzero with a clear message.
"""
import os
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def reject(message):
    print(f"entry.png rejected: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_png(data):
    """Validate the PNG byte stream; return (width, height)."""
    if len(data) > MAX_BYTES:
        reject(f"{len(data)} bytes exceeds the {MAX_BYTES}-byte cap")
    if not data.startswith(SIGNATURE):
        reject("missing PNG signature")
    pos = len(SIGNATURE)
    width = height = None
    seen_iend = False
    chunk_index = 0
    while pos < len(data):
        if pos + 8 > len(data):
            reject("truncated chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        body_end = pos + 8 + length
        if body_end + 4 > len(data):
            reject(f"chunk {ctype!r} overruns the file")
        payload = data[pos + 8:body_end]
        stored_crc = struct.unpack(">I", data[body_end:body_end + 4])[0]
        if zlib.crc32(ctype + payload) & 0xFFFFFFFF != stored_crc:
            reject(f"CRC32 mismatch in chunk {ctype!r}")
        if chunk_index == 0 and ctype != b"IHDR":
            reject("first chunk is not IHDR")
        chunk_index += 1
        if ctype == b"IHDR":
            if length != 13:
                reject("IHDR length is not 13")
            width, height = struct.unpack(">II", payload[:8])
            if width == 0 or height == 0:
                reject("IHDR has a zero dimension")
            if width > MAX_SIDE or height > MAX_SIDE:
                reject(f"IHDR size {width}x{height} exceeds "
                       f"{MAX_SIDE}x{MAX_SIDE}")
        if ctype == b"IEND":
            if length != 0:
                reject("IEND chunk is not empty")
            seen_iend = True
            pos = body_end + 4
            break
        pos = body_end + 4
    if not seen_iend:
        reject("no IEND chunk found")
    if pos != len(data):
        reject("trailing bytes after IEND")
    return width, height


def destination():
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir) / "entry.png"
    if Path("/output").is_dir():
        return Path("/output/entry.png")
    return HERE / "output" / "entry.png"


def main():
    source = HERE / "entry.png"
    if not source.is_file():
        reject("entry.png not found beside main.py")
    data = source.read_bytes()
    width, height = parse_png(data)
    target = destination()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    if target.read_bytes() != data:
        reject("written bytes differ from the source image")
    print(f"entry.png OK: {width}x{height}, {len(data)} bytes -> {target}")


if __name__ == "__main__":
    main()
