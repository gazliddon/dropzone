"""Replay the isolated CPU tests with the installed Gazm MCP server."""
import json
from pathlib import Path
import subprocess

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'common'))
from tool_paths import executable
server = executable('GAZM_MCP', 'gazm-reverse/target/release/gazm-mcp')
project = Path(__file__).resolve().parents[1]
proc = subprocess.Popen([server,project,"0820"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,encoding="utf-8")
seq = 0
def rpc(method,params,notify=False):
    global seq
    seq += 1
    msg = dict(jsonrpc="2.0",method=method,params=params)
    if not notify:
        msg["id"] = seq
    print(json.dumps(msg),file=proc.stdin,flush=True)
    if not notify:
        return json.loads(proc.stdout.readline())["result"]

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="title-tests",version="1")))
rpc("notifications/initialized",{},True)
cases = []
def case(name,start,stop,seed,expected,**regs):
    probe = dict(start=start,stop=stop,initial=[dict(address=a,value=v) for a,v in seed.items()],
                 watch=list(expected),steps=4096,**regs)
    cases.append(dict(id=name,probe=probe,expected=list(expected.values())))
def run():
    report = {}
    for i in range(0,len(cases),512):
        group=cases[i:i+512]
        r=rpc("tools/call",dict(name="probe_batch",arguments=dict(cases=group)))
        if r.get("isError"):
            raise RuntimeError(r["content"][0]["text"])
        data=json.loads(r["content"][0]["text"])
        if data["failed"] or data["passed"]!=len(group):
            raise AssertionError(data["results"][:2])
        for c in group:
            kind=c["id"].split("-")[0]
            report[kind]=report.get(kind,0)+1
    print(json.dumps(dict(groups=report,passed=sum(report.values())),indent=2))

image=(project/'game.bin').read_bytes()
def byte(addr):return image[addr-0x820]
def addr(a):return f"${a:04x}"

# All six windows, both ends of each copy, for every step of the slide.
for remaining in range(0,161,2):
    post=max(0,remaining-2)
    seed={"$b908":remaining}
    expected={"$b908":post}
    for row in range(6):
        offset=(post if row%2 else 160-post)//4
        for col in (0,39):
            goal=addr(0xf230+80*row+col)
            marker=10+row+col
            seed[addr(0x44c8+row*80+offset+col)]=marker
            seed[goal]=222
            expected[goal]=marker if remaining else 222
    case(f"slide-{remaining}","81cb","821c",seed,expected)

# Test every seam in the alternating split and its terminal state.
for step in range(41):
    seed={"$b908":step}
    expected={"$b908":min(40,step+1)}
    for row in range(4):
        base=0xf028+row*40
        for c in (0,1,19,20,38,39):
            seed[addr(base+c)]=c+1
        for c in (0,19,20,39):
            expected[addr(base+c)]=((1,20,21,40) if step==40 else
                    (1,20,20,39) if step%2 else (2,0,21,40))[(0,19,20,39).index(c)]
    case(f"split-{step}","8dc4","8ddb",seed,expected)

# Sweep the entire byte counter. A frame is 18 tile IDs for nine pairs.
for tick in range(256):
    for moving in (0,1):
        seed={"frame_tick":tick,"$b908":moving}
        expected={}
        for j in range(18):
            row,col=divmod(j,6)
            a=addr((0x4518 if moving else 0xf280)+160*row+byte(0x88c9+col))
            seed[a]=42
            expected[a]=42 if tick%4 else byte(0x887d+18*((tick//4)%4)+j)
        case(f"legend-{tick}-{moving}","88f6","8944",seed,expected)

# Enter just after integration to isolate the impact decision.
for speed in range(256):
    seed={"object_y[125]":21,"object_y_fraction[125]":88,"object_y_speed[125]":speed,
          "object_y_direction[125]":0,"$b910":0}
    expected={"object_y_speed[125]":0 if speed<64 else (speed>>1)&252,
              "object_y_direction[125]":int(speed>=64),"object_y_fraction[125]":0,
              "$b910":int(speed<64)}
    case(f"bounce-{speed}","8d50","8d8d",seed,expected,y=125)
for start in range(22):
    expected={}
    for row in range(4):
        for col in (0,1,19,39):
            expected[addr(0xf000+40*(start+row)+col)]=1+col*4+row
    case(f"logo-{start}","8328","836d",{"$f67d":start},expected)
for fire in (0,1):
    for left in range(0,161,2):
        case(f"fire-{left}-{fire}","814a","8177" if not fire else ("8154" if not left else "8152"),
             {"fire_input":fire,"$b908":left},{})
# Validate all 1,280 source bytes against the column layout used by the PNG converter.
# Normal full-size rendering calls this for rows 0..30. Test row 31 separately as well.
for y in range(32):
    for half in range(2):
        expected={addr(0xe808+32*c+y):byte(0xab00+32*c+y) for c in range(20*half,20*half+20)}
        case(f"scanline-{y}-{half}","8393","841f",{},expected,x=y,y=y)

for step in range(1,18):
    for fraction in (0,step*8-1,step*8,255):
        value=step*256+fraction-step*8
        done=value<256
        if done:value=257
        case(f"scale-{step}-{fraction}","8259","8281",
             {"b904":step,"b905":fraction,"b90a":0},
             {"b904":value>>8,"b905":value&255,"b90a":int(done)})
for char in range(0x50,0x80):
    for column in range(3):
        expected={addr(0xe000+3*j+column):byte(0x4001+char*8+j) for j in range(8)}
        case(f"heading-{char}-{column}","85a2","85fc",
             {"b96d":char,"b96e":0,"b96f":column,"b970":128},expected)
try:
    run()
finally:
    proc.stdin.close()
    proc.wait()
