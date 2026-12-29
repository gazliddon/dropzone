"""Run the local emu6502 cycle sweep and check the captured PAL timings."""
import csv
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'common'))
from tool_paths import sibling
here = Path(__file__).resolve().parent
with TemporaryDirectory() as folder:
    path = Path(folder)
    cargo = '[package]\nname="time-blit"\nversion="0.1.0"\nedition="2021"\n[dependencies]\n'
    for name in ['emu6502', 'emucore']:
        crate = sibling('crates/'+name)
        cargo += name + ' = { path = ' + json.dumps(str(crate),ensure_ascii=False) + ' }\n'
    (path / 'Cargo.toml').write_text(cargo,encoding="utf-8")
    (path / 'src').mkdir()
    (path / 'src/main.rs').write_bytes((here / 'column_cycles.rs').read_bytes())
    subprocess.run(['cargo','run','--offline','--quiet','--manifest-path',str(path/'Cargo.toml')],
                   cwd=here.parent,check=True)

with (here/'column-timing.csv').open() as f:
    rows = list(csv.reader(f))[1:]
assert len(rows)==240
for i,row in enumerate(rows):
    frame,left,tick,copy,clear,skip,cpu,y0,x0,y1,x1,elapsed=map(int,row)
    assert frame==i and copy+clear+skip==40
    assert cpu==1599+134*copy+83*clear
    assert elapsed==((y1-y0)*63+x1-x0)%(312*63) and elapsed>=cpu
print('240 PAL samples checked')
