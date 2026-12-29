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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="frame-tests",version="1")))
rpc("notifications/initialized",{},True)
cases = []
def case(name,start,stop,seed,expected,**regs):
    probe = dict(start=start,stop=stop,initial=[dict(address=a,value=v) for a,v in seed.items()],
                 watch=list(expected),steps=1024,**regs)
    cases.append(dict(id=name,probe=probe,expected=list(expected.values())))

# Exclusive stops isolate decisions from the following handlers. No CIA or SID emulation.
# Player targeting uses the saved viewport and the row before motion.
# Column 189 wraps to zero. Row 15 stays at the bottom instead of wrapping.
for left in (0, 188, 189, 190, 207):
    for row in (0, 13, 14, 15):
        case(f"player-target-{left}-{row}", "update_player_display", "16ff",
             {"scroll_column": left, "f67f": row, "player_world_column": 255, "player_target_row": 255},
             {"player_world_column": (left + 19) % 208, "player_target_row": min(row + 1, 15)})
# Exercise the two independent sprite writes. Start with nonzero bytes so clearing is observable.
for pair, (outer, middle) in enumerate(((4,20),(20,68),(16,20),(20,17),(0,0))):
    for side in (0,1):
        for y in (50,57,58,168):
            edge = 0x5000 + 2 * side
            tip = 0x40 >> side
            marker = 0xbc04 + 3 * ((y - 50) // 8)
            expected = {f"{edge + 3*r:04x}":v for r,v in enumerate((outer,middle,outer),11)}
            expected.update({f"{marker + 3*r:04x}":v for r,v in enumerate((0,tip,0x60,tip,0))})
            seed = {addr:255 for addr in expected}
            seed.update({"004a":edge & 255, "004b":edge >> 8, "b822":side, "b821":y})
            case(f"sprite-rows-{pair}-{side}-{y}", "1830", "1871", seed, expected, x=2*pair)
# Shared tick gate. Stop before calling either handler or executing the return.
for clock, stop in ((10,"2ce0"),(11,"2ce9"),(12,"2ce9")):
    case(f"storm-gate-{clock}", "2cd8", stop, {"b840":clock,"play_clock":11}, {"b840":clock})
# The storm uses clock bits, the NMEYE uses the SID, both force an odd pattern base.
for value in range(8):
    seed={"b840":value,"d41b":7-value,"b893":255,"b894":255}
    case(f"storm-pattern-{value}", "2cfe", "2d0b",seed,{"b894":value,"b893":value|1})
    case(f"eye-pattern-{value}", "2fb2", "2fc2",seed,{"b894":value,"b893":(7-value)|1})
# Bit 0 of object_time selects one entry in the pair. A zero index always erases.
for base in (0,1,3,5,7):
    for tick in (2,3):
        expected_index=base+int(bool(base) and not (tick&1))
        # Distinct test bytes distinguish pairs whose actual glyphs happen to match.
        patterns={f"{0x1ea3+i:04x}":128+i for i in range(9)}
        dest=f"{(232-tick)*256:04x}"
        case(f"transition-pair-{base}-{tick}", "1f32", "1f51",
             {**patterns,"0049":base,"0048":232,"fa31":tick,"0041":0,"004e":0,dest:0},
             {dest:128+expected_index}, y=49)
# Sentinel values make untouched lower bands observable.
bands=["b926","b927","b928","b967","b968","b969","b96a","b96b","b96c"]
for start, row, output in [
    ("2e11",2,[32,255,255,84,108,255,255,255,255]),
    ("2e11",4,[64,255,255,108,84,255,255,255,255]),
    ("2e11",7,[0,96,96,108,108,84,90,91,92]),
    ("2e6a",2,[96,96,96,84,85,86,87,88,89]),
    ("2e6a",4,[64,96,96,108,84,86,87,88,89])]:
    case(f"storm-bands-{start}-{row}", start, "2e69" if start=="2e11" else "2eae",
         {**dict.fromkeys(bands,255),"f631":row},dict(zip(bands,output)),y=49)
# The last storm index is processed. The winner need not be that last index.
case("storm-more", "2d49", "2d14", {"0053":48, "b866":50}, {"0053":49})
for winner,stop in ((124,"2e0d"),(48,"2d5b")):
    case(f"storm-candidate-{winner}", "2d49", stop,
         {"0053":49, "0052":winner, "b866":50}, {"0053":50,"0052":winner})
# A fixed SID read isolates palette selection from elapsed SID time.
for count in (3,4,5,40):
    for sid in range(8):
        colour = 99 if count<4 else (1,15,3,7)[sid&3] if count==4 else (6,11,1,14,0,2,1,11)[sid]
        case(f"storm-count-{count}-{sid}", "2d7a", "2dab",
             {"fb31":count,"f631":2,"d41b":sid,"b81c":99,"b81d":99},
             {"b81c":colour,"b81d":colour},y=49)
for state,target in enumerate(["start_game_session","update_play","complete_wave","handle_life_loss","handle_game_over","hall_entry_stub"]):
    case(f"dispatch-{state}","dispatch_state",target,dict(game_state=state),dict(game_state=state))
    if state in (0,5):
        case(f"blank-{state}","irq_frame_update","finish_frame_registers",
             dict(game_state=state,frame_tick=22),dict(frame_tick=22))
        continue
    irq=["","frame_play","frame_wave_complete","frame_life_lost","frame_game_over"][state]
    for paused in (0,1):
        blocked=paused and state!=2
        case(f"irq-{state}-{paused}","irq_frame_update","finish_frame_columns" if blocked else irq,
             dict(game_state=state,frame_tick=255,play_clock=77,pause_flag=paused,pending_key=255),
             dict(frame_tick=0,play_clock=77,pause_flag=int(blocked)))
for state in (6,255):
    case(f"invalid-{state}","dispatch_state","wait_while_paused",dict(game_state=state),dict(game_state=0))
case("pause-gate","wait_while_paused","08c4",dict(pause_flag=1),dict(pause_flag=1))
case("resume-gate","wait_while_paused","dispatch_state",dict(pause_flag=0),dict(pause_flag=0))
case("pause-entry","0ca6","finish_frame_columns",
     dict(game_state=1,pause_flag=0,pending_key=28,player_shot_mask=15,sid_output_state=1,
          D404=17,D40B=17,D406=240,D40D=240,play_clock=9),
     dict(pause_flag=1,pending_key=255,player_shot_mask=0,sid_output_state=0,
          D404=0,D40B=0,D406=0,D40D=0,play_clock=9))
for key in (255,1,28,33):
    for direction in range(16):
        for fire in (0,1):
            hold=key==255 and direction==15
            case(f"resume-{key}-{direction}-{fire}","0ca6","finish_frame_columns" if hold else "frame_play",
                 dict(game_state=1,pause_flag=1,pending_key=key,player_direction_bits=direction,fire_input=fire),
                 dict(pause_flag=int(hold),pending_key=255))
# Enter after the CIA read with a fixed port result in A.
for pc,key in [("9b52",33),("9b6e",28),("9b8a",1)]:
    for held in (False,True):
        case(f"key-{pc}-{held}",pc,"9ba6",dict(previous_key=key if held else 255,pending_key=255),
             dict(previous_key=key,pending_key=255 if held else key),a=239)
case("key-release","9b8a","9ba6",dict(previous_key=28,pending_key=28),dict(previous_key=255,pending_key=255),a=255)
for clock in (0,254,255):
    for death in (False,True):
        seed=dict(play_clock=clock,object_update_clock=21,scanner_update_clock=22,human_update_clock=23,storm_eye_clock=24,nmeye_delay=9)
        want=seed.copy()
        want["play_clock"]=clock+1
        if clock==255:
            if death:
                want.update(play_clock=225,object_update_clock=224)
            else:
                want.update(play_clock=1,object_update_clock=0,scanner_update_clock=0,human_update_clock=0,storm_eye_clock=0,nmeye_delay=8)
        case(f"wrap-{clock}-{death}","0d4c" if death else "0cfa","finish_frame_columns",seed,want)
counts=["spores_remaining","trailers_remaining","planter_family_remaining","storms_remaining","humans_outside"]
for mask in range(32):
    for death in (0,1):
        seed={name:(mask>>i)&1 for i,name in enumerate(counts)}
        seed.update(game_state=1,life_loss_pending=death)
        case(f"exit-{mask}-{death}","09ad","09d5" if mask or death else "wait_frame_ticks",
             seed,dict(game_state=3 if death else 1))
for tick in range(8):
    for noise in (0,1,16,17,255):
        seed=dict(frame_tick=tick,D41B=noise)
        expected={}
        for i in range(7):
            addr=f"{0xff80+i:04x}"
            seed[addr]=i
            expected[addr]=noise if tick==5 and noise&17==17 else i
        case(f"star-noise-{tick}-{noise}","9809","9814",seed,expected)
for fine in range(8):
    for old in (0,42,251,252,255):
        for occupied in (0,19):
            pos=20+((fine>>1)^3)+int(old>=252)
            new=f"{0x4450+(pos>>2):04x}"
            seed={"ff80":20,"ff94":1,"4451":old,new:occupied,"scroll_fine":fine}
            case(f"star-{fine}-{old}-{occupied}","97b9","97f9",seed,
                 {"4451":0 if old>=252 else old,new:occupied or 252+(pos&3),"ff94":pos>>2})
for state in range(1,5):
    case(f"message-stars-{state}","979b","97b9",{"game_state":state,"ff80":200,"ff81":33,"ff82":44},
         {"ff80":72,"ff81":0,"ff82":0} if state in (2,4) else {"ff80":200,"ff81":33,"ff82":44})
case("star-seed","16a8","16b7",{"D41B":83,"ff80":19},{"ff80":19,**{f"{0xff80+i:04x}":83 for i in range(1,8)}})
# Adding $50 to $44F0 carries into the fourth band. CPX clears C before the next iteration.
for old in (0,128,251,252):
    seed={"scroll_fine":6,"ff83":20,"ff97":1,"4541":old,"4545":0}
    for i in range(3):
        seed[f"{0xff94+i:04x}"]=0
        seed[f"{0xff80+i:04x}"]=0
        seed[f"{0x4450+80*i:04x}"]=1
    case(f"carry-{old}","97b9","9809",seed,{"4545":253 if old==252 else 252})
# Test the asymmetric distance calculation, latch and every frame transition.
image = (project / "game.bin").read_bytes()
def base_case(name, column=86, row=6, humans=1, prior=0, alt=1, tick=3, frame=4):
    latch = (prior or alt) if row>=6 and humans and 73<=column<=98 else 0
    new = max(0,frame-1) if latch else min(6,frame+1)
    if tick & 3 != 3:
        new=frame
    seed={"b824":row,"b8ee":humans,"b823":column,"b8f9":prior,"b8f2":alt,"b8f8":frame,"0040":tick}
    expected={"b8f9":latch,"b8f8":new}
    for y in range(6):
        for x in range(5):
            dest=(0x6aad if y<3 else 0x72a8)+8*x+y%3
            key=f"{dest:04x}"
            byte=image[0x5980-0x820+30*new+5*y+x]
            seed[key]=byte^255
            expected[key]=byte if new!=frame else seed[key]
    # The MCP accepts up to 32 initial bytes. Seed one band per replay.
    for band in range(2):
        keys=list(expected)[2+15*band:17+15*band]
        initial={k:v for k,v in seed.items() if k not in expected or k in keys or k in ("b8f9","b8f8")}
        case(f"base-{name}-{band}","a066","a0e4",initial,
             {k:expected[k] for k in ["b8f9","b8f8",*keys]})
for col in (0,72,73,85,86,98,99,207):
    base_case(str(col),column=col,prior=1,alt=0)
base_case("too-high",row=5,prior=1)
base_case("empty",humans=0,prior=1)
for tick in range(3):
    base_case(f"wait-{tick}",tick=tick)
for frame in range(7):
    for alt in range(2):
        base_case(f"frame-{frame}-{alt}",frame=frame,alt=alt)
result = rpc("tools/call",dict(name="probe_batch",arguments=dict(cases=cases)))
proc.stdin.close()
proc.wait()
if result.get("isError"):
    raise RuntimeError(result["content"][0]["text"])
report = json.loads(result["content"][0]["text"])
print(json.dumps(report,indent=2))
if report["failed"] or report["passed"] != len(cases):
    raise SystemExit(1)
