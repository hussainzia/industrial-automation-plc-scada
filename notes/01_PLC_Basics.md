# 01 · PLC Basics

A **PLC (Programmable Logic Controller)** is a rugged industrial computer that reads sensors, runs a control program and switches actuators in real time. It replaced large relay panels: the logic is changed in software instead of by rewiring.

## Hardware

| Part | What it does |
|------|--------------|
| Power supply | Usually 24 V DC for the PLC and field devices |
| CPU | Runs the program, keeps timers/counters, handles communication |
| Digital inputs (DI) | ON/OFF signals: push buttons, limit switches, proximity sensors |
| Digital outputs (DO) | Relay or transistor outputs: contactors, solenoid valves, lamps |
| Analog inputs (AI) | 4–20 mA or 0–10 V from transmitters (level, pressure, temperature) |
| Analog outputs (AO) | 4–20 mA / 0–10 V to VFD speed reference, control valves |
| Communication | Ethernet, RS-485, Profinet, EtherNet/IP, Modbus |

**Form factors:** compact/brick (e.g. Siemens S7-1200, Allen-Bradley Micro800, Delta DVP), modular rack (S7-1500, ControlLogix) and soft PLCs (CODESYS, TwinCAT on a PC).

## The scan cycle

A PLC runs its program in an endless loop called the **scan**:

```
 ┌──────────────────────────────────────────────┐
 │ 1. Read all inputs into the input image      │
 │ 2. Execute the program top to bottom         │
 │ 3. Write the output image to the outputs     │
 │ 4. Communication + self-diagnostics          │
 └──────────────────────────────────────────────┘
          repeats every few milliseconds (scan time)
```

Consequences:
- An input that changes **during** the scan is only seen on the **next** scan.
- If two rungs write the same output, the **last one wins** (avoid double coils).
- A watchdog stops the CPU if one scan takes too long (e.g. an endless loop).

## Sinking vs sourcing (PNP / NPN)

| Sensor type | Switches | Connect to |
|-------------|----------|------------|
| PNP (sourcing) | +24 V to the input | **Sinking** input card (common to 0 V) |
| NPN (sinking) | 0 V to the input | **Sourcing** input card (common to +24 V) |

PNP is the standard in Europe and most of Asia; NPN is common in Japanese equipment.

## IEC 61131-3 programming languages

| Language | Type | Good for |
|----------|------|----------|
| **LD** Ladder Diagram | Graphical | Discrete on/off logic, electricians, troubleshooting |
| **FBD** Function Block Diagram | Graphical | Process control, signal flow, PID |
| **ST** Structured Text | Text (Pascal-like) | Maths, loops, data handling, complex logic |
| **SFC** Sequential Function Chart | Graphical | Step-by-step machine sequences |
| IL Instruction List | Text (assembly-like) | Deprecated since IEC 61131-3 3rd edition (2013) |

## Standard instructions

| Group | Instructions |
|-------|--------------|
| Bit logic | NO / NC contacts, coils, SET / RESET (latch / unlatch) |
| Edges | `R_TRIG` (rising), `F_TRIG` (falling) |
| Timers | `TON` on-delay, `TOF` off-delay, `TP` pulse |
| Counters | `CTU` up, `CTD` down, `CTUD` up/down |
| Compare / maths | `=`, `<>`, `>`, `ADD`, `MUL`, `SCALE`/`NORM_X` |
| Process | `PID`, scaling of analog values |

## Analog scaling

A 4–20 mA level transmitter for a 0–5 m tank, read as raw counts 0–27648 (Siemens) or 0–32767:

```
level_m = (raw - raw_min) / (raw_max - raw_min) * (eng_max - eng_min) + eng_min
```

4 mA is the **live zero**: a reading below about 3.6 mA means a broken wire or failed transmitter, not "empty" (NAMUR NE43).

## Good practice

- Comment every rung and tag; use meaningful tag names (`Pump1_Run`, not `Q0.3`).
- Wire stop buttons and E-stops as **normally closed (NC)**, so a broken wire stops the machine.
- Keep emergency stops in **hard-wired safety circuits or a safety PLC**, never only in standard PLC logic.
- Back up the program, and keep the version that is running on the machine under version control.
