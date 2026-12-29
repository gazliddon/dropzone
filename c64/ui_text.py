"""Emit readable FCC statements from the two verified UI ranges of this release."""
from pathlib import Path
import re
import sys
import tomllib

source = Path(sys.argv[1])
image = Path("game.bin").read_bytes()
strings = tomllib.loads(Path("ui-text.toml").read_text(encoding="utf-8"))["strings"]
project = tomllib.loads(Path("project.toml").read_text(encoding="utf-8"))
if "--original-credit" in sys.argv:
    strings["3AD0"] = image[0x3ad0-0x820:0x3ae9-0x820].decode("ascii").replace("@"," ")
labels = {t["name"]+":": t["start"] for t in project["tables"]}
ranges = [(0x39cc,0x3c2f),(0x84a7,0x84d6)]
letters = rb"[A-Z@0-9]+"
substitutions = {}
for start, end in ranges:
    for match in re.finditer(letters, image[start-0x820:end-0x820]):
        addr = start + match.start()
        value = strings.pop(f"{addr:04X}", "")
        if not re.fullmatch("[A-Z0-9 ]+",value) or len(value)!=len(match[0]):
            raise SystemExit(f"UI text at ${addr:04X} needs exactly {len(match[0])} uppercase letters, spaces or digits")
        for i, char in enumerate(value):
            substitutions[addr+i] = char
if strings:
    raise SystemExit(f"Unknown text addresses {list(strings)}")

out = []
pending = bytearray()
pc = None
def flush():
    global pc
    if not pending:
        return
    if image[pc-0x820:pc-0x820+len(pending)] != pending:
        raise SystemExit(f"Unexpected source data at ${pc:04X}")
    for part in re.finditer(rb"[A-Z@0-9]+|[^A-Z@0-9]+",pending):
        if re.fullmatch(letters,part[0]):
            value = "".join(substitutions.pop(pc+i) for i in range(part.start(),part.end()))
            out.append(f'    fcc "{value.replace(" ","@")}"')
        else:
            out.append("    db "+",".join(f"${v:02x}" for v in part[0]))
    pc += len(pending)
    pending.clear()

for line in source.read_text(encoding="utf-8").splitlines():
    if pc is not None and line.startswith("    db "):
        pending.extend(int(tok[1:],16) for tok in line[7:].split(","))
        continue
    flush()
    if line in labels:
        pc = labels[line]
    if pc is not None and not any(lo<=pc<hi for lo,hi in ranges):
        pc = None
    out.append(line)
flush()
if substitutions:
    raise SystemExit(f"Missing assembly for UI text at ${min(substitutions):04X}")
source.write_text("\n".join(out)+"\n", encoding="utf-8", newline="\n")
