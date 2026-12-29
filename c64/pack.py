"""Reapply this TDB release's original backward RLE layout."""
from pathlib import Path

data = bytearray(Path("rebuilt.bin").read_bytes() + Path("tail.bin").read_bytes())
origin = 0x820
if len(data) != 0xd001 - origin:
    raise ValueError("Expected $0820 through $D000")
# Loader restores the literal escape bytes after unpacking.
for addr in (0x9e4,0xc00,0x1ec0,0x1ec4,0x1ee3,0x1ee7,0x2890,0x438f,
             0x5564,0x92e5,0x92ec,0x92fe,0x93c7):
    if data[addr-origin] != 0x7b:
        raise ValueError(f"Loader patch changed at ${addr:04x}")
    data[addr-origin] = 0
out = bytearray()
cursor = 0
for line in Path("runs.txt").read_text().splitlines():
    addr, length = line.split()
    start, n = int(addr, 16) - origin, int(length)
    if not (cursor <= start and 1 <= n <= 256 and start+n <= len(data)):
        raise ValueError(line)
    if data[start:start+n] != bytes([data[start]]) * n:
        raise ValueError(f"Run changed at ${addr}")
    out.extend(data[cursor:start])
    out.extend((data[start], n & 255, 0x7b))
    cursor = start+n
out.extend(data[cursor:])
if len(out) != 0xb6b0-origin or 0x7b in data:
    raise ValueError("Unexpected stream length or new literal escape")
Path("packed.bin").write_bytes(out)
