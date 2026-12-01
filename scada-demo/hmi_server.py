#!/usr/bin/env python3
"""
Web HMI / mini-SCADA for the tank station.

Polls the PLC over Modbus TCP and serves an operator screen with a tank mimic,
pump status, alarms, a level trend and controls (auto/manual, set-points,
manual pumps, simulated pump faults, alarm acknowledge).

Run (in a second terminal, after plc_simulator.py):
    python3 hmi_server.py            then open http://localhost:8080
Point it at a real PLC with:  PLC_HOST=192.168.0.10 PLC_PORT=502 python3 hmi_server.py
"""
import os
import sys

from flask import Flask, jsonify, render_template_string, request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modbus"))
from modbus_tcp import ModbusTCPClient  # noqa: E402

PLC_HOST = os.environ.get("PLC_HOST", "127.0.0.1")
PLC_PORT = int(os.environ.get("PLC_PORT", "5020"))

COILS = ["auto", "p1", "p2", "p1_fault", "p2_fault", "high_high", "low_low", "ack", "horn", "man1", "man2"]
WRITABLE_COILS = {"auto": 0, "p1_fault": 3, "p2_fault": 4, "ack": 7, "man1": 9, "man2": 10}
WRITABLE_REGS = {"sp_start": 2, "sp_stop": 3}

app = Flask(__name__)
client = ModbusTCPClient(PLC_HOST, PLC_PORT, timeout=1)


def read_state():
    hr = client.read_holding_registers(0, 5)
    co = client.read_coils(0, len(COILS))
    state = dict(zip(COILS, co))
    state.update(level_cm=hr[0], inflow=hr[1], sp_start=hr[2], sp_stop=hr[3], cycles=hr[4])
    return state


@app.route("/")
def index():
    return render_template_string(PAGE, host=PLC_HOST, port=PLC_PORT)


@app.route("/api/state")
def api_state():
    try:
        return jsonify(ok=True, **read_state())
    except Exception as exc:                       # keep the HMI alive when the PLC is down
        return jsonify(ok=False, error=str(exc)), 503


@app.route("/api/write", methods=["POST"])
def api_write():
    data = request.get_json(force=True)
    name, value = data.get("name"), data.get("value")
    try:
        if name in WRITABLE_COILS:
            client.write_coil(WRITABLE_COILS[name], bool(value))
        elif name in WRITABLE_REGS and isinstance(value, int) and 0 <= value <= 500:
            client.write_register(WRITABLE_REGS[name], value)
        else:
            return jsonify(ok=False, error="not writable"), 400
    except Exception as exc:
        return jsonify(ok=False, error=str(exc)), 503
    return jsonify(ok=True)


PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Tank Station HMI</title>
<style>
body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#d9d9d9;color:#222}
header{background:#4a4a4a;color:#fff;padding:10px 16px;display:flex;justify-content:space-between}
main{display:grid;grid-template-columns:320px 1fr;gap:14px;padding:14px}
.card{background:#ececec;border:1px solid #b5b5b5;border-radius:6px;padding:12px}
h3{margin:0 0 8px;font-size:15px}
.row{display:flex;justify-content:space-between;margin:4px 0}
.val{font-weight:600}
button{padding:7px 12px;margin:3px 2px;border:1px solid #888;background:#f7f7f7;border-radius:4px;cursor:pointer}
button.on{background:#5a5a5a;color:#fff}
input{width:60px}
.alarm{padding:6px;margin:4px 0;border-radius:4px;background:#f2f2f2}
.alarm.active{background:#e0312a;color:#fff;font-weight:600}
#conn{font-size:13px}
canvas{width:100%;height:160px;background:#f4f4f4;border:1px solid #c4c4c4}
</style></head><body>
<header><b>Tank Station – Operator HMI</b><span id="conn">PLC {{host}}:{{port}}</span></header>
<main>
<div class="card">
 <h3>Process</h3>
 <svg viewBox="0 0 300 260" width="100%">
  <rect x="60" y="20" width="120" height="200" fill="#fafafa" stroke="#555" stroke-width="2"/>
  <rect id="liquid" x="62" y="218" width="116" height="0" fill="#7d9fc4"/>
  <line id="hh" x1="55" x2="185" stroke="#c00" stroke-dasharray="4"/>
  <line id="spS" x1="55" x2="185" stroke="#555" stroke-dasharray="2"/>
  <line id="spP" x1="55" x2="185" stroke="#555" stroke-dasharray="2"/>
  <text id="lvl" x="120" y="125" text-anchor="middle" font-size="22" font-weight="600">-</text>
  <path d="M180 200 H215 V240 H285" fill="none" stroke="#555" stroke-width="4"/>
  <circle id="p1" cx="230" cy="240" r="14" fill="#bbb" stroke="#333"/><text x="230" y="244" text-anchor="middle" font-size="11">P1</text>
  <circle id="p2" cx="265" cy="240" r="14" fill="#bbb" stroke="#333"/><text x="265" y="244" text-anchor="middle" font-size="11">P2</text>
  <path d="M10 30 H60" stroke="#555" stroke-width="4"/><text x="8" y="22" font-size="11" id="inf">-</text>
 </svg>
 <div class="row"><span>Mode</span><span class="val" id="mode">-</span></div>
 <div class="row"><span>Pump cycles</span><span class="val" id="cyc">-</span></div>
</div>
<div>
 <div class="card"><h3>Level trend (cm)</h3><canvas id="trend" width="800" height="160"></canvas></div>
 <div class="card" style="margin-top:14px;display:grid;grid-template-columns:1fr 1fr;gap:12px">
  <div><h3>Controls</h3>
   <button id="bAuto" onclick="w('auto',1)">AUTO</button><button id="bMan" onclick="w('auto',0)">MANUAL</button><br>
   <button id="bM1" onclick="w('man1',!S.man1)">Manual P1</button><button id="bM2" onclick="w('man2',!S.man2)">Manual P2</button><br>
   Start at <input id="ss" type="number"> cm <button onclick="w('sp_start',+ss.value)">Set</button><br>
   Stop at <input id="sp" type="number"> cm <button onclick="w('sp_stop',+sp.value)">Set</button><br>
   <small>Simulate faults:</small><br>
   <button id="bF1" onclick="w('p1_fault',!S.p1_fault)">P1 fault</button><button id="bF2" onclick="w('p2_fault',!S.p2_fault)">P2 fault</button>
  </div>
  <div><h3>Alarms</h3>
   <div class="alarm" id="aHH">HIGH-HIGH level</div><div class="alarm" id="aLL">LOW-LOW level (pumps blocked)</div>
   <div class="alarm" id="aF1">Pump 1 fault</div><div class="alarm" id="aF2">Pump 2 fault</div>
   <div class="alarm" id="aHorn">Horn – unacknowledged</div>
   <button onclick="w('ack',1)">Acknowledge</button>
  </div>
 </div>
</div>
</main>
<script>
let S={}, hist=[];
const $=id=>document.getElementById(id);
function w(name,value){fetch('/api/write',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,value:typeof value==='boolean'?+value:value})}).then(poll);}
function y(cm){return 218-cm/500*198;}
function poll(){fetch('/api/state').then(r=>r.json()).then(s=>{
 if(!s.ok){$('conn').textContent='PLC NOT CONNECTED';$('conn').style.color='#ff8080';return;}
 S=s;$('conn').textContent='PLC {{host}}:{{port}} – online';$('conn').style.color='#fff';
 const h=s.level_cm/500*198;$('liquid').setAttribute('y',218-h);$('liquid').setAttribute('height',h);
 $('lvl').textContent=(s.level_cm/100).toFixed(2)+' m';$('inf').textContent='in '+s.inflow+' L/min';
 [['hh',450],['spS',s.sp_start],['spP',s.sp_stop]].forEach(([id,v])=>{$(id).setAttribute('y1',y(v));$(id).setAttribute('y2',y(v));});
 $('p1').setAttribute('fill',s.p1_fault?'#e0312a':s.p1?'#3c8c3c':'#bbb');$('p2').setAttribute('fill',s.p2_fault?'#e0312a':s.p2?'#3c8c3c':'#bbb');
 $('mode').textContent=s.auto?'AUTO':'MANUAL';$('cyc').textContent=s.cycles;
 $('bAuto').className=s.auto?'on':'';$('bMan').className=s.auto?'':'on';$('bM1').className=s.man1?'on':'';$('bM2').className=s.man2?'on':'';
 $('bF1').className=s.p1_fault?'on':'';$('bF2').className=s.p2_fault?'on':'';
 if(document.activeElement!==$('ss'))$('ss').value=s.sp_start; if(document.activeElement!==$('sp'))$('sp').value=s.sp_stop;
 [['aHH','high_high'],['aLL','low_low'],['aF1','p1_fault'],['aF2','p2_fault'],['aHorn','horn']].forEach(([id,k])=>$(id).className='alarm'+(s[k]?' active':''));
 hist.push(s.level_cm);if(hist.length>200)hist.shift();draw();
}).catch(()=>{$('conn').textContent='HMI server offline';});}
function draw(){const c=$('trend'),g=c.getContext('2d');g.clearRect(0,0,c.width,c.height);
 g.strokeStyle='#c00';g.setLineDash([4,4]);g.beginPath();g.moveTo(0,160-450/500*160);g.lineTo(c.width,160-450/500*160);g.stroke();g.setLineDash([]);
 g.strokeStyle='#2b5d8c';g.lineWidth=2;g.beginPath();hist.forEach((v,i)=>{const X=i/199*c.width,Y=160-v/500*160;i?g.lineTo(X,Y):g.moveTo(X,Y);});g.stroke();}
setInterval(poll,1000);poll();
</script></body></html>"""


if __name__ == "__main__":
    print(f"HMI on http://localhost:8080  (PLC at {PLC_HOST}:{PLC_PORT})")
    app.run(host="0.0.0.0", port=8080)
