"""Lossless C64 hires and multicolour sprite import and export. Run from project root."""
import tiles
import argparse
from pathlib import Path
import shutil
import subprocess
import tomllib

palette = [bytes.fromhex(c) for c in ("101828", "40bfff", "fff2ba", "ff6848")]
magick = shutil.which("magick") or "/opt/homebrew/bin/magick"

def convert(*args, data=None):
    return subprocess.run([magick, *args], input=data, stdout=subprocess.PIPE, check=True).stdout

def export(path, block, size, bits=2):
    if path.exists():
        raise SystemExit(f"Refusing to replace {path}")
    colors = palette if bits==2 else [palette[0],palette[2]]
    pixels = b"".join(colors[(b >> shift) & ((1<<bits)-1)] for b in block for shift in range(8-bits,-1,-bits))
    convert("-size",size,"-depth","8","rgb:-","-strip","PNG8:"+str(path),data=pixels)

def encode(path, size, count, bits=2):
    colors = palette if bits==2 else [palette[0],palette[2]]
    per_byte = 8//bits
    if convert("identify","-format","%wx%h:%[opaque]",str(path)).strip().lower()!=f"{size}:true".encode():
        raise SystemExit(f"{path} must be {size} opaque pixels")
    raw = convert(str(path),"-depth","8","rgb:-")
    width = int(size.split("x")[0])
    result = bytearray(count)
    for i in range(count * per_byte):
        color = raw[i*3:i*3+3]
        if color not in colors:
            raise SystemExit(f"{path} pixel ({i%width},{i//width}) has unsupported colour #{color.hex()}")
        result[i//per_byte] |= colors.index(color) << (8-bits-bits*(i%per_byte))
    return result

parser = argparse.ArgumentParser()
parser.add_argument("action",choices=["export","build"])
parser.add_argument("dest",type=Path)
args = parser.parse_args()
image = Path("game.bin").read_bytes()
for table in tomllib.loads(Path("project.toml").read_text())["tables"]:
    if not table.get("incbin"):
        continue
    base, length, name = table["start"],table["length"],table["name"]
    if not name.isidentifier() or name in {"game","rebuilt","tail","packed"}:
        raise SystemExit(f"Reserved binary name {name}")
    args.dest.mkdir(exist_ok=True,parents=True)
    if args.action=="build" and Path("gfx/.raw-assets").exists():
        start=base-0x820
        if start<0 or length<1 or start+length>len(image):
            raise ValueError(f"Invalid image range for {name}")
        (args.dest/(name+".bin")).write_bytes(image[start:start+length])
        continue
    key = (base,length)
    if key in tiles.SHEETS or key==tiles.TERRAIN:
        chunk=tiles.convert_table(key,image[base-0x820:base-0x820+length],args.dest,args.action,export,encode)
        if args.action=="build":
            if len(chunk)!=length:
                raise ValueError(name)
            (args.dest/(name+".bin")).write_bytes(chunk)
        continue
    if (base,length) in {(0x18de,10),(0x9cc4,56)}:
        filename = "edge_patterns.png" if base==0x18de else "player_patches.png"
        size = f"4x{length}"
        if args.action=="export":
            export(args.dest/filename,image[base-0x820:base-0x820+length],size)
        elif name.isidentifier():
            (args.dest/(name+".bin")).write_bytes(encode(Path("gfx")/filename,size,length))
        else:
            raise SystemExit("Invalid patch name")
        continue
    if not name.isidentifier() or base%64 or length%64 or not 0x820<=base<base+length<=0x820+len(image):
        raise SystemExit(f"Invalid sprite table {name}")
    args.dest.mkdir(exist_ok=True,parents=True)
    bits = 1 if key in {(0x5500,384),(0x5b40,64)} else 2
    size = f"{24//bits}x21"
    chunk = bytearray()
    for addr in range(base,base+length,64):
        filename = f"sprite_{addr:04x}.png"
        block = image[addr-0x820:addr-0x820+64]
        if args.action=="export":
            export(args.dest/filename,block[:63],size,bits)
        else:
            chunk.extend(encode(Path("gfx")/filename,size,63,bits))
            chunk.append(block[63])
    if args.action=="build":
        (args.dest/(name+".bin")).write_bytes(chunk)
