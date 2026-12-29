"""Build the silent priority explorer from tested, actual dispatcher transitions."""
from pathlib import Path
import json,subprocess
root=Path(__file__).resolve().parents[1]
records=json.loads((root/'evidence/sound-records.json').read_text())
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'common'))
from tool_paths import executable
server = executable('GAZM_MCP', 'gazm-reverse/target/release/gazm-mcp')
def send(method,params,i):
    req=dict(jsonrpc="2.0",method=method,params=params)
    if i:req['id']=i
    print(json.dumps(req),file=p.stdin,flush=True)
    if i:return json.loads(p.stdout.readline())['result']

with subprocess.Popen([server,root,'0820'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,encoding="utf-8") as p:
    try:
        send("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="effect-chart",version="1")),1)
        send("notifications/initialized",{},0)
        cases=[]
        for r in records:
            i=r['index']
            for phase in range(r['bytes']['limit']+1):
                for tick in (0,1):
                    seed={'game_state':1,'frame_tick':tick,**{f'effect_phase[{j}]':240 if j<i else 1 for j in range(16)}}
                    key=f'effect_phase[{i}]'
                    seed[key]=phase
                    probe=dict(start='dispatch_sound',stop='finish_sound_update',
                               watch=[key,'selected_effect_index','effect_phase[15]'],
                               initial=[dict(address=k,value=v) for k,v in seed.items()])
                    cases.append(dict(id=f'{i}-{phase}-{tick}',probe=probe))
        data=send('tools/call',dict(name='probe_batch',arguments=dict(cases=cases,details=True)),2)
        result=json.loads(data['content'][0]['text'])
        assert not result['failed']
        transitions={}
        for row in result['results']:
            val,selected,last=[v for _,v in row['actual']['final']]
            assert selected==int(row['id'].split('-')[0]) and (val==240)==(last==240)
            transitions[row['id']]=val
        assert len(transitions)==594
    finally:
        p.stdin.close()
names=['Strata Bomb','Extra life & bomb','Cloak warning','Android alert','Nemesite visible','Enemy bullet','Spore hit','Object transition','NMEYE hit','Storm hit','Android hit','Human pickup','Human delivery','Trailer','Scored hit','Player shot']
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Dropzone · SID effect priority</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1050px;padding:32px 20px;background:#0c121b;color:#e6eef8;font:15px/1.5 system-ui}h1{letter-spacing:-.05em;font-size:clamp(30px,5vw,52px);margin:4px 0}p{margin:6px 0 18px;color:#b8c6d9}small,output,a{color:#83e7d3}small{letter-spacing:.14em;font-weight:650}button{font:inherit;color:inherit;cursor:pointer;background:#213248;border:1px solid #45617c;border-radius:7px;padding:6px 12px}button:hover,button:focus-visible{border-color:#83e7d3}nav{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}main{display:grid;grid-template-columns:1.75fr 1fr;gap:16px}section{background:#141f2e;padding:16px;border:1px solid #304154;border-radius:14px}aside section{margin-bottom:14px}h2{font-size:19px;margin:0 0 10px}#list{display:grid;gap:4px}#list button{display:grid;grid-template-columns:22px 1.4fr 1fr 52px;align-items:center;gap:6px;text-align:left;background:#172535;padding:5px 8px;border-color:transparent;font-size:14px}#list button:hover{border-color:#7192b4}#list .active,#next{background:#83e7d3;color:#09251f;font-weight:650}#list .waiting{color:#ffce82;background:#30291f}b,code,output{font-family:ui-monospace,monospace}i{height:6px;border-radius:3px;background:#46576c;overflow:hidden}i span{height:100%;display:block;background:currentColor}code{text-align:right}#history{padding-left:0;font-size:14px;list-style:none}li{border-top:1px solid #344153;padding:7px 0}input{width:100%;accent-color:#83e7d3}footer{margin-top:20px;color:#a3b7ce}@media(max-width:720px){main{grid-template-columns:1fr}body{padding:16px 10px}section{padding:12px}#list button{grid-template-columns:18px 1.6fr .7fr 47px;font-size:13px}}
</style>
<small>DROPZONE / C64 &nbsp; · &nbsp; $4092</small><h1>SID effect priority</h1>
<p>Choose a preset, then step the dispatcher. Click any effect to request it again. The lowest active index goes first.</p>
<nav><button id=next>Step one tick</button><button id=run>Run at 5 ticks/s</button><button id=bomb>Bomb at expiry</button><button id=bullet>Enemy bullet</button><button id=clear>Clear</button></nav>
<main><section><h2>Phase / limit</h2><div id=list></div></section><aside>
<section><small id=tick></small><h2 id=winner></h2><p id=info></p>
<label>Effect 7 external phase <output id=counter></output><input type=range id=slider min=0 max=32 value=3></label>
<p>The object update supplies this phase. Set it to zero to cancel pending effects from index 7 down the list.</p></section>
<section><h2>Recent ticks</h2><ol id=history></ol></section></aside></main>
<footer>Silent model using 594 isolated CPU traces. Green shows the next selection. Amber requests wait until a higher priority effect finishes and clears them. New gameplay events and interrupts are manual. <a href="../notes/sid-effects.md">Research notes</a></footer>
<script>
const names=__NAMES__,limits=__LIMITS__,steps=__STEPS__,get=id=>document.getElementById(id);
let phases=[],clock=0,timer,log=[];
const selected=()=>phases.findIndex(p=>p<128);
function stop(){clearInterval(timer);timer=null;get('run').textContent='Run at 5 ticks/s'}
function reset(seed){stop();phases=Array(16).fill(240);Object.assign(phases,seed);clock=0;log=[];render()}
function render(){
 const k=selected();
 get('tick').textContent='TICK '+clock+' / '+(clock%2?'ODD':'EVEN');
 get('winner').textContent=k<0?'Movement noise':names[k];
 get('info').textContent=k<0?'The joystick controls the voice 2 gate.':k===7?'The dispatcher never increments this phase.':('Playing phase '+phases[k]+'. '+([1,4,11,12,13].includes(k)?'Advances on even ticks.':'Advances every tick.'));
 get('counter').textContent=get('slider').value;
 names.forEach((name,i)=>{
 const p=phases[i],b=get('list').children[i];
 b.className=k===i?'active':p<128?'waiting':'';
 b.querySelector('code').textContent=(p<128?p:'–')+'/'+limits[i];
 b.querySelector('span').style.width=(p<128?100*(p+1)/(limits[i]+1):0)+'%';
 });
 get('history').innerHTML=log.length?log.map(s=>'<li>'+s+'</li>').join(''):'Step to see the result.';
}
function step(){
 const k=selected();if(k<0){stop();return}
 const p=phases[k],v=steps[k+'-'+p+'-'+clock%2];
 let msg=names[k]+' '+p+' → '+v;
 if(v===240){let lost=names.filter((_,i)=>i>k&&phases[i]<128);msg=names[k]+' ended.'+(lost.length?' Cleared '+lost.join(', ')+'.':'');phases.fill(240,k)}
 else phases[k]=v;
 log.unshift('<b>'+clock+'</b> '+msg);log.length=Math.min(6,log.length);clock++;if(selected()<0||k===7&&v===p)stop();render()
}
names.forEach((name,i)=>{const b=document.createElement('button');b.innerHTML='<b>'+i+'</b><div>'+name+'</div><i><span></span></i><code></code>';b.onclick=()=>{phases[i]=i===7?+get('slider').value:0;render()};get('list').append(b)});
get('slider').oninput=()=>{phases[7]=+get('slider').value;render()};
get('bomb').onclick=()=>reset({0:27,1:0,15:0});get('bullet').onclick=()=>reset({5:7,8:3,15:1});
get('clear').onclick=()=>reset({});get('next').onclick=step;
get('run').onclick=()=>{if(timer)stop();else if(selected()>=0){timer=setInterval(step,200);get('run').textContent='Pause'}};
get('bullet').click()
</script></html>"""
(root/'gfx/Sound.html').write_text(html.replace('__NAMES__',json.dumps(names)).replace('__LIMITS__',json.dumps([r['bytes']['limit'] for r in records])).replace('__STEPS__',json.dumps(transitions)))
