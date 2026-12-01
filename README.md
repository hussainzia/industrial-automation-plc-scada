# Industrial Automation: PLC, SCADA, Modbus and Modulation

Study notes and working code for industrial automation: PLC programming, ladder logic, SCADA/HMI, industrial communication (Modbus), modulation (PWM, VFDs, FSK/HART) and industrial machines.

## Notes

| # | Topic | Covers |
|---|-------|--------|
| 01 | [PLC Basics](notes/01_PLC_Basics.md) | Hardware, scan cycle, PNP/NPN, IEC 61131-3 languages, analog scaling |
| 02 | [Ladder Logic](notes/02_Ladder_Logic.md) | Contacts and coils, seal-in, interlocks, timers, counters, star–delta |
| 03 | [SCADA and HMI](notes/03_SCADA_and_HMI.md) | Purdue model, tags, alarms (ISA-18.2), HMI design (ISA-101), security |
| 04 | [Industrial Communication](notes/04_Industrial_Communication.md) | 4–20 mA, RS-485, Profinet, EtherNet/IP, OPC UA, Modbus frames in detail |
| 05 | [Modulation: PWM, VFD, AM/FM/FSK](notes/05_Modulation_PWM_VFD.md) | PWM, sinusoidal PWM in VFDs, V/f control, analog and digital modulation, HART |
| 06 | [Industrial Machines and Safety](notes/06_Industrial_Machines_and_Safety.md) | Motors and starters, sensors, actuators, typical machines, machine safety |

## PLC programs (IEC 61131-3 Structured Text)

| # | Program | What it shows |
|---|---------|---------------|
| 01 | [Motor start/stop](plc-programs/01_motor_start_stop.st) | Seal-in, overload, E-stop, fault reset |
| 02 | [Star–delta starter](plc-programs/02_star_delta_starter.st) | Timed changeover with interlocks and dead time |
| 03 | [Traffic light](plc-programs/03_traffic_light.st) | State machine, timers, night-mode flasher function block |
| 04 | [Tank level control](plc-programs/04_tank_level_control.st) | Analog scaling, hysteresis, duty/standby pump alternation, alarms |
| 05 | [Bottle filling](plc-programs/05_bottle_filling.st) | CASE sequence, cylinder end switches, step watchdog, counter |
| 06 | [Conveyor sorting](plc-programs/06_conveyor_sorting.st) | Part tracking with a FIFO queue, pneumatic pusher |
| 07 | [PID temperature control](plc-programs/07_pid_temperature_control.st) | PID function block with anti-windup, time-proportioned SSR output |

Written for CODESYS / TwinCAT (free to download). Siemens TIA Portal SCL and Rockwell Studio 5000 ST use almost the same syntax. See [plc-programs/README.md](plc-programs/README.md).

## Code

| Folder | What it is |
|--------|------------|
| [`scada-demo/`](scada-demo) | A working mini-SCADA: a simulated PLC + tank process served over **Modbus TCP**, and a **web HMI** with a tank mimic, trend, alarms and controls |
| [`modbus/`](modbus) | `modbus_tcp.py`: a small Modbus TCP server and client (standard library only). `modbus_rtu.py`: RTU frames and CRC-16 by hand |
| [`modulation/`](modulation) | Plots of PWM, sinusoidal PWM, AM, FM and HART FSK |
| [`tests/`](tests) | Automated tests for all the Python code |

![Modulation waveforms](modulation/modulation_waveforms.png)

## Quick start

```bash
git clone https://github.com/hussainzia/industrial-automation-plc-scada.git
cd industrial-automation-plc-scada
pip install -r requirements.txt

# Mini-SCADA: run each in its own terminal
python3 scada-demo/plc_simulator.py      # simulated PLC on Modbus TCP port 5020
python3 scada-demo/hmi_server.py         # open http://localhost:8080

python3 modbus/modbus_rtu.py             # see Modbus RTU frames and CRCs
python3 modulation/modulation_demo.py    # regenerate the modulation plots
python3 -m pytest tests                  # run the tests
```

## Team

| Member | Responsibility |
|--------|----------------|
| Hussain Zia | Project lead, design, documentation, technical coordination, soldering |

## Acknowledgements

- The notes, code and diagrams were developed with the help of Claude, an AI assistant by Anthropic. Commits are marked as co-authored.

## License

[MIT](LICENSE). The notes are for learning; always follow your site's standards, the equipment manuals and local electrical and safety regulations.
