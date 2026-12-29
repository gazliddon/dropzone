import socket,struct,sys,subprocess,time,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
with socket.socket() as tmp:
 tmp.bind(('127.0.0.1',0))
 port=tmp.getsockname()[1]
p=subprocess.Popen(['x64sc','-default','-pal','-sound','-sounddev','dummy','-sidenginemodel','256','-attach8ro','-binarymonitor','-binarymonitoraddress','ip4://127.0.0.1:'+str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for n in range(80):
  assert p.poll() is None
  try:
   s=socket.create_connection(('127.0.0.1',port),1)
   break
  except OSError:time.sleep(.1)
 else:raise RuntimeError('monitor')
 s.settimeout(5)
 f=s.makefile('rb')
 def packet():
  h=f.read(12)
  if not h:raise EOFError
  _,size,t,e,i=struct.unpack('<HIBBI',h)
  d=f.read(size)
  assert not e,(t,e)
  return t,i,d
 counter=0
 def cmd(t,d=b''):
  global counter
  counter+=1
  s.sendall(struct.pack('<HIIB',514,len(d),counter,t)+d)
  while True:
   typ,i,b=packet()
   if i==counter:return b
 def mem(a,n=1,bank=0):
  return cmd(1,struct.pack('<BHHBH',0,a,a+n-1,0,bank))[2:]
 def run():cmd(0xaa)
 def put(a,v):
  cmd(2,struct.pack('<BHHBHB',0,a,a,0,0,v))
  assert mem(a)[0]==v
 def until(pc):
  mem(0x40)
  id=cmd(0x12,struct.pack('<HHBBBBB',pc,pc,1,1,4,0,0))[:4]
  try:
   run()
   while True:
    t,_,data=packet()
    if t==0x62:
     assert int.from_bytes(data,'little')==pc
     break
  finally:cmd(0x13,id)

 s.settimeout(35)
 def b(a):return mem(a)[0]
 def regs():
  d=cmd(0x31,b'\0');return {d[i+1]:int.from_bytes(d[i+2:i+4],'little') for i in range(2,len(d),4)}
 path=bytes(root/'entry.vsf')
 cmd(0x42,bytes([len(path)])+path)
 image=(root/'game.bin').read_bytes()
 assert b''.join(mem(0x820+i,min(16384,len(image)-i),1) for i in range(0,len(image),16384))==image
 print('entry verified',file=sys.stderr)
 import json
 results={}
 # Include direct stores, sampling at instruction entry before the write.
 stores={}
 for offset,op in enumerate(image[:-2]):
  dest=int.from_bytes(image[offset+1:offset+3],'little')
  if op in (0x8d,0x8e,0x8c) and dest in (0xd011,0xd012,0xd015,0xd016,0xd018,0xdd00,0xd021,0xd025,0xd027,0xd028,0xd022,0xd023):
   stores[offset+0x820]=(dest,{0x8d:0,0x8e:1,0x8c:2}[op])
 def sample(name,anchor,count):
  until(anchor)
  ids=[]
  events=results[name]=[]
  points={0x12d6:'dispatch',0xc61:'update',0xc9b:'interruptible',0xd21:'return',0x2097:'objects'}
  for pc in points.keys()|stores.keys():
   ids.append(cmd(0x12,struct.pack('<HHBBBBB',pc,pc,1,1,4,0,0))[:4])
  while count and len(events)<600:
   run()
   while True:
    t,_,data=packet()
    if t==0x62:break
   pc=int.from_bytes(data,'little')
   r=regs()
   if pc==0x12d6:count-=1
   if pc in stores:
    dest,reg=stores[pc]
    tag=f'${dest:04X} = ${r[reg]:02X}'
   else:tag=points[pc]
   events.append(dict(line=r[53],cycle=r[54],pc=f'{pc:04X}',event=tag,vector=mem(0xa918,2)[::-1].hex().upper(),tick=b(0x40),phase=b(0xb90a),state=b(0xb8b6),play=b(0xb837),objects=b(0xb842)))
  assert not count
  for id in ids:cmd(0x13,id)
  print(name,[(x['line'],x['vector']) for x in events if x['event']=='dispatch'],file=sys.stderr,flush=True)
 sample('Intro',0x85fd,6)
 sample('Legend',0x8126,9)
 sample('Bounce',0x8d41,7)
 sample('Split',0x8dc4,7)
 sample('Rankings',0x8a71,7)
 until(0x814a)
 cmd(0xa3,bytes([2,16,0,10,0]))
 sample('Wave start',0x09ad,40)
 sample('Play',0x2097,40)
 # Stage a qualifying last life only after collecting normal play.
 for a,v in [(0xb8d8,1),(0xb8b4,0),(0xb8b5,3),(0xb829,0),(0xb82a,1),(0xb82b,153),(0xb82c,128)]:put(a,v)
 sample('Initials',0x905f,4)
 print(json.dumps(results,indent=1))
finally:
 if p.poll() is None:p.terminate()
 try:p.wait(timeout=3)
 except subprocess.TimeoutExpired:p.kill()
