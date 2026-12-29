"""Generate both projects in a new directory, with release-checked user inputs."""
import argparse,hashlib,os,shutil,subprocess,sys,tempfile
from pathlib import Path
if not __debug__: raise SystemExit('Enable verification by running without -O')
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('disk64',type=Path)
parser.add_argument('disk8',type=Path)
parser.add_argument('--out',type=Path,default=root/'build')
parser.add_argument('--raw-assets',action='store_true',help='Extract binary chunks directly without generating PNGs')
args=parser.parse_args()
out=args.out.resolve()
def check(p,expected):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected: raise SystemExit(f'Unexpected release: {p}')
check(args.disk64,'f5ae0951f00baf1e54fad9a61648c8a0c0172cc8939afd17e2d447b36688e42d')
check(args.disk8,'7dd67e51ca92bb0d82c34d0613c6c3417de7bf563ed5e89686fc391dc0ba0362')
if out.exists(): raise SystemExit('Choose an unused --out directory. Existing work is preserved.')
env=os.environ.copy()
env['PYTHONUTF8']='1'
from common.tool_paths import executable
for name,path in [('GAZM','gazm-next/target/release/gazm'),('ANALYSIS','gazm-reverse/target/debug/gazm-6502')]:
    env[name]=str(executable(name,path))
def run(*cmd,cwd=root):
    subprocess.run(cmd,cwd=cwd,env=env,check=True)
out.parent.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(dir=out.parent) as stage:
    d=Path(stage)/'project'
    c=d/'c64'
    a=d/'atari'
    for sub in ('atari','c64','common'):
        shutil.copytree(root/sub,d/sub,ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if (root/'.tools').is_dir():
        try:
            cache=os.path.relpath(root/'.tools',out/'common')
        except ValueError:  # Different Windows drives.
            cache=str(root/'.tools')
        (d/'common'/'.tool-cache').write_text(cache,encoding='utf-8')
    prg=subprocess.check_output([env['ANALYSIS'],'--d64',args.disk64,'DROP ZONE  [TDB]'])
    if len(prg)!=44916 or not prg.startswith(bytes.fromhex('01 08 0f 08 cf 07 9e 32 30 36 35')):
        raise SystemExit('Unexpected TDB loader')
    (c/'disk.prg').write_bytes(prg)
    ram=subprocess.check_output([env['ANALYSIS'],'--unpack-prg',c/'disk.prg',root/'loader/unpack.toml'])
    if len(ram)!=65536:
        raise SystemExit('Expected 64 KiB after the TDB loader')
    (c/'game.bin').write_bytes(ram[0x820:0xbf00])
    (c/'unpacked-0801-cfff.bin').write_bytes(ram[0x801:0xd000])
    shutil.copy(args.disk64,c/'original.d64')
    # Recover the unpacked tail from the original RLE stream, before loader edits.
    stream=(c/'disk.prg').read_bytes()[33:0xb6b0-0x7ff]
    runs={int(addr,16):int(size) for addr,size in (line.split() for line in (c/'runs.txt').read_text().splitlines())}
    data=bytearray()
    i=0
    while i<len(stream):
        n=runs.get(len(data)+0x820)
        if n:
            if stream[i+1:i+3]!=bytes([n%256,123]): raise ValueError('RLE mismatch')
            data.extend(bytes([stream[i]])*n)
            i+=3
        else:
            data.append(stream[i])
            i+=1
    if len(data)!=0xd001-0x820: raise ValueError('Unexpected C64 unpacked size')
    (c/'tail.bin').write_bytes(data[0xbf00-0x820:])
    if not args.raw_assets and shutil.which('magick'):
        run(sys.executable,'-B','gfx/sprites.py','export','gfx',cwd=c)
    else:
        print('Using original binary graphics. Install ImageMagick 7 for editable PNGs.',flush=True)
        (c/'gfx/.raw-assets').touch()
    run(sys.executable,'rebuild.py',cwd=c)
    shutil.copy(args.disk8,a/'original.atr')
    run(sys.executable,'extract.py',cwd=a)
    run(sys.executable,'compare.py',cwd=a)
    d.rename(out)
print('Verified both ports in',out)
