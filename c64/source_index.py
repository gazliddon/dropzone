"""Check the module listing against game.gazm and link each module in image order."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
paths = re.findall(r'^    include "(src/\w+\.gazm)"$', (root / "modules.gazm").read_text(encoding="utf-8"), re.M)
chunks = [(root / name).read_bytes() for name in paths]
if not paths or b"".join(chunks) != (root / "game.gazm").read_bytes():
    raise SystemExit("Module order or contents differ from game.gazm")
lines = [
    "# Dropzone source",
    "",
    "Start with [the main loop](src/main.gazm) and [frame interrupts](src/interrupts.gazm). "
    "The [include list](modules.gazm) follows the original address order. "
    "Each link in the last column opens the corresponding section of the [single-file listing](game.gazm).",
    "",
    "Build from this directory with `gazm build` or `gazm build launch.toml`. "
    "A project rebuild regenerates these files. Keep lasting changes in the project metadata and editable assets.",
    "",
    "| Module | First global label | Listing lines |",
    "| --- | --- | ---: |",
]
start = 1
for name, chunk in zip(paths, chunks):
    text = chunk.decode()
    label = re.search(r"^(\w+):$", text, re.M)
    end = start + len(text.splitlines()) - 1
    lines.append(f"| [{Path(name).stem}]({name}) | `{label[1] if label else 'equates'}` | [{start}–{end}](game.gazm#L{start}) |")
    start = end + 1
(root / "Source.md").write_text("\n".join(lines) + "\n",encoding="utf-8",newline="\n")
