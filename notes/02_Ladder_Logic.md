# 02 · Ladder Logic

Ladder Diagram (LD) draws the program like an electrical relay schematic. The left rail is "power", each horizontal **rung** is a logic line, and the rung output is energised when a path of closed contacts reaches it.

## Symbols

```
 --[ ]--   Normally open contact (XIC)   : true when the bit is 1
 --[/]--   Normally closed contact (XIO) : true when the bit is 0
 --( )--   Output coil (OTE)             : bit = rung result
 --(S)--   Set / latch (OTL)             : bit becomes 1 and stays
 --(R)--   Reset / unlatch (OTU)         : bit becomes 0
 --[P]--   Rising-edge contact           : true for one scan on 0 -> 1
```

Series contacts = **AND**, parallel branches = **OR**.

## 1. Motor start / stop with seal-in (the most important rung)

```
      Stop_PB     Start_PB          Overload    Motor
 |----[ ]----+----[ ]-------+-------[/]--------( )----|
 |           |              |
 |           +----[ ]-------+
 |                Motor   (seal-in / holding contact)
```

- `Stop_PB` is a **NC** button wired to the input, so the input is 1 when not pressed; the contact in the program is `[ ]`.
- Pressing Start energises `Motor`; the parallel `Motor` contact keeps it on after Start is released.
- Pressing Stop or an overload trip breaks the rung.

## 2. Forward / reverse with interlock

```
 |--[ ]Stop--+--[ ]Fwd_PB--+--[/]Rev_Run--[/]OL--( )Fwd_Run--|
 |           +--[ ]Fwd_Run-+
 |--[ ]Stop--+--[ ]Rev_PB--+--[/]Fwd_Run--[/]OL--( )Rev_Run--|
 |           +--[ ]Rev_Run-+
```

Each direction has the other's NC contact in series (**software interlock**). Real panels also add an electrical interlock with the contactors' auxiliary NC contacts.

## 3. Timers

```
 TON (on-delay): output goes ON after the input has been ON for PT
 IN  ___|‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾|____
 Q   _______|‾‾‾‾‾‾‾‾‾‾‾|____      (delay PT after IN rises)

 TOF (off-delay): output stays ON for PT after the input goes OFF
 IN  ___|‾‾‾‾‾‾|_____________
 Q   ___|‾‾‾‾‾‾‾‾‾‾‾‾‾|______

 TP (pulse): fixed-length pulse PT on each rising edge
 IN  ___|‾‾|_________________
 Q   ___|‾‾‾‾‾‾‾‾|___________
```

Example – conveyor runs 5 s after the sensor clears:

```
 |--[ ]Box_Sensor--------------[TOF  PT=T#5s]--( )Conveyor--|
```

## 4. Counters

```
 |--[P]Bottle_Sensor---[CTU  PV=12]--( )Case_Full--|
 |--[ ]Reset_PB--------(R) counter
```

Counts bottles; `Case_Full` turns on at 12.

## 5. Star–delta starter (sequence)

```
 Main   : Start/Stop seal-in as rung 1
 Star   : Main AND NOT Timer.Q AND NOT Delta            -> star contactor
 Timer  : TON(IN := Main, PT := T#7s)
 Delta  : Main AND Timer.Q AND NOT Star                 -> delta contactor
```

Star and delta contactors must **never** be on together (short circuit), so each is interlocked with the other. See [`plc-programs/02_star_delta_starter.st`](../plc-programs/02_star_delta_starter.st).

## Troubleshooting tips

- Go online and watch which contact in the rung is **not** green/true.
- Force outputs only with the machine made safe; remove all forces afterwards.
- A coil written in two places: the later rung overwrites the earlier one every scan.
