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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="base-tests",version="1")))
rpc("notifications/initialized",{},True)
cases = []
def case(name,start,stop,seed,expected,**regs):
    probe = dict(start=start,stop=stop,initial=[dict(address=a,value=v) for a,v in seed.items()],
                 watch=list(expected),steps=1024,**regs)
    cases.append(dict(id=name,probe=probe,expected=list(expected.values())))

case("start","start_base_attack_run","$9e6b",dict(humans_inside=3,base_runner_direction=1),
     dict(base_runner_direction=0,base_runner_flags=64,base_runner_speed=32,base_runner_column=89,humans_inside=3))
for count in range(1,9):
    for arrival in range(count+1):
        lost = int(arrival < count)
        seed = dict(base_marker_count=count,base_arrival_count=arrival,humans_inside=count,
                    humans_outside=0,human_first_index=26)
        seed["object_flags[26]"] = 0
        expected = dict(base_marker_count=count-lost,humans_inside=count-lost,humans_outside=0)
        expected["object_flags[26]"] = 32*lost
        for base in (0x6335,0x6336,0x6337,0x6b30,0x6b31,0x6b32):
            address = f"${base+8*(count-1):04x}"
            seed[address] = 1
            expected[address] = 1-lost
        case(f"remove-{count}-{arrival}","remove_base_occupant","$9eb5",seed,expected)
for mode in (0,1):
    for frac in range(256):
        seed = dict(base_runner_column=96,base_runner_fraction=frac,base_runner_speed=32,
                    base_runner_direction=0,base_runner_flags=64,base_target_mode=mode,
                    base_arrival_count=3,humans_inside=3)
        seed.update({"$b82f":0,"$b830":39,"$57":0})
        cross = int(frac >= 224)
        expected = dict(base_runner_column=96+cross,base_runner_fraction=(frac+32)&255,
                        base_runner_flags=64*(1-cross),base_arrival_count=3+cross*(1-2*mode),humans_inside=3)
        case(f"arrival-{mode}-{frac}","advance_base_runner","update_android_indicator",seed,expected)
for outside in (0,1):
    for runner in (0,64):
        for markers in (2,3):
            seed = dict(humans_outside=outside,base_runner_flags=runner,base_target_mode=0,
                        humans_inside=3,base_arrival_count=markers,base_marker_count=markers)
            case(f"mode-{outside}-{runner}-{markers}","check_base_target_mode","$9f4c",seed,
                 dict(base_target_mode=int(outside==0 and runner==0 and markers==3)))
result = rpc("tools/call",dict(name="probe_batch",arguments=dict(cases=cases)))
proc.stdin.close()
proc.wait()
if result.get("isError"):
    raise RuntimeError(result["content"][0]["text"])
report = json.loads(result["content"][0]["text"])
print(json.dumps(report,indent=2))
if report["failed"] or report["passed"] != len(cases):
    raise SystemExit(1)
