# Mini-SCADA Demo: Tank Station over Modbus TCP

A small, runnable SCADA system. Two programs talk to each other exactly like a real PLC and SCADA server:

```
 plc_simulator.py  ── Modbus TCP :5020 ──►  hmi_server.py  ── HTTP :8080 ──►  web browser (operator)
 (PLC logic + tank)                         (polls the PLC)
```

- **plc_simulator.py**: a pump-out tank with a wandering inflow and two pumps. The control logic is the Python version of [`plc-programs/04_tank_level_control.st`](../plc-programs/04_tank_level_control.st): start/stop hysteresis, duty/standby alternation, high-high assist, low-low dry-run protection and a latched alarm horn. The process runs 20× faster than real time.
- **hmi_server.py**: an operator screen in the browser with a tank mimic, set-point lines, pump colours (grey = stopped, green = running, red = fault), a level trend, an alarm list with acknowledge, auto/manual mode and buttons to simulate pump faults.

## Run

```bash
pip install flask
python3 plc_simulator.py        # terminal 1
python3 hmi_server.py           # terminal 2, then open http://localhost:8080
```

Things to try: lower the start set-point, switch to MANUAL and run the pumps by hand, trip pump 1 and watch pump 2 take over, let the level reach HIGH-HIGH and acknowledge the alarm.

## Modbus map

| Holding register | Meaning | | Coil | Meaning |
|---|---|---|---|---|
| 0 | Level (cm) | | 0 | Auto mode (R/W) |
| 1 | Inflow (L/min) | | 1 / 2 | Pump 1 / 2 running |
| 2 | Start set-point (cm, R/W) | | 3 / 4 | Pump 1 / 2 fault – simulation (R/W) |
| 3 | Stop set-point (cm, R/W) | | 5 / 6 | Alarm HIGH-HIGH / LOW-LOW |
| 4 | Pump cycles | | 7 | Alarm acknowledge (write 1) |
| | | | 8 | Alarm horn latched |
| | | | 9 / 10 | Manual pump 1 / 2 (R/W) |

Any Modbus tool can connect to the simulator too: [Modbus Poll](https://www.modbustools.com), QModMaster, Node-RED, or a real SCADA package (Ignition, WinCC, FactoryTalk). Use IP `127.0.0.1`, port `5020`, unit ID `1`.

## Connect to a real PLC

Create the same Modbus map in your PLC (most PLCs can act as a Modbus TCP server) and run:

```bash
PLC_HOST=192.168.0.10 PLC_PORT=502 python3 hmi_server.py
```

This demo has no login or encryption. Run it only on a closed test network, never on the internet.
