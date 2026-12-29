"""Generate the static title research viewer from the user's local RAM image."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
ram=bytes(0x820)+(root/'game.bin').read_bytes()
data=list(ram[0x887d:0x88f6])
glyphs={code:list(ram[0xb000+(code-128)*8:0xb008+(code-128)*8]) for code in set(data[:72])}
names=['Man','Nemesite','Spore','Planter','Blunder Storm','Trailer','Android','NMEYE','Anti Matter']
digits={0x8a:'',0xde:'?',0xd6:'0',0xd7:'0',0xd8:'1',0xda:'2',0xdc:'5',0xdd:'7'}
awards=[''.join(digits[ram[base+i]] for base in (0x88db,0x88e4,0x88ed)) for i in range(9)]
assert awards==['?','250','750','150','250','250','?','100','150']
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Dropzone · Adversaries</title><style>
*{box-sizing:border-box}body{background:#0c121b;color:#eaf2fc;margin:0 auto;padding:36px 20px;max-width:1000px;font:15px/1.5 system-ui}
small,output,a{color:#80e6ce}small{letter-spacing:.16em;font-weight:bold}h1{font-size:clamp(30px,5vw,46px);margin:5px 0;letter-spacing:-.04em}p{color:#b9c9db;margin:6px 0 15px}main{display:grid;grid-template-columns:1.7fr 1fr;gap:16px}article,section{background:#141f2e;border:1px solid #2c4055;border-radius:14px;padding:16px}nav{display:flex;align-items:center;gap:14px;margin-bottom:15px}input{width:100%;accent-color:#80e6ce;min-width:60px}button{color:inherit;background:#101924;border:1px solid #304659;border-radius:9px;font:inherit;padding:8px;cursor:pointer}button:hover,button[aria-pressed=true]{border-color:#80e6ce;background:#19373b}#grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}#grid button{display:grid;justify-items:center;gap:6px;font-weight:600}canvas,img{image-rendering:pixelated}canvas{width:min(96%,112px);aspect-ratio:2;display:block}b{color:#ffce83}code,output{font:14px monospace;white-space:nowrap}h2{margin:6px 0;font-size:22px}table{width:100%;text-align:left;border-collapse:collapse}td,th{padding:7px 4px;border-bottom:1px solid #314052}tr.now{color:#80e6ce;background:#19373b}section{margin-top:16px}#logo{display:block;width:100%;max-width:640px;margin:14px auto;aspect-ratio:10/1}footer{margin:15px 0;color:#a8b9ce}@media(max-width:740px){main{grid-template-columns:1fr}body{padding:22px 10px}article{padding:10px}#grid button{font-size:13px;padding:6px 1px}}
</style>
<small>DROPZONE / C64 &nbsp; · &nbsp; TITLE SCREEN</small>
<h1>Adversaries</h1><p>Move the tick slider to step through the four character pairs for each entry. Select a figure to inspect its source bytes.</p>
<main><article><nav><button id=prev aria-label="Previous frame">◀</button><input id=tick type=range min=0 max=15 value=0 aria-label="Frame tick modulo 16"><button id=next aria-label="Next frame">▶</button><output id=status></output></nav><div id=grid></div></article>
<article><small id=position></small><h2 id=label></h2><p id=cell></p>
<table><thead><tr><th>Ticks</th><th>Source</th><th>Codes</th></tr></thead><tbody id=frames></tbody></table>
<p id=details></p><p>These are display positions. Several entries can share a gameplay type. The points come from the legend itself.</p></article></main>
<section><small>EDITABLE LOGO &nbsp; · &nbsp; $AB00–$AFFF</small><img id=logo src="title_logo.png" alt="Title logo in its four editing colours"><p>The PNG holds 40 columns of 32 scanlines. Select a column to locate its bytes. The intro copies two columns per group using the same source row.</p>
<nav><input type=range id=col min=0 max=39 value=0 aria-label="Logo byte column"><output id=range></output></nav></section>
<footer>Editing colours show the four pixel values. The game changes colours during the raster pass. <a href="../evidence/awards.png">Original legend</a> · <a href="../notes/title-loop.md">Research</a></footer>
<script>
const [data,tiles,names,points]=__PAYLOAD__,by=id=>document.getElementById(id),hex=(n,w=4)=>'$'+n.toString(16).toUpperCase().padStart(w,'0');
let selected=0;
const offset=(i,p)=>18*p+2*i;
function draw(canvas,i,p){
 const ctx=canvas.getContext('2d');
 for(let j=0;j<2;j++)for(let y=0;y<8;y++)for(let x=0;x<4;x++){
 const b=tiles[data[offset(i,p)+j]][y];
 ctx.fillStyle=['#101828','#40bfff','#fff2ba','#ff6848'][(b>>(6-2*x))&3];
 ctx.fillRect(8*j+x*2,y,2,1);
 }}
function update(){
 const t=+by('tick').value,p=t>>2,i=selected;
 by('status').textContent='Tick '+t+' / 15';
 [...by('grid').children].forEach((b,k)=>{b.setAttribute('aria-pressed',k===i);draw(b.querySelector('canvas'),k,p)});
 const col=data[76+i*2],row=Math.floor(i/3);
 by('position').textContent='INDEX '+i+' / COLUMN '+col;
 by('label').textContent=names[i];
 by('cell').textContent='During the slide '+hex(0x4518+160*row+col)+' · settled '+hex(0xf280+160*row+col);
 by('frames').innerHTML=[0,1,2,3].map(k=>{const a=offset(i,k);return '<tr class="'+(k===p?'now':'')+'"><td>'+4*k+'–'+(4*k+3)+'</td><td><code>'+hex(0x887d+a)+'</code></td><td><code>'+hex(data[a],2)+' '+hex(data[a+1],2)+'</code></td></tr>'}).join('');
 by('details').textContent='Current glyphs at '+[0,1].map(j=>hex(0xf800+8*data[offset(i,p)+j])).join(' and ')+'.';
}
names.forEach((name,i)=>{const b=document.createElement('button');b.innerHTML=name+'<canvas width=16 height=8></canvas><b>'+points[i]+'</b>';b.onclick=()=>{selected=i;update()};by('grid').append(b)});
by('tick').oninput=update;
function step(d){by('tick').value=(+by('tick').value+d+16)%16;update()}
by('prev').onclick=()=>step(-4);by('next').onclick=()=>step(4);
by('col').oninput=()=>{let c=+by('col').value,a=0xab00+c*32;by('range').textContent='Column '+c+' · '+hex(a)+'–'+hex(a+31)};
by('col').oninput();update();
</script></html>"""
(root/'gfx/Title.html').write_text(html.replace('__PAYLOAD__',json.dumps([data,glyphs,names,awards])))
