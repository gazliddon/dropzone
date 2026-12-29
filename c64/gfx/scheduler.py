"""Build the offline inspector and validate paired foreground events."""
from pathlib import Path
import csv,json,statistics
here=Path(__file__).resolve().parent
waves={}
for wave in (1,16):
    with (here.parent/'evidence/scheduler.csv').open() as f:
        rows=[[int(x,16 if j==2 else 10) for j,x in enumerate(r)] for r in list(csv.reader(f))[1:] if int(r[0])==wave]
    trace=[[] for _ in range(211)]
    start=None
    pairs=[]
    frame=0
    for r in rows:
        _,n,pc,line,cycle,tick,clock=r[:7]
        if pc==0xcfa:
            frame+=1
        assert n==frame
        trace[n].append(r[2:])
        if pc==0x933:
            assert start is None and tick==clock+1
            start=r
        if pc==0x940:
            assert start and clock%2==0
        if pc==0x943:
            assert start and clock==start[6]
            pairs.append((start[1],n))
            start=None
    assert frame==210
    assert len(pairs)==(133 if wave==1 else 132)
    assert sum(a!=b for a,b in pairs)==(0 if wave==1 else 10)
    assert bool(start)==(wave==16)
    waves[wave]=trace
    print(wave,[a for a,b in pairs if a!=b])
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Dropzone · AI scheduling</title>
<style>
*{box-sizing:border-box}body{max-width:1060px;margin:auto;padding:3vw;color:#eef5ff;background:#0c131e;font:16px/1.5 system-ui}
small,a,output{color:#75dfcc}small{letter-spacing:.15em}h1{font-size:clamp(30px,4vw,48px);margin:8px 0;letter-spacing:-.045em}h2{font-size:20px;margin:0}p{color:#bfccdf}section{background:#142030;border:1px solid #2a3b50;padding:18px;border-radius:12px;margin:12px 0}header,nav{display:flex;align-items:center;flex-wrap:wrap;gap:10px;justify-content:space-between}nav{justify-content:start}button{background:#23344c;color:inherit;font:inherit;border-radius:7px;border:1px solid #486283;padding:6px 10px;cursor:pointer}button:hover{border-color:#75dfcc}
input{width:100%;accent-color:#75dfcc}main{display:grid;grid-template-columns:1fr 1fr;gap:12px}svg{width:100%;cursor:crosshair;margin:8px 0}table{width:100%;border-collapse:collapse;font:14px/2 monospace}td,th{text-align:right;border-bottom:1px solid #324357}td:first-child,th:first-child{text-align:left}b{color:#ffd084}em{color:#83baff;font-style:normal}code,output{font:15px monospace} @media(max-width:720px){main{display:block}section{padding:12px}table{font-size:12px}}
</style>
<small>DROPZONE / PAL VICE · 210 FRAME UPDATES</small><h1>When the AI falls behind</h1>
<p>Each column spans one frame update to the next. Compare the foreground loop on wave 1 and a controlled wave 16. <b>Amber</b> marks an object pass still running at the next clock tick.</p>
<section><header><h2>Recorded calls</h2><output id=which></output></header>
<div id=chart></div><input type=range min=1 max=210 value=108 id=pick aria-label="Frame update">
<nav><button data-j=21>Humans start</button><button data-j=77>First pass</button><button data-j=107>Overrun</button><button data-j=108>Catch-up</button><button data-j=109>Reset</button><button data-j=142>After activation</button></nav>
<p>Rows show calls at their entry points. A dot records a call, not its duration. The last column is the capture boundary.</p></section>
<main><section id=first></section><section id=late></section></main>
<p>Line and cycle locate the event on the PAL raster. Tick and AI show <code>play_clock</code> and <code>object_update_clock</code> before each instruction. The tick advances at $0CFA. The AI clock advances at $0943. The storm and NMEYE event belongs to the next frame handler before its tick advance.</p>
<p>Both runs started from disk entry with a cloak event. Wave 16 used a controlled completion of wave 15 with eight humans rescued. The final wave 16 pass was still running when recording stopped.</p>
<a href="../evidence/scheduler.csv">Raw trace</a> · <a href="Waves.html">Wave tables</a> · <a href="Terrain.html#timing">Column timings</a>
<script>
const waves=DATA,el=id=>document.getElementById(id),names={0xcfa:'Tick',0x933:'AI start',0x940:'Spore / Trailer',0x943:'AI finish',0x965:'Humans',0x976:'Scanner',0x2ce0:'Storm / Eye'}
const lines=[0x933,0x940,0x965,0x976,0x2ce0]
function chart(w){
 let svg='<svg viewBox="0 0 960 117" aria-label="Wave '+w+' calls"><text x="1" y="13" fill="#fff" font-size="15">Wave '+w+'</text>'
 let running=false
 lines.forEach((pc,k)=>svg+='<text x="1" y="'+(33+19*k)+'" fill="#b7cbe5" font-size="13">'+names[pc]+'</text>')
 waves[w].forEach((events,n)=>{
  if(!n)return
  const x=116+(n-1)*4
  for(let [pc] of events){
   if(pc===0x933)running=true
   if(pc===0x943)running=false
   const k=lines.indexOf(pc)
   if(k>=0)svg+='<rect x="'+x+'" y="'+(23+k*19)+'" width="3" height="11" fill="'+(k===3?'#83baff':'#75dfcc')+'"/>'
  }
  if(running&&n<210)svg+='<rect x="'+x+'" y="7" width="4" height="12" fill="#ffd084"/>'
 })
 return svg+'<rect id="mark'+w+'" width="6" height="116" fill="none" stroke="white"/></svg>'
}
function select(n){
 el('which').textContent='Update '+n+' / 210'
 el('pick').value=n
 for(const w of [1,16]){
  el('mark'+w).setAttribute('x',115+(n-1)*4)
  let events=waves[w][n]
  el(w===1?'first':'late').innerHTML='<header><h2>Wave '+w+'</h2><output>'+(w===1?'0 of 133':'10 of 132')+' crossed a tick</output></header><table><tr><th>Event</th><th>Line</th><th>Cycle</th><th>Tick</th><th>AI</th></tr>'+events.map(([pc,l,c,t,o])=>'<tr><td>'+names[pc]+'</td><td>'+l+'</td><td>'+c+'</td><td>'+t+'</td><td>'+o+'</td></tr>').join('')+'</table>'
 }
}
el('chart').innerHTML=chart(1)+chart(16)
el('pick').oninput=e=>select(+e.target.value)
document.querySelectorAll('[data-j]').forEach(b=>b.onclick=()=>select(+b.dataset.j))
document.querySelectorAll('svg').forEach(g=>g.onclick=e=>{let r=g.getBoundingClientRect();select(Math.max(1,Math.min(210,1+Math.floor(((e.clientX-r.left)*960/r.width-116)/4))))})
select(108)
</script></html>"""
(here/'Scheduler.html').write_text(html.replace('DATA',json.dumps(waves,separators=(',',':'))))
