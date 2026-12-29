"""Check the assembled credit change and put the new PRG into a copy of the disk."""
from pathlib import Path
import hashlib
import sys

out = Path(sys.argv[1])
old = b"THE@DISKBUSTERS"
new = b"ARCHER@MACLEAN@"
def replace_once(data):
    if data.count(old) != 1 or len(old) != len(new):
        raise ValueError("Expected exactly one original credit in the TDB image")
    return data.replace(old,new)

ram = Path("game.bin").read_bytes()
if ram.index(old) != 0x3ad7-0x820:
    raise ValueError("Unexpected credit address")
if (out/"rebuilt.bin").read_bytes() != replace_once(ram):
    raise ValueError("Unexpected game bytes outside the approved credit change")
if (out/"Dropzone.prg").read_bytes() != replace_once((out.parent/"Dropzone.prg").read_bytes()):
    raise ValueError("Unexpected change in direct PRG")
prg = Path("disk.prg").read_bytes()
rebuilt = (out/"rebuilt-disk.prg").read_bytes()
if rebuilt != replace_once(prg):
    raise ValueError("Unexpected change in packed program")
disk = bytearray(Path("original.d64").read_bytes())
def offset(track,sector):
    counts = [21]*17 + [19]*7 + [18]*6 + [17]*5
    if not 1 <= track <= 35 or sector >= counts[track-1]:
        raise ValueError("Invalid disk sector")
    return (sum(counts[:track-1])+sector)*256
start = offset(18,1)
track,sector = disk[start+3:start+5]
pos = 0
seen = set()
while track:
    i = offset(track,sector)
    if i in seen:
        raise ValueError("Cyclic PRG chain")
    seen.add(i)
    track,sector = disk[i:i+2]
    size = 254 if track else sector-1
    if size < 0 or disk[i+2:i+2+size] != prg[pos:pos+size]:
        raise ValueError("PRG does not match original disk")
    disk[i+2:i+2+size] = rebuilt[pos:pos+size]
    pos += size
if pos != len(prg) or disk != replace_once(Path("original.d64").read_bytes()):
    raise ValueError("Disk verification failed")
(out/"Dropzone.d64").write_bytes(disk)
files = ["Dropzone.d64","Dropzone.prg","rebuilt-disk.prg","rebuilt.bin"]
(out/"SHA256SUMS").write_text("".join(hashlib.sha256((out/f).read_bytes()).hexdigest()+"  "+f+"\n" for f in files))
