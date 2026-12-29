"""Prove one shared source block against both independent game images."""
from pathlib import Path
import sys, subprocess, tempfile, shutil
if not __debug__:
    raise SystemExit("Keep comparison assertions enabled")
root=Path(__file__).resolve().parent
c64=root.parent/'c64'
sys.path.insert(0, str(root.parent/'common'))
from tool_paths import executable
gazm=executable('GAZM','gazm-next/target/release/gazm')
analysis=executable('ANALYSIS','gazm-reverse/target/debug/gazm-analysis')
def run(*cmd,**kw):
    return subprocess.check_output(cmd,**kw)
disk=root/'original.atr'
assert run(analysis,'--atr',disk,'13','128')+run(analysis,'--atr',disk,'191','150')==(root/'game.bin').read_bytes()
with (root/'analysis.log').open('wb') as err:
    listing=run(analysis,root/'project.toml',root/'game.bin','3000',stderr=err).decode()
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    for f in ('main.gazm','gazm.toml'):
        shutil.copy(root/f,d)
    (d/'game.gazm').write_text(listing,encoding="utf-8",newline="\n")
    run(gazm,'build',cwd=d)
    image=(root/'game.bin').read_bytes()
    assert (d/'rebuilt.bin').read_bytes()==image
    (root/'game.gazm').write_text(listing,encoding="utf-8",newline="\n")
    shutil.copy(d/'rebuilt.bin',root)
    # Preserve the boot loader, skipped sectors and disk tail verbatim.
    original=disk.read_bytes()
    rebuilt=bytearray(original)
    assembled=(d/'rebuilt.bin').read_bytes()
    for sector,chunk in [(13,assembled[:0x4000]),(191,assembled[0x4000:])]:
        offset=16+(sector-1)*128
        rebuilt[offset:offset+len(chunk)]=chunk
    assert rebuilt==original
    (root/'rebuilt.atr').write_bytes(rebuilt)
    shutil.copy(root.parent/'common/dispatch.gazm',d)
    states=[l for l in (c64/'game.gazm').read_text(encoding="utf-8").splitlines() if l.startswith('STATE_') and ' equ ' in l]
    assert len(states)==7
    for project,pc,origin in [(root,0x3045,0x3000),(c64,0x0874,0x820)]:
        source=(project/'game.gazm').read_text(encoding="utf-8")
        start=source.index('\ndispatch_state:\n')
        end=source.index('    jmp wait_while_paused',start)+len('    jmp wait_while_paused')
        if project==c64:
            for f in c64.glob('*.bin'):
                if f.name not in ('rebuilt.bin','game.bin'):shutil.copy(f,d)
        else:
            source='\n'.join(states)+'\n'+source
            start=source.index('\ndispatch_state:\n')
            end=source.index('    jmp wait_while_paused',start)+len('    jmp wait_while_paused')
        (d/'game.gazm').write_text(source[:start]+'\n    include "dispatch.gazm"\n'+source[end:],encoding='utf-8',newline='\n')
        reference=(project/'game.bin').read_bytes()
        (d/'main.gazm').write_text(f'    include "game.gazm"\n    writebin "shared.bin",${origin:04x},${len(reference):04x}\n')
        (d/'shared.bin').unlink(missing_ok=True)
        run(gazm,'build',cwd=d)
        assert (d/'shared.bin').read_bytes()==reference
        print(project.name,hex(pc),'83-byte dispatcher, full image verified',len(reference))
