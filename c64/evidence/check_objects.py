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

def test(start,stop,data,watch=None,**regs):
    args = dict(start=start,stop=stop,initial=[dict(address=k,value=v) for k,v in data.items()],watch=watch or [],**regs)
    result = rpc("tools/call",dict(name="probe",arguments=args))
    assert not result.get("isError"),result
    r = json.loads(result["content"][0]["text"])
    assert r["reason"]=="stop",r
    print(start,stop,r["registers"],r["final"])
    return r["registers"],[v for _,v in r["final"]]

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="object-tests",version="1")))
rpc("notifications/initialized",{},True)
try:
    for level,size in [(2,8),(3,4)]:
        _,v=test("a313","a346",{**{hex(i):0 for i in range(0xb84f,0xb85b)},"b8e7":level,"b855":10,"b854":3},["b849","b861","b852","b848","b860","b84c","b864"])
        assert v==[1,11,size,11+size,14+size,125,126]
    for flags,stop,x in [(0,"2285",21),(1,"2285",22),(64,"2285",22),(255,"2285",22)]:
        r,_=test("2274",stop,{"b848":21,"b860":23,"f995":flags})
        assert r["x"]==x
    r,_=test("2274","22f1",{"b848":21,"b860":23,"f995":1,"f996":64})
    assert r["x"]==23 and r["p"]&1==0
    _,v=test("a0ee","a133",{"f995":255,"f996":255,"fb95":88},["f995","f996","fa95","fa15","fb95"],y=21)
    assert v==[0,255,124,32,88]
    for flags,stop in [(0,"2568"),(0x40,"2673"),(0x41,"258d"),(0x42,"258d"),(0x43,"258d"),(0x50,"1dce"),(0x60,"1dce")]:
        test("251d",stop,{"f995":flags},y=21)
    for flags,x in [(64,26),(0,27)]:
        r,_=test("2870","2893",{"b84d":26,"b865":28,"f403":99,"f41a":99,"f41b":99,"f99a":flags,"f99b":64,"f49a":255,"f61a":15},y=3)
        assert r["x"]==x and r["p"]&1
    for direction,pointer in [(0,82),(1,83)]:
        _,v=test("9aed","9af9",{"b805":direction},["47fa"],y=2)
        assert v==[pointer]
    # Check the two opposite phase transitions and immediate reallocation.
    watch=["f995","fa15","fa95","fb95"]
    seed={"f995":0xc3,"fa15":7,"fa95":4,"fb95":29}
    _,v=test("1b10","1b21",seed,watch,y=21)
    assert v==[35,0,4,29]
    for flags,counter,tick,expected in [
        (35,31,1,[35,31]),(35,31,0,[0,0]),(17,0,0,[65,0])
    ]:
        _,v=test("1dce","1ea2",{**seed,"f995":flags,"fa15":counter,"b894":tick},watch,y=21)
        assert v==expected+[4,29]
    r,_=test("2274","2285",dict(zip(watch,[0,0,4,29]))|{"b848":21,"b860":22})
    assert r["x"]==21

    # Follow the real turn tables and address computation, including both banks.
    image=(project/"game.bin").read_bytes()
    byte=lambda a:image[a-0x820]
    for alt in (0,1):
        for frame in range(18):
            ptr=64+frame+alt*46
            side=byte(0x18ba+frame)
            edge=0x4000+64*ptr+2*side
            for phase in (0,2):
                init={"b8ad":frame,"b8f2":alt,"b929":7,"b8b6":1,"40":phase}
                _,v=test("17ca","1842",init,["b92f","4a","4b"]+[hex(edge+i) for i in [33,36,39]])
                pos=0x18de+(4*side+phase if byte(0x18a8+frame) else 8)
                assert v==[ptr,edge&255,edge>>8,byte(pos),byte(pos+1),byte(pos)]
    for bits,mode,table in [(11,1,0x1872),(7,1,0x1884),(15,1,0x1896),(7,2,0x1896)]:
        for frame in range(18):
            _,v=test("178e","17ca",{"b8ad":frame,"b929":bits,"b8b6":mode,"b8d9":1},["b8ad","b8d9"])
            assert v==[byte(table+frame),3] and v[0]<18
    # All 32 pointer entries resolve to one of eight seven-byte strips.
    strips=set()
    for i in range(32):
        side=int(i>=16)
        target=0x50c6 if side else 0x5248
        addr=byte(0x9c84+2*i)+256*byte(0x9c85+2*i)
        strips.add(addr)
        _,v=test("9c2a","9c63",{"b8ea":i,"b822":side},[hex(target+3*j) for j in range(7)])
        assert v==[byte(addr+j) for j in range(7)]
    assert strips==set(range(0x9cc4,0x9cfc,7))
    # Dispatch on each state and exercise the out-of-range guard.
    for state,handler in enumerate(("08c7","092b","09d6","0b33","0c0b","8fb4")):
        test("0874",handler,{"b8b6":state})
    for state in (6,255):
        _,v=test("0874","08bf",{"b8b6":state},["b8b6"])
        assert v==[0]
    _,v=test("09ad","09d5",{"b8b6":1,"b8d8":1},["b8b6"])
    assert v==[3]
    _,v=test("09ad","09d5",{"b8b6":1,"b8d8":0,"b874":1},["b8b6"])
    assert v==[1]
    test("09ad","09cb",dict.fromkeys(["b8d8","b874","b875","b879","b87e","b8ee"],0))
    _,v=test("0be7","0c0a",{"b8b4":0,"b8b6":3},["b8b6"])
    assert v==[4]
    _,v=test("0be7","0bf7",{"b8b4":2},["b8b4"])
    assert v==[1]
    # Run the real score copy, comparison stub and branch to both outcomes.
    for pos in range(4):
        for change in (-1,0,1):
            score=[0x12,0x34,0x56,0x78]
            current=score.copy()
            current[pos]+=change
            seed={"b8b6":4}
            for i in range(4):
                seed[hex(0xb829+i)]=current[i]
                seed[hex(0xb995+9*i+7)]=score[i]
            r,v=test("0c0e","0c34" if change>0 else "0c35",seed,
                     ["b8b6"]+[hex(0xb995+9*i+8) for i in range(4)])
            assert v==[5 if change>0 else 4]+current
            assert bool(r["p"]&1)==(change<=0)
    # Each IRQ writes the next target and compare. Stop before RTI in flat RAM.
    chain=[(25,0x1306),(90,0x13c4),(130,0x1416),(138,0x1462),
           (178,0x1478),(186,0x14af),(194,0x1538),(202,0x1550),
           (210,0x1568),(220,0x15f9),(223,0x1623),(240,0x1651),(248,0x12d9)]
    vector=["a918","a919","d012"]
    for (_,entry),(line,target) in zip(chain,chain[1:]):
        r,v=test(hex(entry),"1537" if entry==0x14af else "1680",
                 {"b8d2":0,"d01e":37,"d01f":52},vector+["b92b","b92c"],a=17,x=5,y=6)
        assert v[:3]==[target&255,target>>8,line]
        assert [r[k] for k in "axy"]==[17,5,6]
        if entry==0x1478:
            assert v[3:]==[37,52]
    _,v=test("12dc","1305",{"d011":0,"d012":1},vector)
    assert v==[6,19,20]
    _,v=test("12d6","0c9b",{"a918":0xd9,"a919":0x12,"a91b":0x61,"a91c":12,
                 "b8b6":1,"40":255,"41":11,"54":22},vector+["40","b97c","b98f"])
    assert v==[6,19,25,0,11,22]
    for clock in (9,255):
        counters=["b842","b83e","b841","b840","b83c"]
        _,v=test("0cfa","0d16",{"b837":clock,**dict.fromkeys(counters,7)},["b837"]+counters)
        assert v==([1]+[0]*5 if clock==255 else [10]+[7]*5)
    for count,stop in [(8,"0933"),(9,"095d"),(10,"095d")]:
        test("092b",stop,{"b842":count,"b837":9})
    # Terrain row indices repeat across four different VIC character banks.
    for x in (0,1,48,69,168,207):
        rows=[0x4680,0x46a8,0x46d0,0x46f8]
        sample=[0,1,19,38,39]
        _,v=test("12a9","12d1",{"b8b9":x,"b91b":255},
                 [hex(a+i) for a in rows for i in sample]+["b91b"],steps=1024)
        assert v==[x+i for i in sample]*4+[x]
        _,v=test("12a9","12d4",{"b8b9":x,"b91b":x,"4680":253},["4680"])
        assert v==[253]
    for x in (0,3,4,48,69,92,180,207):
        sample=[0,1,13,26,27]
        _,v=test("3652","36b5",{"f47f":x,"b91c":255,"b963":0},
                 ["b88a","b91c"]+[hex(a+i) for a in (0xbb4e,0xbb76,0xbb9e) for i in sample],steps=1024)
        c=(x+4)//8
        assert v==[7-(x+4)%8,c]+[178+3*((c+15+i)%26)+j for j in range(3) for i in sample]
    for active in (True,False):
        seed={"0300":int(active),"b837":1,"0240":1}
        seed.update({hex(0xe000+256*i):i+1 for i in range(15)})
        _,v=test("11a6","124a",seed,[hex(0x4400+40*i) for i in range(15)],x=0,y=0)
        assert v==(list(range(1,16)) if active else [0]*15)
    for score,delta,expected in [(0,0,0),(99,1,100),(1234000,750,1234750),(12345678,0,2345678)]:
        seed={hex(0xb829+i):v for i,v in enumerate(bytes.fromhex(f"{score:08d}"))}
        seed.update({"b8d4":int(f"{delta%100:02d}",16),"b8d5":int(f"{delta//100:02d}",16)})
        _,v=test("38e9","3963",seed,[hex(0xbb20+i) for i in range(7)],x=128)
        assert v==[10 if d==" " else int(d) for d in f"{expected:7d}"]
    # X selects the award, even with a different valid selector in A.
    score_bytes=["b829","b82a","b82b","b82c"]
    zero=dict.fromkeys(score_bytes,0)
    def bcd(points):
        return list(bytes.fromhex(f"{points:08d}"))
    for index,points in enumerate([0,750,250,0,0,50,150,500,10,100,0,250,0]):
        _,v=test("38e9","3963",zero,score_bytes,x=index,a=6 if index!=6 else 5)
        assert v==bcd(points),(index,v)
    for type_id,base,special,extra in [(6,150,3,100),(5,50,2,500)]:
        for state in range(4):
            for suppress in (0,1):
                seed={**zero,"b8d0":type_id,"b8ec":suppress,"f995":32+state,"b856":0,
                      "fa95":4,"fa84":21,"f984":0xc1}
                _,v=test("1b39","1ba2",seed,score_bytes,y=21,steps=1500)
                assert v==bcd((0 if suppress else base)+(extra if state==special else 0)),(type_id,state,v)
    # Hit each member of a pair. Carry forward the survivor's flags, link and cumulative score.
    for first in (5,6):
        for reciprocal in (False,True):
            seed={**zero,"b849":3,"b861":4,"b848":3,"b860":4,"f983":0xc1,
                  "f803":0x40,"f883":0xe4,"fa83":4,"b8da":0x7f,"58":0x40,"59":0xe4,
                  "b8ec":0,"fc03":0,"fc83":0xf1,"f984":0xc1,"fa84":3 if reciprocal else 8,
                  "b856":0}
            watch=["b8d0","f983","fa83","f984","fa84"]+score_bytes
            reg,v=test("1a47","1aca",seed,watch,a=0x2c if first==6 else 0x5d,steps=1500)
            assert reg["p"]&1 and v[:2]==[first,0x21] and v[5:]==bcd(150 if first==6 else 50),v
            if not reciprocal:
                assert v[2:5]==[4,0xc1,8]
                continue
            assert v[2:5]==[124,0xc2 if first==6 else 0xc0,124],v
            seed.update(zip(score_bytes,v[5:]))
            seed.update({"f983":v[3],"fa83":v[4],"58":0x40 if first==6 else 0x41})
            reg,v=test("1a47","1aca",seed,watch,a=0x5d if first==6 else 0x2e,steps=1500)
            assert reg["p"]&1 and v[0]==11-first and v[5:]==bcd(700 if first==6 else 200),v
    # Walk every four-byte pose through the real blitter. Zero leaves the cell alone.
    image=(project/"game.bin").read_bytes()
    for ptr in range(0xa7f4,0xa8f4,4):
        cells=["e47d","e47e","e57e","e57d"]
        seed={**dict.fromkeys(cells,0x55),"4a":ptr&255,"4b":ptr>>8,"4e":125,
              "4f":0xe4,"f903":0,"f983":0x41,"53":3}
        reg,v=test("2a78","2aba",seed,cells+["f983"],y=3)
        tiles=image[ptr-0x820:ptr-0x820+4]
        assert v==[t or 0x55 for t in tiles]+[0xc1] and reg["y"]==3,(ptr,v)
    # The title IRQ walks each 18-byte phase backwards, bottom right first.
    ram=bytes(0x820)+image
    for phase in range(4):
        for scrolling in (0,1):
            base=0x44c8 if scrolling else 0xf230
            cells=[hex(base+160*row+80+col) for row in range(3) for col in (3,4,16,17,29,30)]
            _,v=test("88f6","8944",{"40":phase*4,"b908":scrolling},cells)
            pos=0x887d+phase*18
            assert v==list(ram[pos:pos+18])
    def glyph(addr):
        return ram[addr:addr+8]
    for title,play in [(0xc5,0x2c),(0xbb,0x96),(0xbf,1),(0xc0,2),(0xcd,0x17),(0xb8,0x5d),(0xb8,0x6b)]:
        assert glyph(0xac00+title*8)==glyph(0x4800+play*8)
    # Trailer direction decision including the exact half-world tie.
    for actor,player in [(40,41),(41,40),(0,104),(104,0),(207,0),(0,207)]:
        for height in [6,7,8]:
            r,_=test("976e","979a",{"b823":player,"f403":actor,"f603":height,"b824":7},y=3)
            assert r["a"]==2*int((player>=actor and player-actor<104) or (player<actor and actor-player>104))+int(height>=7)
    for state in range(18):
        _,v=test("95b4","95d0",{},["fb03","f583","f783","f703"],x=4*state,y=3)
        dest=ram[0x9410+4*state]
        assert v==[dest,ram[0x94ea+dest],ram[0x94fc+dest],ram[0x94d8+dest]]
    for height,choice in [(0,0),(5,3),(15,1)]:
        _,v=test("957a","95b4",{"fb83":3,"fb03":0,"f603":height,"d41b":0,"41":0},["b8e4"],y=3)
        assert v==[choice]
    for sid in (0,251,252,255):
        _,v=test("2db5","2dc9",{"fb03":0,"d41b":sid},["fb03"],y=3)
        assert v==[40 if sid>=252 else 0]
    for guard in [None,"b8ee","b8ef","b8f2","b8f6"]:
        seed={"b8ee":0,"b8ef":0,"b8f2":0,"b8f6":0,"b854":1,"b848":3,"b860":4,
              "b855":1,"b849":1,"b861":2,"f983":0x41,"fa83":1,"f981":0x41,"fa01":0}
        if guard: seed[guard]=1
        _,v=test("2851","286f",seed,["b8f6","f983","fa83","f981","fa01"],steps=1000)
        assert v==([int(guard=="b8f6"),65,1,65,0] if guard else [1,66,124,80,16]),v
    # A Spore hit calls the four-way Trailer release through the jump table.
    for slot in (3,4):
        for enabled in (0,8):
            first=10+4*(slot-3)
            seed={"b851":enabled,"b844":3,"b845":10,hex(0xf400+slot):37,
                  hex(0xf600+slot):5,"53":slot,"b869":0,"d41b":0xff}
            watch=[hex(base+first+j) for base in (0xfb00,0xf400,0xf600,0xf980,0xfb80) for j in range(4)]
            seed.update(dict.fromkeys(watch[:4],0))
            _,v=test("1b40","1b48",seed,watch+["b869"],y=slot)
            if enabled:
                assert v==[10,0,1,9]+[38]*4+[6]*4+[192]*4+[127]*4+[4],v
            else:
                assert v[:4]==[0]*4 and v[-1]==0
    for row in (13,14,15):
        _,v=test("2303","233e",{"f603":row,"f983":0xc1,"fb03":9},["f983","fb03"],y=3)
        assert v==([195,18] if row>=14 else [193,9])
    # Recolour the aligned Anti Matter glyph from palette index 2 to 3.
    assert bytes(x | ((x & 0xaa)>>1) for x in glyph(0x4e50)[:7])==glyph(0xb288)[1:]
    # Sprite 7 uses double width. Only the left byte of each eye row changes.
    for quadrant in range(4):
        gaze=list(ram[0x30de+4*quadrant:0x30e2+4*quadrant])
        for timer in range(10):
            count=[0,2,3,4,4,3,2,1,1,0][timer]
            _,v=test("3131","3180",{"b8e4":quadrant,"fbfd":timer,"d41b":252},
                     [hex(0x5b6d+i) for i in range(18)]+["fbfd"])
            assert v[::3]==[126]+[255]*count+gaze[count:]+[126,timer],v
            assert not any(v[1:18:3]+v[2:18:3])
    for sid in [252,253,254,255]:
        _,v=test("3174","3180",{"d41b":sid,"fbfd":0},["fbfd"])
        assert v==[8 if sid>=253 else 0]
    # Position the storm and publish each pair of sprite pointers independently.
    ptr=[hex(0xb967+i) for i in range(6)]
    enable=["b926","b927","b928"]
    for row,flash,pair,masks in [
        (2,False,[84,108,108,108,108,108],[32,0,0]),
        (4,False,[108,84,108,108,108,108],[64,0,0]),
        (7,False,[108,108,84,90,91,92],[0,96,96]),
        (2,True,[84,85,86,87,88,89],[96,96,96]),
        (4,True,[108,84,86,87,88,89],[64,96,96])]:
        seed={**dict.fromkeys(ptr,108),**dict.fromkeys(enable,0),"f603":row}
        _,v=test("2e6a" if flash else "2e11","2eae" if flash else "2e69",seed,ptr+enable,y=3)
        assert v==pair+masks,v
        data=dict(zip(ptr+enable,v))
        data.update({"b966":109,"d015":255})
        _,top=test("1379","138b",data,["47fd","47fe","47ff"])
        _,middle=test("13da","1407",data,["47fd","47fe","d015"])
        _,low=test("142c","1449",data,["47fd","d015"])
        _,last=test("1463","1469",data,["47fe"])
        assert top==pair[:2]+[109] and middle==pair[2:4]+[159|masks[1]]
        assert low==[pair[4],159|masks[2]] and last==pair[5:]
    for phase in range(4):
        _,v=test("2f6d","2f81",{"40":phase,"d41b":0x93,"5680":0x66},["5680"])
        assert v==[0x93 if phase==3 else 0x66]
    # Type 11 indexes three distinct byte tables. The end is exclusive.
    for capacity in (0,4):
        seed={hex(i):0 for i in range(0xb84f,0xb85b)}
        seed.update({"b8e7":13,"b855":20,"b850":2,"b851":8,"b853":4,
                     "b854":2,"b859":8,"b85a":capacity})
        _,v=test("a313","a346",seed,["b84e","b85a","b866"])
        assert v==[49,capacity,49+capacity],v
    # Feed the saved VIC latches to the full foreground pass. Each probe starts
    # with one visible storm, no other contacts and a harmless erase pointer.
    storm={**zero,"b8b2":0,"b895":0xf0,"b92c":0,"b84e":49,"b866":50,"b85a":1,
           "f9b1":0xc0,"f631":2,"fc31":0,"fcb1":0xf1,"b8d8":0,"b8ec":0,
           "b84c":125,"f9fd":0xc0,"fc7d":2,"fcfd":0xf1}
    def contact(mask,dead,points,removed=True,eye=False,**changes):
        data={**storm,"b92b":mask,**changes}
        _,v=test("1906","1938",data,["b8d8","f9b1","f9fd","b92b","b92c"]+score_bytes,steps=2048)
        expected=[int(dead),32 if removed else data["f9b1"],32 if eye else 192,0,0]+bcd(points)
        assert v==expected,(mask,changes,v,expected)
    for mask in (0x30,0x50,0x70):
        contact(mask,True,250)
        contact(mask,True,0,b8ec=1)
        for case in ({"b8b2":1},{"b895":127},{"b85a":0},{"f9b1":64},{"f9b1":128}):
            contact(mask,False,0,False,**case)
    for mask in (0,0x10,0x20,0x40,0x60):
        contact(mask,False,0,False)
    for mask in (0x90,0xb0,0xd0,0xf0):
        contact(mask,True,100,False,True)
    # With a shot and a storm bit set, compare the shot Y shadow with the
    # row-dependent cutoff. Both storm bits together follow the sprite 5 path.
    for row,bit,limit in [(2,32,55),(2,64,0),(2,96,55),(4,32,0),(4,64,95),
                          (4,96,0),(7,32,95),(7,64,0),(7,96,95)]:
        for sy in (54,55,94,95):
            hit=sy<limit
            contact(bit|1,False,250 if hit else 0,hit,f631=row,b80f=sy)
            contact(bit|17,not hit,250,f631=row,b80f=sy)
            for cloak,phase in [(1,240),(0,27)]:
                for mask in (bit|1,bit|17):
                    contact(mask,False,250 if hit else 0,hit,f631=row,b80f=sy,b8b2=cloak,b895=phase)
    # A valid shot removes the storm before the player check. The later
    # player pass sees no eligible slot. The highest shot bit wins.
    contact(0x31,False,250,b80f=54,b8ec=1)
    contact(0x31,True,250,b80f=55)
    contact(0x39,True,250,b80f=54,b812=55)
    contact(0x39,False,250,b80f=55,b812=54)
    for lost in (0,1):
        _,v=test("09ad","09d5",{"b8d8":lost,"b8b6":1,"b874":1},["b8b6"])
        assert v==[3 if lost else 1]
    # All four launch choices, including two speeds for the same vent.
    for index,(column,speed) in enumerate([(9,12),(58,48),(143,24),(143,56)]):
        for mode in (0,1):
            for sample in (0,31,255):
                _,v=test("31ed","3244",{"53":11,"d41b":sample,"b8f6":mode},
                         ["f40b","f48b","f60b","f68b","f50b","f70b","f98b","fb0b"],x=index)
                assert v==[column,128,15,255,sample&63,speed+(sample&31),64,134 if mode else 28],v
    for mode,end in [(0,4),(1,19)]:
        _,v=test("3244","3255",{"b846":11,"b85e":19,"b8f6":mode},["53","52"])
        assert v==[11,end]
    # Reproduce the Planter shot, then vary the trigger, speed override and capacity.
    for tick,sample,threshold,capacity,fired in [(0,11,11,2,True),(16,12,11,2,False),
            (1,0,255,2,False),(0,0,255,0,False),(0,224,255,2,True)]:
        seed={"40":tick,"fb03":threshold,"d41b":sample,"b853":capacity,"b86b":0,
              "b847":19,"b85f":21,"f993":0,"f403":41,"f483":237,"f603":2,
              "f683":2,"b823":31,"b824":15,"f57f":0}
        _,v=test("335c","3434",seed,["f993","f413","f493","f613","f693","f513","f713","fa13"],y=3)
        if fired:
            assert v==[192,41,237,2,2,112 if sample>=224 else 21,27,125],v
        else:
            assert v[0]==0
    for base in (28,134):
        for phase in range(16):
            _,v=test("32c1","330a",{"f803":60,"f883":228,"f403":61,"f603":5,
                   "f483":64*(phase%4),"f683":64*(phase//4),"fb03":base,"e43c":1},
                   ["e43c","e53d"],y=3)
            assert v==[0,base+phase]
    # Delivery pays even when no popup slots exist. Test both visual variants.
    for level in range(1,7):
        for capacity in [0,2]:
            _,v=test("290f","2989",{**zero,"b828":level,"b8d7":level,"b856":capacity,
                     "b84a":24,"b862":26,"f998":0,"f47c":84,"f67c":14},
                     score_bytes+["f998","f418","f498","f618","fa18"],y=124,steps=2048)
            assert v[:4]==bcd(min(level,5)*100)
            if capacity:
                assert v[4:]==[192,84,64 if level<5 else 0,14,25]
            else:
                assert v[4]==0
    for level in range(1,5):
        _,v=test("2a47","2a5f",{"b828":level},[hex(0x4e38+i) for i in range(5)])
        start=0x2a0f+5*(level-1)
        assert v==list(ram[start:start+5])
    # Decoded keyboard events. Frame 1 avoids the cloak drain boundary.
    for key,active,charge,state,expected in [
        (1,0,24,1,1),(1,1,24,1,0),(1,0,0,1,0),(33,0,24,1,0),
        (28,0,24,1,0),(255,1,24,1,1),(1,1,24,2,0)]:
        _,v=test("37ee","383a",{"40":1,"b92d":key,"b8b2":active,"b8b3":charge,"b8b6":state},
                 ["b8b2","b8b3","b81b"])
        assert v==[expected,charge,11 if expected else 15]
    for tick in (0,1,31,32,64,255):
        for charge in (1,6,24):
            _,v=test("37ee","383a",{"40":tick,"b92d":255,"b8b2":1,"b8b3":charge,"b8b6":1},
                     ["b8b2","b8b3"])
            left=charge-int(tick%32==0)
            assert v==[int(left!=0),left]
    for charge in range(25):
        _,v=test("3864","3896",{"b8b3":charge},[hex(0xbb40+i) for i in range(6)])
        assert v==[11+min(4,max(0,charge-4*i)) for i in range(6)]
        _,v=test("38bf","38e8",{"b8b3":charge},["b8b3"])
        assert v==[min(24,charge+1)]
    for key,stock,pending,state in [(33,3,0,1),(33,1,0,1),(33,0,0,1),(33,3,1,1),(33,3,0,2),(1,3,0,1)]:
        _,v=test("383b","3863",{"b92d":key,"b8b5":stock,"b8d6":pending,"b8b6":state},
                 ["b92d","b8b5","b8d6"])
        consumed=key==33 and state==1
        fired=int(consumed and stock>0 and not pending)
        assert v==[255 if consumed else key,stock-fired,pending|fired]
    for phase in range(28):
        _,v=test("41d6","4200",{"b895":phase,"40":17},["b895"],x=0)
        assert v==[phase+1 if phase<27 else 240]
    # Separate effect of a cloak or bomb on shots, rescues and death from tile hits.
    for cloak,phase,blocked in [(0,240,False),(1,240,True),(0,0,True),(0,27,True)]:
        contact(0x31,False,250,b80f=54,b8b2=cloak,b895=phase)
        for tile in (0x86,0x6b):
            data={**storm,"b8b2":cloak,"b895":phase,"b92b":0,"b92c":16,
                  "b8b9":30,"b824":4,"e430":tile,"b8f2":0,"b84d":49,"b865":50,
                  "f831":48,"f8b1":228,"fab1":124,"b8da":127}
            _,v=test("1ce1","1dcd",data,["b8d8","b8f2"],steps=2048)
            assert v==[int(not blocked and tile==0x86),int(not blocked and tile==0x6b)],v
    # One Spore releases four Trailers. Only the repeat pass tests SID OSC3.
    for sid in (0,192,193,255):
        seed={**zero,"b850":1,"b851":4,"b855":0,"b858":0,"b85a":0,"b844":1,"b85c":2,
              "b845":2,"b85d":6,"f981":192,"d41b":sid,"b8d6":1,
              **{hex(0xfc80+i):241 for i in range(1,6)},**{hex(0xf980+i):0 for i in range(2,6)}}
        _,v=test("1c6d","1cd4",seed,score_bytes+["b8de","b8d6","b895"]+
                 [hex(0xf980+i) for i in range(1,6)],steps=10000)
        hit=sid<=192
        assert v==bcd(1750 if hit else 750)+[5 if hit else 1,0,0,32]+[32 if hit else 192]*4
    # Hit eight and later still score. They release their slots immediately.
    seed={**zero,"b850":0,"b851":0,"b854":0,"b855":9,"b858":0,"b85a":0,"b849":1,"b861":10,
          **{hex(0xf980+i):192 for i in range(1,10)},**{hex(0xfc80+i):241 for i in range(1,10)}}
    _,v=test("1c6d","1cd4",seed,score_bytes+["b8de"]+[hex(0xf980+i) for i in range(1,10)],steps=10000)
    assert v==bcd(1350)+[9]+[32]*7+[0,0]
    # Compare both wave counters, the profile selector and the setup tables.
    for wave in range(1,100):
        packed=int(str(wave),16)
        profile=wave if wave<=15 else 10+wave%5+(5 if wave%10==5 else 0)
        i=profile-1
        _,v=test("a1a0","a285",{"b828":wave,"b8d7":packed,"b8ef":3,"b8f6":0},
                 ["b8e7","b8ee","b8ef","b8e8","b850","b851","b855","b853","b854","b85a","b8ed","b856"])
        assert v==[i,8 if wave==1 or wave%5==0 else 3,0,128 if i<12 else 0,
                   ram[0xa134+i],4*ram[0xa134+i],ram[0xa143+i],ram[0xa152+i],ram[0xa161+i],
                   ram[0xa170+i],ram[0xa17f+i],ram[0xa17f+i]],(wave,v)
        stop="0a9c" if (wave+1)%5==4 else "0abb"
        _,v=test("0a84",stop,{"b828":wave,"b8d7":packed},["b828","b8d7"])
        assert v==[wave+1,int(str((wave+1)%100),16)]
        _,v=test("0abb","0acc",dict(zip(["b828","b8d7"],v)),["b828","b8d7"])
        assert v==([95,0x95] if wave==99 else [wave+1,int(str(wave+1),16)])
    for i in range(15):
        _,v=test("a376","a39e",{"b8e7":i},["fa7d"])
        assert v==[ram[0xa18e+i]+33]
        _,v=test("22b9","22e9",{"b8e7":i,"53":3,"f983":0xc0,"41":27},["f703","f715","f983","f995"],x=21)
        assert v==[ram[0x2215+i]]*2+[0xc1,0xc1]
        for sid in (0,15):
            _,v=test("a605","a65a",{"b8e7":i,"d41b":sid},["f503","fb03"],y=3)
            assert v==[ram[0xa5d5+i]+sid,ram[0xa5e4+i]+sid]
    # Stop at the selected entry point, before the movement code runs.
    for state in range(4):
        for visible in (0,128):
            for anti in (0,1):
                for parity in (0,1):
                    target="2466" if anti else ["2171","22f2","23a5","23a5"][state]
                    if not visible and not parity and (anti or state!=1):
                        target="214d"
                    test("20e0",target,{"f983":64+visible+state,"b8f6":anti,"5a":parity},y=3)
    for flags,count,stop in [(0,0,"214d"),(16,7,"1dce"),(16,8,"2158"),(32,8,"1dce"),(0xd1,0,"1dce")]:
        test("20e0",stop,{"f983":flags,"b8db":count},y=3)
    for inside in range(9):
        _,v=test("a1a0","a1fc",{"b828":2,"b8d7":2,"b8ef":inside},["b8ee","b8ef","b8f3"])
        assert v==[inside,0,int(inside==0)]
    for start,stop in [("115c","115e"),("16ff","1701")]:
        r,_=test(start,stop,{},y=3)
        assert r["y"]==127
    _,v=test("a0e5","a0ed",{"f67d":9,"f67e":10,"f67f":11,"f47f":12},["f67d","f67e","f67f","f47f"],steps=4096)
    assert v==[0,10,11,12]
    for active,expected in [(64,27),(0,124)]:
        _,v=test("2619","2635",{"fa95":2,"fb95":27,"f99b":active,"fa82":21},["fa95","fa82"],y=21)
        assert v==[expected,21]
    # A fire input change is consumed even when all four sprites are busy.
    for mask in range(16):
        for old,new in [(0,1),(1,0),(0,0)]:
            r,v=test("9a6f","9a88",{"b801":mask,"b802":old,"b92a":new,"b821":80,"b929":4},
                     ["b801","b802","b80f","b810","b811","b812"])
            j=ram[0x9a5f+mask] if mask<15 and old!=new else None
            if j is not None:
                assert not mask & (1<<j)
            assert v==[mask if j is None else mask|(1<<j),new]+[69 if k==j else 0 for k in range(4)],(mask,v)
    # Count guard, full scan with stale count, and first inactive entry.
    for count,left,right,target in [(2,0,0,None),(0,64,192,None),(1,64,0,20),(0,128,0,19)]:
        r,v=test("335c","3434",{"40":0,"fb03":255,"d41b":11,"b853":2,"b86b":count,
                 "b847":19,"b85f":21,"f993":left,"f994":right,"f403":41,"f603":2,
                 "b823":31,"b824":15,"f57f":0,"fa13":6,"fa14":7,"fa15":8},
                 ["fa13","fa14","fa15"],y=3,x=47)
        assert v==[125 if j==target else j-13 for j in range(19,22)] and r["x"]==47
    # Score is independent of which popup is erased. Equal minima keep the first.
    for flags,times,j in [([192,192,192],[8,2,6],1),([192]*3,[2,2,6],0),
                          ([192,0,0],[1,0,0],1),([192]*3,[5,4,3],2)]:
        seed={**zero,"b828":3,"b8d7":3,"b856":3,"b84a":24,"b862":27,"f47c":84,"f67c":14}
        for k in range(3):
            for base,value in [(0xf980,flags[k]),(0xfa00,times[k]),(0xf800,60),(0xf880,228)]:
                seed[hex(base+24+k)]=value
        _,v=test("290f","2989",seed,score_bytes+["fa18","fa19","fa1a"],y=124,steps=2048)
        assert v==bcd(300)+[25 if k==j else t for k,t in enumerate(times)],v
    # First vent is column 9. Track writes until the common update begins.
    for mode,count,busy,player,j in [(0,2,2,9,2),(0,3,3,9,None),(1,3,3,9,3),
                                     (1,8,0,9,None),(1,0,8,9,None),(0,0,0,80,None)]:
        seed={"b852":8,"b846":11,"b85e":19,"b86a":count,"d41b":0,"b823":player,"b8f6":mode}
        for k in range(8):
            seed[hex(0xf98b+k)]=64 if k<busy else 0
            seed[hex(0xf40b+k)]=99
        _,v=test("3198","3244",seed,[hex(0xf40b+k) for k in range(8)])
        assert v==[9 if k==j else 99 for k in range(8)],(seed,v)
    # Two storm candidates, independent world positions. Last visible index wins.
    for x1,x2,chosen in [(51,60,50),(60,51,50),(51,95,49),(95,60,50),(95,96,124)]:
        seed={"b85a":2,"b84e":49,"b866":51,"b82f":45,"b830":84,"f47f":45,"f4ff":0,
              "f9b1":64,"f9b2":64,"f431":x1,"f432":x2,"f631":2,"f632":4,"d41b":0}
        _,v=test("2cf6","2e10",seed,["52","b80c","b80d","b926","f9b1","f9b2"],steps=1024)
        half=0 if chosen==124 else 12+4*((x1 if chosen==49 else x2)-45)
        assert v==[chosen,half,half,{49:32,50:64,124:0}[chosen],192 if chosen==49 else 64,192 if chosen==50 else 64],v
    # The IRQ copies eight shadows and assembles the high X bits in reverse order.
    for mask in (0,1,128,0x53,255):
        seed={}
        pixels=[]
        for j in range(8):
            seed[hex(0xb807+j)]=j+10+(128 if mask&(1<<j) else 0)
            seed[hex(0xb80f+j)]=70+j
            seed[hex(0xb817+j)]=j+1
            pixels.extend([20+2*j,70+j])
        _,v=test("138b","13b5",seed,[hex(0xd000+j) for j in range(17)]+[hex(0xd027+j) for j in range(8)])
        assert v==pixels+[mask]+list(range(1,9)),v
    # Planter at phase 1, then aligned Planter over the same two cells.
    dest=["e47d","e47e","44a5","d8a5","4960"]
    state={"4a":0xf4,"4b":0xa7,"5b":1,"44a5":0,"d8a5":11}
    for j,offset,expected in [(2,4,[45,46]),(3,0,[44,46])]:
        _,v=test("2a78","2aba",{**state,"53":j,"4e":125,"4f":228,hex(0xf900+j):offset},dest,y=j)
        assert v==expected+[0,11,0x14]
        state.update(zip(dest,v))
    _,v=test("11eb","124a",state,dest,x=125,y=5)
    assert v==[44,46,44,11,0x14]
    _,v=test("2ad0","2b05",{**state,"4c":125,"4d":228,"53":2},dest[:2],a=4)
    assert v==[0,0]
    # Two active Planters converge through the full movement and drawing loop.
    s={'53':2,'52':4,'b82f':45,'b830':84,'40':1,'b8f6':0,'5a':0}
    for j,x,frac,d in [(2,59,192,0),(3,60,64,1)]:
     for base,value in [(0xf980,192),(0xf400,x),(0xf480,frac),(0xf500,64),(0xf580,d),(0xf600,4),(0xf680,128),(0xfe00,4),(0xf800,x),(0xf880,228),(0xf900,32+frac//16)]:
      s[hex(base+j)]=value
    _,v=test("20e0","2158",s,["f402","f403","f482","f483","f602","f603","f682","f683","f982","f983","e43c","e53c"],y=2,steps=2048)
    assert v==[60,60,0,0,4,4,128,128,192,192,65,66]
    # Motion uses the next camera position while the blitter uses a saved copy.
    for start,frac,direction,coarse,fraction in [(207,240,0,0,16),(0,16,1,207,240)]:
        _,v=test("10be","119c",{"f47f":start,"f4ff":frac,"f57f":34,"f5ff":direction,
                 "b929":15,"b88b":7-(frac>>5),"57":208 if start>=169 else 0},
                 ["b8b9","b8b8","b91a","f47f","f4ff","b88b","b82f","b830","57"])
        assert v==[start,frac,7-(frac>>5),coarse,fraction,7-(fraction>>5),coarse,coarse+39,208 if coarse>=169 else 0],v
    for start in range(208):
        _,v=test("115c","119c",{"f47f":start,"f4ff":32*(start%8),"f57f":0},
                 ["b82f","b830","57","b88b"])
        assert v==[start,start+39,208 if start>=169 else 0,7-start%8]
        _,v=test("16e1","16f0",{"b8b9":start},["b823"])
        assert v==[(start+19)%208]
    for coarse in (0,168,169,200,207):
        for x in (0,1,38,39,40,167,168,169,200,207):
            r,_=test("2b48","2b5d",{"f403":x,"57":208 if coarse>=169 else 0,
                     "b82f":coarse,"b830":coarse+39},y=3)
            assert (r["p"]&1)==int((x-coarse)%208<40),(coarse,x)
    for fine in range(8):
        for begin,end,value in [("1310","131f",fine&6),("147c","1489",fine)]:
            _,v=test(begin,end,{"b91a":fine},["d016","d018"])
            assert v==[16|value,18 if begin=="1310" else 24]
    for start in (0,168,169,200,207):
        for offset in range(0,40,8):
            _,v=test("12a9","12d4",{"b8b9":start,"b91b":255},
                     [hex(0x4680+40*row+x) for row in range(4) for x in range(offset,offset+8)],steps=512)
            assert v==list(range(start+offset,start+offset+8))*4
    for base in range(0x6000,0x8000,0x800):
        assert ram[base:base+320]==ram[base+208*8:base+248*8]
    for tick in (1,2,252,253,254,255):
        _,v=test("127e","12a8",{"b837":tick,"b8b9":207,"3cd":255,"3ce":254,"3f8":255,"3f9":123},
                 ["5b","3cd","3ce","3f8","3f9"],steps=1024)
        assert v==[min(255,tick+2)]+([2,0,2,123] if tick==1 else [255,254,255,123]),v
    # The main loop takes one step per visit. The next visit can catch up.
    for clock in (0,1,76,77,254):
        test("0939","0943" if clock&1 else "0940",{"b842":clock})
    for count in (0,31,32,33,128,255):
        _,v=test("0943","095d",{"b83a":count,"b837":109,"b842":108},["b83a","b837","b842"])
        assert v==([count,109,109] if count>=128 else [255]*3 if count>=32 else [count+1,109,109])
    for clock in (6,7,8,9):
        for addr,start,go,skip in [("b841","095d","0965","096e"),("b83e","096e","0976","09a0"),
                                   ("b840","2cd8","2ce0","2ce9")]:
            test(start,go if clock<8 else skip,{addr:clock,"b837":8})
        _,v=test("0968","096e",{"b841":clock},["b841"])
        assert v==[clock+2]
    for tick in (1,77,243,251):
        for phase in (0,127,128,240):
            for count,trailers in [(17,3),(17,4),(8,0),(18,0)]:
                _,v=test("0979","09a0",{"b837":tick,"b895":phase,"b86d":count,"b869":trailers},["b83e"])
                delay=16 if phase<128 else 12 if count+trailers//4>=18 else 8
                assert v==[min(255,tick+delay)]
    # Android colour queue. The next pass resets the old cells before painting new ones.
    for span in (0,1,40):
        _,v=test("9d20","9d87",{"b962":1,"b948":0,"b950":12,"b958":1,"b961":1,
            "b930":4,"b938":125,"b8b9":120,"b940":span,"d8a5":14,"d8a6":14,"d8cd":14},
            ["d80c","d80d","d8a5","d8a6","d8cd","b962"])
        assert v==[14,14,10,10 if span==1 else 14,10 if span==40 else 14,1],v
    # Hit the only exposed quarter. Tile IDs encode their original offsets.
    pair={**zero,"b849":3,"b861":5,"b8da":127,"b8ec":0,"b856":0}
    for j in (3,4):
        for base,value in [(0xf980,192),(0xf800,64),(0xf880,228),(0xfa80,124),(0xfc00,0),(0xfc80,241)]:
            pair[hex(base+j)[2:]]=value
    for offset in range(0,64,4):
        for k,(dx,dy) in enumerate([(0,0),(1,0),(1,1),(0,1)]):
            code=ram[0xa7f4+offset+k]
            if not code:
                continue
            rule=ram[0xa6c0+code]
            assert rule==6+64*dx+32*dy
            r,v=test("1a47","1aca",{**pair,"58":64+dx,"59":228+dy,"f984":0},
                     ["58","59","f983"]+score_bytes,a=code,steps=2048)
            assert r["p"]&1 and v==[64,228,32]+bcd(150),(code,v)
    # Both indices share their drawn origin. An excluded match aborts the search.
    for changes,expected in [({},3),({"f983":64},4),({"f983":128},4),({"f803":63},4),
                             ({"f883":227},4),({"b8da":3},0),({"fa83":127},0),
                             ({"b8da":4},3),({"f983":0,"f984":0},0),({"f403":90,"f603":11},3)]:
        r,v=test("1a47","1aca",{**pair,"58":64,"59":228,**changes},["f983","f984"]+score_bytes,a=44,steps=2048)
        assert (r["p"]&1)==int(bool(expected)) and v[2:]==bcd(150 if expected else 0)
        if expected:
            assert v[expected-3]==32
    # Enter through the shot scan. Direction, first nonzero rule, reach and the Y threshold.
    for direction in (0,1):
        step=1 if direction else -1
        for distance in range(4):
            for y in (151,152):
                x=64+step*distance
                data={**pair,"f803":x,"f883":239,"b92c":1,"b92b":0,"b801":1,"b803":direction,
                      "b807":89 if direction else 85,"b80f":y,"b8b9":44,"b8b8":0,hex(0xef00+x):44}
                _,v=test("1906","1938",data,["f983","b801","b92c"]+score_bytes,steps=2048)
                hit=distance<3
                assert v==[32 if hit else 192,int(not(hit and y>=152)),0]+bcd(150 if hit else 0),(data,v)
    for obstacle in (0,0x1c,0x74,0x86,0x5d):
        r,v=test("19d8","1a46",{**pair,"b807":85,"b803":0,"b80f":63,"b8b9":44,"b8b8":0,
              "e440":obstacle,"e43f":44,"f803":63,"b848":21,"b860":22},["f983"],y=0,steps=2048)
        assert v==[192 if obstacle else 32],(obstacle,v)
    # Test the player's six cells and the bottom-row fallback separately.
    for row in (4,15):
        for dx in range(-1,4):
            for dy in (-1,0,1,2):
                address=0xe000+256*(row+dy)+48+dx
                data={"b8b2":0,"b895":240,"b92c":16,"b92b":0,"b8b9":30,"b824":row,
                      "b8d8":0,hex(address):0x86}
                _,v=test("1ce1","1dcd",data,["b8d8"])
                assert v==[int(0<=dx<=2 and dy in ((0,1) if row==4 else (-1,0)))],(row,dx,dy,v)
    # Trailer fragments need an adjacent tile with rule bit 7. Diagonals do not qualify.
    for neighbour in (0xe43f,0xe441,0xe340,0xe540,0xe341,None):
        data={"58":64,"59":228,"b845":3,"b85d":4,"f983":192,"b8da":127}
        if neighbour:
            data[hex(neighbour)]=0x12
        r,v=test("1a47","1a91" if neighbour in (0xe43f,0xe441,0xe340,0xe540) else "1aca",
                 data,["58","59"],a=0x19)
        if neighbour in (0xe43f,0xe441,0xe340,0xe540):
            assert v==[neighbour&255,neighbour>>8]
    # Projectiles only need one surviving tile. Other three cells hold non-target codes.
    for k,tile in enumerate([0x35,0x36,0x37,0x38]):
        dx,dy=[(0,0),(1,0),(1,1),(0,1)][k]
        masked=dict.fromkeys(["e440","e441","e540","e541"],0x74)
        masked[hex(0xe440+dx+256*dy)[2:]]=tile
        _,v=test("19d8","1a46",{**pair,**masked,"b807":85+4*dx,"b803":0,"b80f":63+8*dy,
            "b8b9":44,"b8b8":0,"f984":0},["f983"]+score_bytes,y=0,steps=2048)
        assert v==[32]+bcd(150)
    # No shot latch means no shot probe. A terrain screen code does not enter the player scan.
    for latch in (0,1,16):
        data={**pair,"b92b":0,"b92c":latch,"b8b9":44,"b8b8":0,"b803":0,"b807":85,
              "b80f":63,"e440":44,"b824":15,"b8b2":0,"b895":240,"b8d8":0,"4692":0x86}
        for key in ("fc04","fc84","fa84","f804","f884","f984"):data.pop(key)
        _,v=test("1906","1938",data,["f983","b8d8","b92b","b92c"],steps=2048)
        assert v==[32 if latch==1 else 192,0,0,0],v
    for frac in (0,63,64,127,128,191,192,255):
        for q in range(4):
            _,v=test("19d8","1a3b",{"b803":0,"b807":85+q,"b80f":63,"b8b9":44,
                "b8b8":frac,"e440":44,"e441":44},["58","59"],y=0)
            assert v==[64+int(frac+64*q>=256),228]
    # Build the height map with the real indexed STA. The western vent wraps X.
    marked=set(range(8,18))|set(range(51,67))|set(range(76,106))|set(range(136,152))
    for base in range(0,264,32):
        cols=range(base,min(base+32,264))
        _,v=test("37b3","37df",{},[hex(0xf000+x) for x in cols],steps=2048)
        assert v==[255 if x in marked or x>=258 else 0 for x in cols]
    # Start a vertical sweep only on the wrong side of the local flight threshold.
    for column in range(208):
        for row in (3,4,5):
            climbing=column in marked
            start=(row>4)==climbing
            scaled=column&1
            _,v=test("2191","21b8" if start else "21c5",
                     {"f403":column,hex(0xf000+column):255 if climbing else 0,
                      "f603":row,"fe03":4,"283":scaled},["fd83"],y=3)
            assert v==([8 if scaled else 2] if start else [0])
    for sid in range(4):
        _,v=test("a635","a64c",{"d41b":sid},["f603","fe03"],y=3)
        assert v==[2+sid,3+2*sid]
    for row,speed,direction,expected in [(3,20,0,[22,0,2]),(4,20,0,[18,0,2]),
                                          (4,2,0,[0,0,2]),(4,0,0,[0,1,0]),
                                          (4,112,1,[112,1,2]),(3,1,1,[0,0,0])]:
        _,v=test("21b8","21c5",{"f603":row,"f703":speed,"f783":direction,"fe03":4,
                 "fd83":2,"b8e6":112},["f703","f783","fd83"],y=3)
        assert v==expected,v
    for row in (10,11):
        for frac in (127,128):
            for adjust in (0,2):
                stop="21b8" if adjust else "2224" if row==10 and frac==127 else "2191"
                test("2171",stop,{"f603":row,"f683":frac,"fd83":adjust},y=3)
    for mask in (0,128):
        for sample in (127,128):
            for frac in (63,64):
                allowed=frac<64 and not (mask&sample)
                test("2224","226a" if allowed else "22f0",
                     {"b8dd":0,"b8ed":1,"b878":0,"b854":1,"d41b":sample,"b8e8":mask,
                      "f483":frac,"fd83":0,"b8f3":0},y=3)
    # The half-rate pass scales both speeds and acceleration once. Restore on draw.
    for scaled in (0,1):
        _,v=test("21cd","21e5",{"53":3,"283":scaled,"f503":31,"f703":13,"fd83":2},
                 ["f503","f703","fd83","283"],y=3)
        assert v==([31,13,2,1] if scaled else [62,26,8,1])
    _,v=test("2a60","2a78",{"53":3,"283":1,"f503":62,"f703":26,"fd83":8},
             ["f503","f703","fd83","283"],y=3)
    assert v==[31,13,2,0]
    # The alternate deployment path skips the human search and supplies $7C.
    for count in (0,1,7,8):
        for x in (88,89,90):
            for busy in (0,1):
                allowed=count in (1,7) and x==89 and not busy
                r,v=test("2224","2272" if allowed else "22f0",
                         {"b8dd":busy,"b8ed":2,"b878":0,"b854":2,"b8e8":0,
                          "b8f3":1,"b8ef":count,"f403":x},["b8dd"],y=3)
                assert v==[busy+int(allowed)] and (not allowed or r["x"]==124)
    # Android retargeting uses a signed byte difference and one's complement.
    for x in range(208):
        for origin in (0,60,207):
            r,v=test("2894","28e7",{"40":32,"b84d":26,"b865":27,"f415":origin,
                      "f41a":x,"f99a":64},["42"],y=21)
            score=origin-x if x<=origin else x-origin-1
            found=score<20
            assert (r["p"]&1,r["x"])==(int(found),26 if found else 124),(origin,x,r)
            if found:
                assert v==[score]
    for tick in range(64):
        r,_=test("2894","28e7",{"40":tick,"b84d":26,"b865":28,"f415":60,
                 "f41a":61,"f41b":60,"f99a":64,"f99b":64},y=21)
        assert r["x"]==(26 if tick%32==0 else 124)
    for x,direction in [(40,None),(41,1),(59,1),(60,0),(80,0),(81,None)]:
        for sid in (0,1):
            _,v=test("2673","26c7",{"40":32,"b84d":26,"b865":27,"f415":60,
                     "f41a":x,"f99a":64,"fa95":124,"d41b":sid},["fa95","f595"],y=21)
            assert v==([124,sid] if direction is None else [26,direction])
    # An active target is retained. Ground contact can remove an unrelated human.
    for fraction in (0,43,44,63,64,107,108,240):
        for target in (59,60,61):
            data={**zero,"40":32,"53":21,"b84d":26,"b865":28,"f415":60,"f495":fraction,
                  "f515":20,"f595":0,"f995":64,"fa95":27,"f41a":target,"f41b":59,
                  "f99a":64,"f99b":64,"b8ee":2,"b82f":100,"b830":139,
                  "fc15":0,"fc95":241,"fc1a":2,"fc9a":241}
            _,v=test("2673","2727",data,["f995","f99a","f99b","b8ee","f595"]+score_bytes,y=21,steps=1024)
            hit=60+(fraction+20)//256==target and fraction//64!=(fraction+20)//64
            assert v==([32,32,64,1,0] if hit else [64,64,64,2,0])+bcd(0),(fraction,target,v)
    for x in (45,75):
        for direction in (0,1):
            _,v=test("2601","2635",{"fb95":26,"f99a":64,"f41a":x,"f415":60,"f59a":direction,
                     "f995":193},["fa95","f595","f515","f995"],y=21)
            assert v==[26,direction,20,192]
    for tick in (0,2):
        _,v=test("28e8","290e",{"b841":tick,"b859":2,"b84d":26,"b865":28,
                 "f99a":64,"f99b":64,"f41a":85,"f41b":86,"f59a":1,"f59b":0},["f59a","f59b"])
        assert v==([0,1] if tick==0 else [1,0])
    # On a human pass alternate even and odd indices. Tick zero has its own direction reset.
    for clock in (2,4,6,8):
        _,v=test("27c4","2851",{"b841":clock,"b859":2,"b84d":26,"b865":28,
                 "f99a":64,"f99b":64,"f41a":85,"f41b":86,"f51a":32,"f51b":32,
                 "b82f":0,"b830":39},["f49a","f49b"],steps=1024)
        assert v==([0,32] if clock&2 else [32,0])
    # The HUD uses a remembered event column even after an Android moves away.
    for active,time_left,pair_codes in [(0,3,[10,10]),(1,1,[10,10]),(1,3,[17,18])]:
        _,v=test("9fff","a04b",{"b8f5":time_left,"b86c":active,"b8f4":97,
                 "b823":60},["bb33","bb34"])
        assert v==pair_codes
    for event,player,pair_codes in [(20,60,[19,20]),(207,0,[19,20]),(0,207,[17,18])]:
        _,v=test("a019","a04b",{"b8f4":event,"b823":player},["bb33","bb34"])
        assert v==pair_codes
    print("All CPU probes passed")
finally:
    proc.stdin.close()
    proc.wait()
