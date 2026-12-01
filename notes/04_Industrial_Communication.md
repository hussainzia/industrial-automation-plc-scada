# 04 · Industrial Communication

## Signal levels

| Signal | Use | Notes |
|--------|-----|-------|
| 24 V DC digital | Sensors, push buttons, solenoids | Standard PLC I/O voltage |
| 4–20 mA | Analog transmitters, valve positioners | Current loop: immune to voltage drop and noise, live zero detects broken wires |
| 0–10 V | Drive speed reference, short runs | Simple, but affected by cable voltage drop |
| HART | Digital data on top of 4–20 mA | FSK signal (see [modulation notes](05_Modulation_PWM_VFD.md)) |

## Fieldbuses and industrial Ethernet

| Protocol | Physical layer | Typical use |
|----------|----------------|-------------|
| **Modbus RTU** | RS-485 serial | Meters, drives, simple devices – open and everywhere |
| **Modbus TCP** | Ethernet, port 502 | Same data model over Ethernet |
| Profibus DP | RS-485, up to 12 Mbit/s | Older Siemens plants |
| **Profinet** | Ethernet | Siemens and many European vendors |
| **EtherNet/IP** | Ethernet (CIP) | Rockwell / Allen-Bradley |
| EtherCAT | Ethernet, very fast | Motion control, Beckhoff |
| CANopen | CAN bus | Machines, mobile equipment |
| **OPC UA** | Ethernet (TCP/HTTPS) | Vendor-neutral, secure link from PLC to SCADA/MES/cloud |
| MQTT (Sparkplug B) | TCP/IP | IIoT, publish/subscribe to cloud |

## RS-485 basics

- Differential pair (A/B): good noise immunity, up to about **1200 m**.
- Multi-drop: up to 32 unit loads (more with 1/8-load transceivers) on one twisted pair.
- **120 Ω termination** at both ends of the bus only; daisy-chain, no star wiring.
- Common ground/shield to limit common-mode voltage.

## Modbus in detail

Modbus is **master/slave** (client/server): the master asks, a slave with that address answers.

### Data model

| Table | Access | Size | Classic address |
|-------|--------|------|-----------------|
| Coils | Read/write | 1 bit | 0xxxx (00001–) |
| Discrete inputs | Read only | 1 bit | 1xxxx (10001–) |
| Input registers | Read only | 16 bit | 3xxxx (30001–) |
| Holding registers | Read/write | 16 bit | 4xxxx (40001–) |

Classic addresses are 1-based; the address sent in the frame is 0-based (40001 → offset 0).

### Function codes

| Code | Action |
|------|--------|
| 01 / 02 | Read coils / discrete inputs |
| 03 / 04 | Read holding / input registers (max 125 registers per request) |
| 05 / 06 | Write single coil / single register |
| 15 (0x0F) / 16 (0x10) | Write multiple coils / registers |

Error replies set the top bit of the function code (03 → 0x83) followed by an exception code: 01 illegal function, 02 illegal data address, 03 illegal data value, 04 slave device failure.

### Modbus RTU frame

```
 | Slave addr | Function | Data ...            | CRC lo | CRC hi |
 |   1 byte   |  1 byte  |  N bytes            |  2 bytes (CRC-16/Modbus) |

 Example – read 10 holding registers starting at 0 from slave 1:
   01 03 00 00 00 0A C5 CD
```

Frames are separated by at least 3.5 character times of silence.

### Modbus TCP frame

```
 | Transaction ID | Protocol ID (0) | Length | Unit ID | Function | Data |
 |    2 bytes     |     2 bytes     | 2 bytes| 1 byte  |  1 byte  |  N   |
```

No CRC (TCP already checks for errors). The 7-byte header is called the **MBAP** header.

### Data types over 16-bit registers

- 32-bit integers and floats use **two registers**. The word order (big- or little-endian, "swapped") differs between vendors, so check the device manual.
- Scaled integers are common: 2345 with a factor of 0.1 = 234.5 V.

Code: a Modbus RTU frame builder with CRC is in [`modbus/`](../modbus), and a Modbus TCP SCADA demo is in [`scada-demo/`](../scada-demo).
