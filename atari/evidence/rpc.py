"""Replay the isolated CPU tests with the installed Gazm MCP server."""
import json
from pathlib import Path
import subprocess

import os
server = Path(os.getenv("GAZM_MCP",Path.home() / "development/gazm-reverse/target/release/gazm-mcp"))
project = Path(__file__).resolve().parents[1]
proc = subprocess.Popen([server,project,"3000"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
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

rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="atari-disk",version="1")))
rpc("notifications/initialized",{},True)
def call(name,**kwargs):
 r=rpc('tools/call',dict(name=name,arguments=kwargs))
 t=r['content'][0]['text']
 try:return json.loads(t)
 except ValueError:return t
