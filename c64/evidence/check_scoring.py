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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="score-tests",version="1")))
rpc("notifications/initialized",{},True)
cases = []
def case(name,start,stop,seed,expected,**regs):
    probe = dict(start=start,stop=stop,initial=[dict(address=a,value=v) for a,v in seed.items()],
                 watch=list(expected),steps=4096,**regs)
    cases.append(dict(id=name,probe=probe,expected=list(expected.values())))
def bcd(value):
    return bytes.fromhex(f"{value:08d}")

def score(value):
    return {f"score_byte_{i}":b for i,b in enumerate(bcd(value))}

def row(index,value):
    return {f"score_table_{i}[{index}]":b for i,b in enumerate(bcd(value))}

def initials(index,letters):
    return {f"${base+index:04x}":ord(c) for base,c in zip((0xb9b9,0xb9c2,0xb9cb),letters)}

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

# Check both sides of 100 successive thresholds and the upper digit boundaries.
for step in [*range(1,102),999,1000,9999,10000]:
    for below in (10,20):
        before=step*10000-below
        after=(before+10)%100000000
        grant=int(below==10 and step<=100)
        hud=str(after%10000000).rjust(7)
        expected={**score(after),"spare_lives":2+grant,"bomb_stock":3+grant,"$b896":0 if grant else 240}
        expected.update({f"score_screen[{i}]":10 if digit==" " else int(digit) for i,digit in enumerate(hud)})
        case(f"crossing-{step}-{below}","add_score","$3963",
             {**score(before),"spare_lives":2,"bomb_stock":3,"$b896":240},expected,x=8)

for count in range(256):
    bomb=255-count
    def inc(v):return v+int(v<128)
    case(f"stock-{count}","check_score_bonus","$39a0",
         dict(score_byte_0=0,spare_lives=count,bomb_stock=bomb),
         dict(spare_lives=inc(count),bomb_stock=inc(bomb)))

for index,award in enumerate([0,750,250,0,0,50,150,500,10,100,0,250]):
    case(f"award-{index}","add_score","$3963",score(1234567),score(1234567+award),x=index)

# A single non-zero low score byte distinguishes the candidate in a full sort.
for pos in range(9):
    scores=[90-i*10 for i in range(8)]
    candidate=95-pos*10
    seed={f"score_table_3[{i}]":bcd(v)[3] for i,v in enumerate(scores+[candidate])}
    # game_entry normally overwrites the pre-entry image. Equalise upper digits.
    seed.update({"score_table_0[8]":0,"score_table_1[7]":1,"score_table_1[8]":1,"score_table_2[7]":0})
    seed.update(initials(8,"aza"))
    expected={f"score_table_3[{i}]":bcd(v)[3] for i,v in enumerate(sorted(scores+[candidate],reverse=True))}
    expected.update(initials(pos,"aza"))
    case(f"rank-{pos}","$8f4c","$8f6d",seed,expected)

for i,(left,right) in enumerate([(10000,9990),(10000,10000),(10000,10010),(9999999,10000000)]):
    qualify=right>left
    case(f"qualify-{i}","$0c0e","$0c34" if qualify else "$0c35",
         {**score(right),**row(7,left),"game_state":4},{**row(8,right),"game_state":5 if qualify else 4})
    case(f"stable-{i}","$8f54","$8f61",
         {**row(7,left),**row(8,right),**initials(7,"adm"),**initials(8,"aza"),"$53":7},
         {**row(7,max(left,right)),**row(8,min(left,right)),**initials(7,"aza" if qualify else "adm"),**initials(8,"adm" if qualify else "aza")})

for code in range(0x60,0x7d):
    for direction in (7,11):
        for tick in (7,8):
            for repeat in (False,True):
                prev=direction*2+1 if repeat else 1
                move=tick==8 or not repeat
                v=code
                if move:
                    if direction==7:v=code+1 if code<122 else 96
                    else:v=code-1 if code>96 else 122
                case(f"letter-{code}-{direction}-{tick}-{repeat}","$932b","$93f2",
                     {"$40":tick,"$b911":1,"$b913":code,"$f294":code,"previous_fire_input":prev,
                      "fire_input":1,"player_direction_bits":direction},{"$b913":v,"$f294":v})
for i in range(4):
    for prev in (0,1):
        case(f"fire-{i}-{prev}","$932b","$93f2",
             {"$40":2,"$b911":i,"game_state":5,"fire_input":0,"previous_fire_input":prev},
             {"$b911":i+int(i<3 and prev==1),"game_state":0 if i==3 else 5})
case("timeout-1","$932b","$93f2",{"$40":0,"$b912":1,"game_state":5,"$f293":97,"$f294":124,"$f295":124},
     {"game_state":0,"$b9c1":97,"$b9ca":124,"$b9d3":124})

for wave in range(1,100):
    i=wave-1 if wave<=15 else 9+(wave%10 if wave%10<=5 else wave%10-5)
    case(f"wave-{wave}","$a1a0","$a1fc",
         dict(wave_number=wave,wave_number_bcd=int(str(wave),16),humans_inside=3),
         dict(wave_table_index=i,humans_outside=8 if wave==1 or wave%5==0 else 3,humans_inside=0))
# Run through motion and drawing for the first death particle. The fixed
# position produces a tile offset of 48 and a screen destination of $44DC.
for pair in range(100):
    for sid in (0,1,254,255):
        seed={"b847":0,"b85f":1,"score_byte_2":int(str(pair),16),"f980":64,
              "fa00":40,"f400":20,"f600":6,"fd80":2,"d41b":sid,"b842":32}
        base=0x1c if pair & sid & 1 else 0x86
        case(f"particle-{pair}-{sid}","9829","9904",seed,
             {"45":pair&1,"4e":0xdc,"4f":68,"f900":48,"41":base,"44dc":base+12})
try:
    run()
finally:
    proc.stdin.close()
    proc.wait()
