"""Check PAL event ordering and render an offline viewer from a monitor capture."""
import json, sys
from pathlib import Path

here = Path(__file__).resolve().parent
data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else here/'raster-modes.json').read_text())
ram = bytes(0x820)+(here.parent/'game.bin').read_bytes()
chains = {
    'Intro':[40,70], 'Legend':[16,90,134,240], 'Bounce':[40,78,232],
    'Split':[40,78,212], 'Rankings':[40,78,212], 'Initials':[40],
    'Play':[25,90,130,138,178,186,194,202,210,220,224,240,248]}
chains['Wave start']=chains['Play']
for mode, chain in chains.items():
    events=data[mode]
    irq=[e['line'] for e in events if e['event']=='dispatch']
    if mode=='Wave start': irq=irq[1:] # first dispatch can be pending on entry
    start=chain.index(irq[0])
    assert len(irq)>=2*len(chain)
    assert all(line==chain[(start+i)%len(chain)] for i,line in enumerate(irq)), mode
    for e in events:
        if e['event'].startswith('$'):
            pc=int(e['pc'],16)
            assert ram[pc] in [0x8c,0x8d,0x8e]
            assert int.from_bytes(ram[pc+1:pc+3],'little')==int(e['event'][1:5],16)
    if mode in ('Play','Wave start'):
        assert sum(e['event']=='$D012 = $DF' for e in events)==3
        for i,e in enumerate(events):
            if e['event']!='update':continue
            tail=events[i+1:]
            enabled=next(x for x in tail if x['event']=='interruptible')
            done=next(x for x in tail if x['event']=='return')
            assert enabled['tick']==done['tick']==(e['tick']+1)%256
            if mode=='Play':
                obj=next(x for x in tail if x['event']=='objects')
                assert done['play']==obj['play']==obj['objects']+1
                assert tail.index(enabled)<tail.index(done)<tail.index(obj)
    if mode=='Initials':
        masks=[e for e in events if e['event'].startswith('$D015')][9:]
        assert len(masks)==27
        for i,e in enumerate(masks):
            assert int(e['event'][-2:],16)==ram[0x9122+i%9]
            assert e['line']>ram[0x9119+i%9]
print(sum(map(len,data.values())), 'events checked')
template=(here/'raster.html.in').read_text()
(here.parent/'Raster.html').write_text(template.replace('CAPTURE_JSON',json.dumps(data,separators=(',',':'))))
