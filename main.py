"""Front-page publisher: validate day.png thoroughly, then ship it."""
import hashlib
import os
import shutil
import struct
import zlib
from pathlib import Path

MAGIC = b"\x89PNG\r\n\x1a\n"
LIMIT = 1_048_576

def fail(msg):
    raise SystemExit(f"stopped: {msg}")

def scan(blob):
    # Walk each chunk in order, trusting nothing until its CRC checks out.
    if blob[:8] != MAGIC:
        fail("bad PNG signature")
    pos, names, dims = 8, [], None
    while pos < len(blob):
        if pos + 8 > len(blob):
            fail("truncated chunk header")
        (size,) = struct.unpack(">I", blob[pos:pos + 4])
        kind = blob[pos + 4:pos + 8]
        end = pos + 8 + size
        if end + 4 > len(blob):
            fail("truncated chunk body")
        data = blob[pos + 8:end]
        (crc,) = struct.unpack(">I", blob[end:end + 4])
        if zlib.crc32(kind + data) & 0xFFFFFFFF != crc:
            fail(f"CRC failed for chunk {kind!r}")
        names.append(kind.decode())
        if len(names) == 1:
            if kind != b"IHDR":
                fail("first chunk is not IHDR")
            dims = struct.unpack(">II", data[:8])
            if dims != (1024, 1024):
                fail(f"need 1024x1024, found {dims[0]}x{dims[1]}")
        pos = end + 4
        if kind == b"IEND":
            return names, dims
    fail("missing terminating IEND chunk")

def main():
    src = Path(__file__).resolve().parent / "day.png"
    if not src.is_file():
        fail(f"cannot find artwork at {src}")
    blob = src.read_bytes()
    if len(blob) > LIMIT:
        fail(f"{len(blob)} bytes exceeds the {LIMIT} byte limit")
    names, (w, h) = scan(blob)
    out_env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_env:
        fail("MAKEFUN_OUTPUT_DIR is unset")
    out = Path(out_env)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / "entry.png"
    shutil.copyfile(src, dest)
    digest = hashlib.sha256(blob).hexdigest()
    check = hashlib.sha256(dest.read_bytes()).hexdigest()
    if check != digest:
        fail(f"post-copy check failed: copied sha256 {check} != source {digest}")
    print(f"summary: chunks={','.join(names)} size={w}x{h} bytes={len(blob)} sha256={digest} verified=yes -> {dest}")

if __name__ == "__main__":
    main()
