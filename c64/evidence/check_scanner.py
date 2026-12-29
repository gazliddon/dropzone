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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="scanner-tests",version="1")))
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


# Flat RAM tests. Use the opposite end of the scanner as the previous mark.
for column in range(208):
    for tall in (0,1):
        index=(column*3+tall)%126
        row=(column//4+tall)%16
        pattern=(column//8+tall)%6
        pixel=(column//2)%4
        mask=255^(0xc0>>(2*pixel))
        offset=4*pattern+pixel
        target=0xb590+(column//8)*24+row
        old=0xb590+(25 if column<104 else 0)*24+3
        seed={0xf400+index:column,0xf600+index:row,0xfc00+index:old&255,
              0xfc80+index:old>>8,0xfd00+index:0x3f,0x43:pattern,0x45:tall,
              old:0xff,old+1:0xaa,target:0x55,target+1:0xaa}
        expected={0xfc00+index:target&255,0xfc80+index:target>>8,0xfd00+index:mask,
                  old:0x3f,old+1:0x2a if tall else 0xaa,
                  target:(0x55&mask)|byte(0x3479+offset),
                  target+1:((0xaa&mask)|byte(0x3491+offset)) if tall else 0xaa}
        case(f"scanner-{column}-{tall}","3526","35a8",
             {addr(a):v for a,v in seed.items()},{addr(a):v for a,v in expected.items()},x=index)
        cases[-1]["registers"]={"x":index}

# Compare below-goal acceleration, braking through zero and speed saturation.
for row,goal in [(19,20),(20,20),(21,20)]:
    for direction in (0,1):
        for speed in (0,3,4,5,29,32):
            for adjustment in (0,4):
                result=speed
                facing=direction
                if adjustment:
                    brake=(row<goal)==bool(direction)
                    result=speed-adjustment if brake else speed+adjustment
                    if result<0:
                        result=-result
                        facing^=1
                    else:
                        result=min(result,32)
                case(f"horizontal-{row}-{direction}-{speed}-{adjustment}","2c5c","2ca6",
                     {"f405":row,"ff05":goal,"fe85":adjustment,"f585":direction,
                      "f505":speed,"b8e5":32},{"f585":facing,"f505":result},y=5)
try:
    run()
finally:
    proc.stdin.close()
    proc.wait()
