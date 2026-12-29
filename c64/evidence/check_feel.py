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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="flight-and-fire",version="1")))
rpc("notifications/initialized",{},True)
cases = []
def case(name,start,stop,seed,expected,**regs):
    probe = dict(start=start,stop=stop,initial=[dict(address=a,value=v) for a,v in seed.items()],
                 watch=list(expected),steps=1024,**regs)
    cases.append(dict(id=name,probe=probe,expected=list(expected.values())))

# One horizontal update, starting at either edge of the world.
for direction in (0, 1):
    column, fraction = (0, 0) if direction else (207, 255)
    for speed in range(256):
        for action in ("thrust", "coast", "brake"):
            facing = direction
            bits = 11 if direction else 7
            if action == "coast":
                bits = 15
                after = max(0, speed - 2)
            elif action == "brake":
                bits ^= 12
                facing ^= int(speed < 12)
                after = speed - 12 if speed >= 12 else 11 - speed
            else:
                after = 192 if speed >= 192 else speed + (12, 8, 2)[speed // 64]
            position = column * 256 + fraction + (-after if facing else after)
            col, frac = divmod(position % (208 * 256), 256)
            case(f"{action}-{direction}-{speed}", "10be", "119c",
                 {"b929":bits, "f57f":speed, "f5ff":direction, "f47f":column,
                  "f4ff":fraction, "b88b":7-fraction//32, "0057":0 if direction else 208},
                 {"f57f":after, "f5ff":facing, "f47f":col, "f4ff":frac,
                  "b8b9":column, "b8b8":fraction, "b88b":7-frac//32})

# Stop before existing shots move. Check allocation even for artificial Y values.
for mask in range(16):
    for height in (range(256) if mask == 0 else (0, 10, 11, 80, 160, 161, 168, 255)):
        for old, new in ((0,0), (1,1), (1,0), (0,1)):
            for bits in (7, 11):
                index = (0,1,2,3,0,1,3,3,0,1,2,2,0,1,0,0)[mask]
                y, ptr = f"{0xb80f+index:x}", f"{0x47f8+index:x}"
                accepted = old != new and mask != 15 and (new == 0 or 11 <= height <= 160)
                if accepted:
                    assert not mask & (1 << index)
                case(f"fire-{mask}-{height}-{old}-{new}-{bits}", "9a6f", "9a88",
                     {"b801":mask, "b802":old, "b92a":new, "b821":height, "b929":bits,
                      y:99, ptr:0},
                     {"b801":mask | (1 << index) if accepted else mask, "b802":new,
                      y:(height-11)%256 if accepted else 99,
                      ptr:(0x52 if bits == 7 else 0x53) if accepted else 0})

for sample in range(256):
    case(f"noise-{sample}", "9a98", "9aa3", {"d41b":sample},
         {"54b9":sample & 0x55, "54fb":sample & 0x55})

passed = 0
try:
    for offset in range(0, len(cases), 256):
        batch = cases[offset:offset+256]
        result = rpc("tools/call",dict(name="probe_batch",arguments=dict(cases=batch)))
        if result.get("isError"):
            raise RuntimeError(result["content"][0]["text"])
        report = json.loads(result["content"][0]["text"])
        if report["failed"] or report["passed"] != len(batch):
            print(json.dumps(report))
            raise SystemExit(1)
        passed += report["passed"]
finally:
    proc.stdin.close()
    proc.wait()
print(json.dumps(dict(passed=passed, total=len(cases), failed=0)))
