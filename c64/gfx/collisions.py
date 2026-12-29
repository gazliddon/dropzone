"""Build the offline collision rule inspector from game.bin and the controlled VICE log."""
from pathlib import Path
import json
folder=Path(__file__).resolve().parent
ram=bytes(0x820)+(folder.parent/'game.bin').read_bytes()
rules=list(ram[0xa6c0:0xa7c0])
captures=[]
for line in (folder.parent/'evidence/shot-placement.log').read_text().splitlines():
    w=line.split()
    if w[1]=='cell':
        frame=int(w[0])
        cell=int(w[2],16)
        code=int(w[4],16)
        rule=rules[code]
        assert rule==int(w[6],16)
        captures.append([frame,cell,code,None])
    if w[1]=='type':
        assert rule&15==int(w[2])
        assert cell-(1 if rule&64 else 0)-(256 if rule&32 else 0)==int(w[6],16)==int(w[8],16)
        captures[-1][-1]=int(w[4])
assert len(captures)==5
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Dropzone · Collision inspector</title><style>
*{box-sizing:border-box}body{background:#0b121c;color:#e9f2ff;font:16px/1.5 system-ui;margin:auto;max-width:1060px;padding:3vw}
small,b,a{color:#7be1cb}small{letter-spacing:.14em}h1{font-size:clamp(32px,4vw,46px);letter-spacing:-.045em;margin:4px 0 12px}
h2{font-size:19px;margin:0 0 10px}section{background:#142031;border:1px solid #2b394b;border-radius:14px;padding:18px;margin-bottom:14px;min-width:0}p{color:#bdcbdf}main{display:grid;grid-template-columns:1.12fr 1fr;gap:14px}
nav{display:flex;flex-wrap:wrap;gap:7px}button{background:#1c3047;color:inherit;border:1px solid #455870;padding:8px 12px;cursor:pointer;border-radius:6px;font:inherit}button:hover,button:focus-visible,button[aria-pressed=true]{outline:2px solid #ffce85;z-index:1}
#tiles{display:grid;grid-template-columns:repeat(16,1fr);gap:2px}#tiles button,i{aspect-ratio:1;image-rendering:pixelated;background-image:url(playfield.png);background-size:1600% 1600%;padding:0;border-radius:1px}
#tiles button{border:0;border-bottom:3px solid var(--type)}i{display:block;width:100px;flex:none}
header{display:flex;align-items:center;gap:16px}code,output{font:14px/1.65 monospace;color:#ffce85}output{display:block;margin-top:14px}#legend{font-size:13px;display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}
@media(max-width:740px){main{grid-template-columns:1fr}section{padding:12px}i{width:75px}}
</style><small>DROPZONE / C64 · $A6C0–$A7BF</small><h1>From character to object</h1>
<section><h2>Five cell reads in PAL VICE</h2><nav id=events></nav><output id=trace></output>
<p>Shots were positioned over Planter graphics. The VIC-II supplied the collision bits. The game then read the world map, which could already have changed since the screen copy. The numbers identify the recorded raster passes.</p></section>
<main><section><h2>Character codes</h2><div id=tiles></div><div id=legend></div>
<p>Choose a character to decode its rule. The underline shows the type. Graphics use the editing palette.</p></section>
<section><header><i id=glyph></i><div><h2 id=title></h2><code id=bytes></code></div></header>
<p id=action></p><output id=origin></output>
<h2>Try a partly covered Planter</h2><p>Choose the only exposed cell. All four were tested separately with the other three covered by character $74.</p>
<nav id=parts></nav><output id=part></output>
<p>With two eligible Planters at that origin the lower index wins. If that first match or its link equals the saved object index, the search stops without awarding a hit.</p></section></main>
<a href="../evidence/shot-placement.log">Controlled VICE trace</a> · <a href="Enemies.html#planter">Planter graphics</a> · <a href="../notes/collision-resolution.md">Collision notes</a>
<script>
const rules=RULES,events=EVENTS,el=id=>document.getElementById(id),hex=n=>'$'+n.toString(16).toUpperCase().padStart(2,'0')
const names={0:'No rule',1:'Spore',2:'Trailer',4:'Enemy bullet',5:'Android',6:'Planter family',10:'Human'}
const colours={0:'#42546a',1:'#ffa76d',2:'#c293fb',4:'#ff788c',5:'#76baff',6:'#7be1cb',10:'#ffe585'}
function pos(k){return (k%16)*100/15+'% '+Math.floor(k/16)*100/15+'%'}
function btn(id,name,click){let b=document.createElement('button');b.textContent=name;b.onclick=click;el(id).appendChild(b);return b}
function mark(id,j){Array.from(el(id).children).forEach((b,k)=>b.setAttribute('aria-pressed',k===j))}
function select(k,hit=-1,part=-1){
 const r=rules[k],t=r&15
 mark('tiles',k);mark('events',hit);mark('parts',part)
 el('glyph').style.backgroundPosition=pos(k)
 el('title').textContent=hex(k)+' · '+names[t]
 el('bytes').textContent=hex(0xa6c0+k)+' → '+hex(r)+' · type '+t
 el('action').textContent=({0:'No object hit. A nonzero character still stops the shot scan. Code zero lets it continue.',2:'Search left, right, up and down for a neighbour whose rule has bit 7 set. '+(r&128?'This tile can itself serve as that neighbour.':''),4:'Shots cannot destroy this tile. The player contact check requests life loss unless protected.',10:'An eligible player can collect this human. A shot uses the ordinary object search.'})[t]||'Find an active, drawn object in the type range using its saved draw position.'
 el('origin').textContent=[0,2,4].includes(t)?'':'Origin correction · '+(r&64?'left 1':'same column')+' / '+(r&32?'up 1':'same row')
 el('trace').textContent='Select a recorded read above or inspect a rule below.'
 if(hit>=0){
  const [frame,addr,code,j]=events[hit]
  el('trace').textContent='Pass '+frame+' · '+hex(addr)+' → character '+hex(code)+' → rule '+hex(r)+(j===null?' → no target':' → '+hex(addr-((r&64)?1:0)-((r&32)?256:0))+' → '+names[t]+' index '+j)
 }
 el('part').textContent=part<0?'':hex([0xe440,0xe441,0xe540,0xe541][part])+' → '+hex(k)+' → origin $E440 · 150 points'
}
events.forEach(([frame,addr,k],j)=>btn('events',frame+' · '+hex(k),()=>select(k,j)))
rules.forEach((r,k)=>{const b=btn('tiles','',()=>select(k));b.title=hex(k)+' · '+names[r&15];b.setAttribute('aria-label',b.title);b.style.backgroundPosition=pos(k);b.style.setProperty('--type',colours[r&15])})
el('legend').innerHTML=Object.keys(names).map(t=>'<span style="color:'+colours[t]+'">'+names[t]+'</span>').join('')
;[53,54,56,55].forEach((k,i)=>btn('parts',['Top left','Top right','Bottom left','Bottom right'][i],()=>select(k,-1,i)))
select(events[2][2],2)
</script></html>"""
(folder/'Collisions.html').write_text(html.replace('RULES',json.dumps(rules)).replace('EVENTS',json.dumps(captures)))
