# 06 · Industrial Machines, Motors, Sensors and Safety

## Motors

| Motor | Where it is used | Control |
|-------|------------------|---------|
| 3-phase induction (squirrel cage) | Pumps, fans, conveyors, compressors – most common industrial motor | DOL, star–delta, soft starter, VFD |
| Servo motor | Robots, CNC axes, packaging, precise positioning | Servo drive with encoder feedback |
| Stepper motor | Small positioning, 3D printers, valves | Open loop, step/direction pulses |
| DC motor | Older drives, small machines | Armature voltage / PWM |

**Nameplate data to know:** rated power (kW), voltage, full-load current (FLA), speed (rpm), frequency, power factor, efficiency class (IE2/IE3/IE4), insulation class, IP rating.

## Motor starting methods

| Method | Starting current | Starting torque | Use |
|--------|------------------|-----------------|-----|
| DOL (direct on line) | 6–8 × FLA | 100 % | Small motors (below about 7.5 kW) |
| Star–delta | about 1/3 of DOL | about 1/3 of DOL | Medium motors with light starting load |
| Soft starter | Adjustable (3–4 × FLA) | Reduced, smooth | Pumps, conveyors, less mechanical shock |
| VFD | About 1–1.5 × FLA | Up to 150 % | Speed control + energy saving |

**Motor protection:** MCB/MCCB or fuses for short circuit, thermal/electronic **overload relay** set to FLA, phase-loss protection, and thermistors (PTC) in the windings.

## Sensors

| Sensor | Detects | Notes |
|--------|---------|-------|
| Inductive proximity | Metal | Short range (1–40 mm), very reliable |
| Capacitive proximity | Any material, liquids through plastic | Level detection in bins and tanks |
| Photoelectric | Objects breaking or reflecting a light beam | Through-beam, retro-reflective, diffuse types |
| Limit switch | Mechanical position | Simple and robust |
| Ultrasonic | Distance / level | Works on liquids and powders |
| Encoder | Speed and position | Incremental (A/B pulses) or absolute |
| RTD (PT100) / thermocouple | Temperature | PT100: precise; thermocouple: high temperatures |
| Pressure / level / flow transmitter | Process values | Usually 4–20 mA or HART output |
| Load cell | Weight | Needs a signal amplifier / weighing module |

## Actuators

- **Contactors** switch motors; **relays** switch small loads.
- **Solenoid valves** drive **pneumatic cylinders** (single-acting with spring return, or double-acting with a 5/2 valve).
- **Control valves** with positioners regulate flow (4–20 mA set-point).
- **Indicators:** stack lights (red = fault, amber = warning, green = running), buzzers.

## Typical machines in a plant

- **Conveyor with sorting:** sensors identify the product, pneumatic pushers divert it to lanes.
- **Bottle filling line:** conveyor → position sensor → stop → fill valve on timer or level → capper → counter.
- **Tank / pump station:** level transmitter, duty/standby pumps with alternation, high/low alarms.
- **Packaging machines:** servo axes synchronised by a motion controller.
- **Compressors, boilers, HVAC:** pressure/temperature loops with PID control.

PLC programs for most of these are in [`plc-programs/`](../plc-programs).

## Machine safety

| Topic | Key points |
|-------|------------|
| Emergency stop | Red mushroom button on yellow; NC contacts to a **safety relay or safety PLC**; stop categories 0/1 per IEC 60204-1 |
| Guarding | Fixed guards, interlocked doors, light curtains, safety mats |
| Risk assessment | ISO 12100; required performance level PL a–e (ISO 13849-1) or SIL 1–3 (IEC 62061) |
| Lock-out / tag-out (LOTO) | Isolate and lock every energy source (electric, pneumatic, hydraulic, gravity) before maintenance |
| Electrical | IP rating for the environment, earthing/grounding, arc-flash awareness |

The standard PLC must **not** be the only thing between a person and a hazard. Safety functions use certified safety relays, safety PLCs (e.g. S7-1500F, GuardLogix) and redundant, monitored wiring.
