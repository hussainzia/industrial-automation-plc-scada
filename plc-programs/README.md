# PLC Programs (Structured Text)

Seven IEC 61131-3 Structured Text programs for common industrial machines. Each file starts with a comment block that explains the machine and lists every input and output with a suggested address (`%IX0.0` = digital input 0.0, `%QX0.0` = digital output, `%IW64` = analog input word).

## Try them for free in CODESYS

1. Install [CODESYS Development System](https://store.codesys.com) (free, Windows).
2. **File → New Project → Standard project**, device **CODESYS Control Win V3**, language **Structured Text (ST)**.
3. Add a POU (Program) and paste the program. Paste extra function blocks (`BLINK_PULSE`, `PID_SIMPLE`) as their own POUs.
4. In **Task Configuration → MainTask**, call the program (for example `TankLevelControl`). Use a 100 ms cycle for the PID example.
5. Tick **Online → Simulation**, then **Login** and **Start**. Change the input variables in the online view to test the logic.

## Porting to other PLCs

| Platform | Notes |
|----------|-------|
| Beckhoff TwinCAT 3 | Same syntax as CODESYS |
| Siemens TIA Portal (SCL) | Timers are TON/TOF instances (a multi-instance `#T(IN := …, PT := …)` or an instance DB); local tags are written with `#`; conversions such as `INT_TO_REAL` work the same |
| Rockwell Studio 5000 (ST) | Timers use the `TONR` instruction with an `FBD_TIMER` tag: set `.TimerEnable` and `.PRE` (ms), read `.DN` instead of `.Q` |
| OpenPLC (free, runs on Raspberry Pi) | Accepts Structured Text directly |

## Safety

These programs are teaching examples. Emergency stops and guard interlocks must be implemented with certified safety relays or a safety PLC, not only in standard PLC code. See [notes/06](../notes/06_Industrial_Machines_and_Safety.md).

These programs were reviewed by hand but not compiled here. If your PLC software reports an error, it is usually a small dialect difference from the table above.
