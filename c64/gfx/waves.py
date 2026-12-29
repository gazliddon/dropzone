from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
ram=bytes(0x820)+(root/'game.bin').read_bytes()
data=[list(ram[a:a+15]) for a in [0xa134,0xa143,0xa152,0xa161,0xa170,0xa17f,0xa18e,0xa5d5,0xa5e4,0x2215]]
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Dropzone · Wave tables</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1060px;padding:4vw 3vw;background:#0c121b;color:#e5edf7;font:16px/1.5 system-ui}a,small,b,output{color:#73e3ca}h1{font-size:clamp(30px,5vw,54px);letter-spacing:-.05em;margin:.3em 0}h2{font-size:20px;margin:0 0 12px}small{letter-spacing:.15em}section{background:#141f2e;border:1px solid #2a394e;padding:20px;border-radius:14px;min-width:0}main{display:grid;grid-template-columns:1.1fr 1fr;gap:15px;margin:16px 0}input,select,button{accent-color:#73e3ca;color:inherit;font:inherit}select,button,input[type=number]{padding:6px;background:#202f43;border:1px solid #46607a;border-radius:6px}button{cursor:pointer;min-width:42px}button:hover{border-color:#73e3ca}input[type=range]{flex:1;min-width:110px}nav{display:flex;gap:9px;align-items:center;flex-wrap:wrap}table{width:100%;border-collapse:collapse;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:5px 2px;border-bottom:1px solid #26354a}td:first-child,th:first-child{text-align:left}th,p{color:#b2c3d7}code,output{font:15px monospace;overflow-wrap:anywhere}output{display:block;margin:16px 0}strong{color:#ffcb82} @media(max-width:730px){main{grid-template-columns:1fr}section{padding:14px}}</style>
<small>DROPZONE / C64 &nbsp; · &nbsp; FRESH WAVE SETUP</small><h1>Wave <span id=num></span> &nbsp;<strong id=eventName></strong></h1>
<nav><input aria-label="Wave" type=range min=1 max=99 value=1 id=w> Jump to <button>1</button><button>4</button><button>16</button><button>20</button><button>99</button></nav>
<main><section><h2>Object tables</h2><table><thead><tr><th>Type</th><th>Capacity</th><th>Indices</th></tr></thead><tbody id=rows></tbody></table>
<p>Decimal indices. Capacity includes reserved entries. A Spore reserves four Trailers. Restarting after a life loss uses survivor counts.</p></section>
<section><h2>Difficulty &amp; progression</h2><output id=profile></output><table id=settings></table>
<p>Speed and firing threshold each include a random SID offset of 0–15. Removing the SID gate leaves the alignment and deployment checks in place.</p>
<label>Humans rescued this wave <input id=h type=number min=0 max=8 value=3></label><p id=next></p></section>
<section><h2>Follow the update code</h2>
<nav><select id=t aria-label="Type"><option value=6>6 · Planter family</option><option value=5>5 · Android</option></select><select id=f aria-label="Flags"></select></nav>
<p><label><input type=checkbox id=anti> Anti Matter</label> &nbsp; <label><input type=checkbox id=skip> Opposite clock parity</label></p>
<output id=route></output><p id=flow></p><p>Assumes fewer than eight active Planter family objects. The Android panel shows its local update before any separate mode conversion.</p></section>
<section><h2>Object table addresses</h2><label>Example index <input id=idx type=number min=0 max=127 value=2></label><table id=fields></table><p>Address calculator only. The player uses index 127 ($7F) for motion and sprite 4 for display.</p></section></main>
<section><small>VICE / WAVE 01</small><h2>What does the link point to?</h2>
<p>During deployment <b>Planter 2 ↔ Android 21</b>. The Android stores human index 27 in <code>object_param_2[21]</code>. The Planter changes from $41 to $43 and pursues the player.</p>
<p>On ordinary landing the Android checks its saved human. If still active, the link now points to the human. Otherwise $7C means no target and the pursuit routine can search again.</p>
<a href="../evidence/object-state.log">Deployment trace</a> · <a href="../evidence/waves.log">Wave tests</a> · <a href="../evidence/invasion.png">Trailer invasion</a> · <a href="Enemies.html">Enemy graphics</a></section>
<script>
const tables=TABLEDATA, el=id=>document.getElementById(id), val=id=>Number(el(id).value), put=(id,s)=>el(id).textContent=s,hex=n=>'$'+n.toString(16).toUpperCase().padStart(2,'0'),row=(...cells)=>'<tr>'+cells.map(c=>'<td>'+c+'</td>').join('')+'</tr>',clamp=(id,max)=>Math.max(0,Math.min(max,Math.trunc(val(id))))
for(let n of [0,32,64,65,66,67,80,192,193,194,195])el('f').add(new Option(hex(n),n))
el('f').value=67
function render(){
let w=val('w'),i=w<=15?w-1:9+(w%10===5?5:w%5),[s,p,b,a,z,d,e,v,r,y]=tables.map(t=>t[i])
put('num',w);put('eventName',w%5===4?'Trailer invasion':'');put('profile','wave_table_index = '+i+' / 14')
let start=1
el('rows').innerHTML=[['6 · Planter family',p],['1 · Spore',s],['2 · Trailer',4*s],['3 · Volcano',i<3?8:4],['4 · Enemy bullet',b],['5 · Android',a],['7 · Bonus',d],['10 · Human',8],['11 · Storm',z]].map(([name,count])=>{let lo=start;start+=count;return row(name,count,count?lo+(count>1?'–'+(start-1):''):'—')}).join('')+row('9 · NMEYE',1,125)
el('settings').innerHTML=row('Planter speed',v+'–'+(v+15))+row('Fire threshold',r+'–'+(r+15))+row('Descent speed',y)+row('Deployment limit',d)+row('SID gate',i<12?'$80 mask':'Off')+row('NMEYE initial timer',e+33)
let next=w===99?95:w+1,h=clamp('h',8)
put('next','Bonus '+100*Math.min(w,5)*h+' points. Wave '+next+' starts with '+(next%5===0?'8 humans (reset).':h+' humans carried forward.'))
let f=val('f'),m=f&3,planter=val('t')===6,anti=el('anti').checked,off=!(f&128)&&el('skip').checked
put('route',(planter?'$20E0':'$251D')+' → '+(f&48?'Transition $1DCE':!(f&64)?'Inactive':!planter?m?'Descend $258D':'Pursue human $2673':!anti&&m===1?'Lower Android $22F2':off?'Skip this tick':anti?'Anti Matter $2466':m?'Nemesite pursuit $23A5':'Fly $2171'))
put('flow',planter&&!p?'No Planter indices on this wave. This example shows the branch in isolation.':'At $2097 the game calls update_androids first, then loops over the Planter indices. Each loop reads object_flags[index].')
let j=clamp('idx',127)
el('fields').innerHTML=['flags','time','link','param','param_2','x_goal','y_goal'].map((name,k)=>row('<code>object_'+name+'['+j+']</code>',hex([0xf980,0xfa00,0xfa80,0xfb00,0xfb80,0xff00,0xfe00][k]+j))).join('')
}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{el('w').value=b.textContent;render()})
document.oninput=render;render()
</script></html>"""
(root/'gfx/Waves.html').write_text(html.replace('TABLEDATA',json.dumps(data)))
