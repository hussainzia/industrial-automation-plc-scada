# 03 · SCADA and HMI

**SCADA (Supervisory Control And Data Acquisition)** software gives operators a plant-wide view: live values, alarms, trends and remote commands. The PLCs still do the real-time control; SCADA **supervises**.

An **HMI (Human-Machine Interface)** is the local touch panel on one machine. A SCADA system is the central PC/server system across many machines or sites.

## Architecture

```
 Level 4  Business (ERP: SAP, orders, inventory)
 Level 3  Operations (MES, historian, reporting)
 ───────────────────────── industrial DMZ / firewall ─────────────────────────
 Level 2  Supervisory: SCADA servers, operator stations, HMI panels
 Level 1  Control: PLCs, RTUs, DCS controllers
 Level 0  Field: sensors, transmitters, motors, valves, drives
```

This is the **Purdue model** (ISA-95 / IEC 62443 zones). Each level talks mainly to its neighbours, and the plant network is separated from the office network by a firewall/DMZ.

## Main components

| Component | Role |
|-----------|------|
| PLC / RTU | Reads field I/O and runs control logic. RTUs suit remote sites (pipelines, substations) |
| Communication driver | Polls controllers over Modbus, Profinet, EtherNet/IP, OPC UA |
| Tag database | Every value has a tag: `Tank1.Level`, `Pump1.Run`, with scaling and units |
| HMI screens | Process mimics, buttons, set-points |
| Alarm server | Detects, prioritises, records and acknowledges alarms |
| Historian | Stores values over time for trends and reports |
| Reports / web clients | Shift reports, OEE, remote viewing |

Common packages: Siemens WinCC, Rockwell FactoryTalk View, AVEVA (Wonderware) InTouch, Ignition, GE iFIX, and the open-source Rapid SCADA / ScadaBR.

## Polling vs reporting

- **Polling (master/slave):** SCADA asks each PLC for data every scan period (Modbus, most drivers).
- **Report by exception / publish-subscribe:** the device sends only changes (DNP3, OPC UA subscriptions, MQTT Sparkplug). This uses less bandwidth on remote links.

## Alarms (ISA-18.2)

- Every alarm must need an **operator action**; if no action is required, it is an event, not an alarm.
- Use three or four priorities. A common split is about 5 % high, 15 % medium and 80 % low (EEMUA 191).
- States: Active-Unacknowledged → Active-Acknowledged → Cleared. Latch important ones until acknowledged.
- Use deadbands and delays to stop "chattering" alarms.
- Target: fewer than about 6 alarms per operator per hour in normal operation.

## HMI design (ISA-101 "high-performance HMI")

- Grey, low-contrast background; **colour only for abnormal states** (alarms).
- Show values with context: trend sparklines, normal-range bars, not just numbers.
- Consistent navigation: Level 1 overview → Level 2 unit → Level 3 detail → Level 4 diagnostics.
- Avoid 3D pictures and animations that hide the real state.

## Security (IEC 62443)

- Segment networks into zones and conduits; never connect PLCs directly to the internet.
- Change default passwords; use role-based access (operator / engineer / admin).
- Remote access only through VPN with multi-factor authentication.
- Keep offline backups of PLC programs and SCADA projects.

A runnable example SCADA (simulated PLC + web HMI) is in [`scada-demo/`](../scada-demo).
