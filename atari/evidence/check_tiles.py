"""Probe the Atari object renderer at the same seam used by the C64."""
from rpc import call,proc
cases=[]
def add(name,start,stop,seed,want):
    fmt=lambda a:f"{a:04x}"
    probe=dict(start=start,stop=stop,y=3,steps=160,
               initial=[dict(address=fmt(a),value=v) for a,v in seed.items()],
               watch=list(map(fmt,want)))
    cases.append(dict(id=name,probe=probe,expected=list(want.values())))
for x in range(4):
    for y in range(4):
        for col in (5,40):
            for moved in (0,1):
                dest=213 if col==5 else col
                pose=16*y+4*x
                add(f'pose-{x}-{y}-{col}-{moved}','5179','51dd',
                    {0x2003:col,0xc6:208,0x2203:6,0x2083:64*x,0x2283:64*y,
                     0x2403:dest-moved,0x2483:14,0x2503:pose,0xc0:99},
                    {0xbb:dest-moved,0xbc:14,0xbd:dest,0xbe:14,0x2503:pose,0xc0:3*moved})
for mask in range(16):
    seed={0xb9:0,0xba:0x18,0xbd:20,0xbe:10,0xc2:3,0x2503:0,0x2583:0x40}
    want={0x2583:0xc0}
    for j,a in enumerate([0xa14,0xa15,0xb15,0xb14]):
        seed[a]=99
        seed[0x1800+j]=j+1 if mask>>j&1 else 0
        want[a]=seed[0x1800+j] or 99
    add(f'draw-{mask}','5051','5089',seed,want)
try:
    result=call('probe_batch',cases=cases)
    print(str(result)[:400])
    if result['passed']!=len(cases):raise SystemExit(1)
finally:
    proc.stdin.close()
    proc.wait()
