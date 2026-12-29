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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="contact-tests",version="1")))
rpc("notifications/initialized",{},True)
cases = []
def case(name,start,stop,seed,expected,**regs):
    probe = dict(start=start,stop=stop,initial=[dict(address=a,value=v) for a,v in seed.items()],
                 watch=list(expected),steps=2048,**regs)
    cases.append(dict(id=name,probe=probe,expected=list(expected.values())))

# One eligible storm on row 2 and an active NMEYE. Every shot shadow is at Y=54.
for mask in range(256):
    for cloak in (0,1):
        for skip in (0,1):
            seed = dict(cloak_active=cloak, effect_phase=240, background_collision_latch=0,
                        sprite_collision_latch=mask, storm_first_index=49, storm_end_index=50,
                        storm_capacity=1, life_loss_pending=0, skip_base_award=skip,
                        nmeye_first_index=125)
            seed.update({"object_flags[49]":192, "object_y[49]":2, "object_flags[125]":192,
                         "$fc31":0, "$fcb1":241, "$fc7d":2, "$fcfd":241})
            seed.update({f"score_byte_{i}":0 for i in range(4)})
            seed.update({f"sprite_y[{i}]":54 for i in range(4)})
            eye = bool(mask & 128)
            storm = not eye and bool(mask & 96)
            shot = bool(mask & 15) and (eye or bool(mask & 32))
            player = bool(mask & 16) and not cloak
            loss = player and (eye or (storm and not shot))
            hit = shot or loss
            points = (100 if eye else 250) if hit and (shot or not skip) else 0
            expected = dict(life_loss_pending=int(loss), sprite_collision_latch=0,
                            background_collision_latch=0,skip_base_award=0 if shot else skip)
            expected["object_flags[49]"] = 32 if storm and hit else 192
            expected["object_flags[125]"] = 32 if eye and hit else 192
            expected.update({f"score_byte_{i}":v for i,v in enumerate(bytes.fromhex(f"{points:08d}"))})
            case(f"{mask:02x}-cloak{cloak}-skip{skip}","process_collisions","$1938",seed,expected)
def run():
    result = rpc("tools/call",dict(name="probe_batch",arguments=dict(cases=cases)))
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"])
    report = json.loads(result["content"][0]["text"])
    if report["failed"] or report["passed"] != len(cases):
        raise AssertionError(report["results"][:3])
    cases.clear()
    return report["passed"]

try:
    active = run()
    # Even with an inactive eye, the latched eye bit prevents a storm fallback.
    # Vary both high bits to distinguish shot eligibility from the removal gate.
    for flags in (0,32,64,128,192):
        for mask in (0xa1,0xb0,0xb1):
            for skip in (0,1):
                seed.update(sprite_collision_latch=mask,skip_base_award=skip,cloak_active=0)
                seed["object_flags[125]"] = flags
                player = bool(mask & 16)
                shot = bool(mask & 1 and flags & 128)
                remove = bool((player or shot) and flags & 64)
                expected = {"object_flags[125]":32 if remove else flags,
                            "object_flags[49]":192,"life_loss_pending":int(player),
                            "skip_base_award":0 if shot else skip,
                            "score_byte_2":int(remove and (shot or not skip)), "score_byte_3":0}
                case(f"gate-{flags}-{mask}-{skip}","process_collisions","$1938",seed,expected)
    gates = run()
    print(json.dumps(dict(active_matrix=active,eye_gates=gates,passed=active+gates),indent=2))
finally:
    proc.stdin.close()
    proc.wait()
