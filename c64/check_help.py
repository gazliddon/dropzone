"""Check Gazm help against the definitions in both Dropzone editions."""
import json
import os
from pathlib import Path
import re
import sys
import subprocess
import tomllib

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent/'common'))
from tool_paths import executable
gazm = executable('GAZM','gazm-next/target/release/gazm')
meta = tomllib.loads((root/'project.toml').read_text(encoding="utf-8"))
names = {addr:k for k,addr in meta['names'].items()}
required = {r['name']:r['description'] for r in meta['ram'] if 'name' in r}
for r in meta['routines']:
    required[names[r['address']]] = r['summary']
for c in meta['comments']:
    if c['address'] in (0xb893,0xb894,0xb990,0xb8e4,0xb81e,0xb823,0xb824,0xb837,0xb841,0xb842,0xb8b6,0xb909,0xb8d0,0xb8ec,0x1b39):
        required[names[c['address']]]=c['text']
for table in ('object_type_first_index','object_type_capacity','object_type_end_index'):
    address=next(t['start'] for t in meta['tables'] if t['name']==table)
    required[table]=next(c['text'] for c in meta['comments'] if c['address']==address)
for folder in (root,root/'Archer-Maclean'):
    modules=re.findall(r'include "(src/\w+\.gazm)"',(folder/'modules.gazm').read_text(encoding="utf-8"))
    flat=(folder/'game.gazm').read_bytes()
    if not modules or b''.join((folder/m).read_bytes() for m in modules)!=flat:
        raise ValueError(f'{folder.name}: flat listing differs from modules')
    for label,expected in required.items():
        result=json.loads(subprocess.check_output([gazm,'explain',label,'--json'],cwd=folder))
        if not result['ok'] or expected not in result['markdown']:
            raise ValueError((folder.name,label,result))
    print(folder.name,len(required),'Gazm lookups passed')
