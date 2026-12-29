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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="sid-tests",version="1")))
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

# Exercise the actual frame dispatcher. SID registers here are RAM shadows
# for checking CPU stores. No analogue output or SID readback is simulated.
limits=[27,12,37,23,12,8,18,32,21,21,9,6,6,4,6,39]
def phase(i):
    return f"effect_phase[{i}]"

def setup(phases,tick=0,previous=128):
    return {"game_state":1,"frame_tick":tick,"$b900":previous,"$b8fa":99,
            **{phase(i):phases.get(i,240) for i in range(16)}}

def update(name,seed,expected):
    case(name,"$4092","$4119",seed,expected)

for i,limit in enumerate(limits):
    # Check every valid phase on odd and even ticks. Hold a pending request
    # behind the selected effect and observe the whole table after one tick.
    for pos in range(limit+1):
        for tick in (0,1):
            seed=setup({j:(pos if j==i else 3) for j in range(i,16)},tick)
            seed[phase(16)]=57
            hold=i in (1,4,11,12,13) and tick==1
            reset=(i==7 and pos==0) or (pos==limit and not hold)
            expected={phase(j):seed[phase(j)] for j in range(17)}
            expected["$b8fa"]=i
            expected["$b900"]=128 if i==7 and pos==0 else i
            if reset:
                expected.update({phase(j):240 for j in range(i,16)})
                expected.update({"$d404":0,"$d40b":0})
            elif not hold and i!=7:
                expected[phase(i)]+=1
            update(f"clock-{i}-{pos}-{tick}",seed,expected)
    for j in range(i+1,16):
        seed=setup({i:1,j:2},previous=j)
        update(f"preempt-{i}-{j}",seed,{"$b8fa":i,"$b900":i,phase(i):1 if i==7 else 2,phase(j):2})
        seed[phase(i)]=limit
        update(f"expire-{i}-{j}",seed,{phase(i):240,phase(j):240,"$d404":0,"$d40b":0})

for state in (0,3,4,5):
    seed=setup({0:1})
    seed.update(game_state=state)
    update(f"bypass-{state}",seed,{phase(0):1,"$b8fa":99,"$b900":128})

for direction in range(16):
    seed=setup({},previous=5)
    seed["player_direction_bits"]=direction
    moving=direction!=15
    update(f"idle-{direction}",seed,{"$b900":127 if moving else 128,
          "$d404":128,"$d40b":129 if moving else 128,"$d412":129,"$b8fa":99})

for tick in range(8):
    for idx in range(15):
        seed={"game_state":2,phase(18):0,"frame_tick":tick,"wave_table_index":idx,"$d401":77,"$d408":77}
        on=tick%4==0
        ctrl=33 if on else 32
        update(f"wave-{idx}-{tick}",seed,{phase(18):int(on),"$d404":ctrl,"$d40b":ctrl,
              "$d401":idx+4 if on else 77,"$d408":idx+4 if on else 77})

for i in (5,15):
    for previous in (i,128):
        for pos in (0,1):
            seed=setup({i:pos},previous=previous)
            seed.update({"$d404":13,"$d40b":14})
            expected={"$d404":(17 if i==5 else 129) if pos==0 else (13 if previous==i else 0),
                      "$d40b":129 if pos==0 and i==5 else (14 if previous==i else 0)}
            update(f"special-{i}-{pos}-{previous}",seed,expected)

# The control, envelope and frequency selectors have independent strides.
# Compare the CPU stores with the original project bytes at each pointer.
image=(project/"game.bin").read_bytes()
def byte(addr):
    if addr in (0xd41a,0xd41b): return 0
    return image[addr-0x820]
def word(addr):
    return byte(addr)+256*byte(addr+1)
for i,limit in enumerate(limits):
    if i in (5,15):continue
    for pos in range(1 if i==7 else 0,limit+1):
        freq=word(0x4012+2*i)+(0 if i in (2,13) else 2*pos)
        ctrl=word(0x4032+2*i)+(pos if i in (2,8,9,11,12,14) else 0)
        env=word(0x4052+2*i)+(2*pos if i==2 else 0)
        expected={"$d400":byte(freq),"$d401":byte(freq+1),"$d404":byte(ctrl),
                  "$d406":byte(env),"$d405":byte(env+1),"$d402":byte(0x4072+2*i),"$d403":byte(0x4073+2*i)}
        if i==3:
            expected.update({"$d407":byte(0x3d80+2*pos),"$d408":byte(0x3d81+2*pos),"$d40b":byte(0x3db8)})
        case(f"table-{i}-{pos}","4092","41d6",setup({i:pos}),expected)
for pot in (0,1,127,255):
    for osc in range(256):
        seed=setup({13:2})
        seed.update({"$d41a":pot,"$d41b":osc})
        case(f"sidinput-{pot}-{osc}","4092","41d6",seed,
             {"$4a":26,"$4b":212,"$d400":pot,"$d401":osc})
try:
    run()
finally:
    proc.stdin.close()
    proc.wait()
