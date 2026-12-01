#!/usr/bin/env python3
"""
PLC + process simulator for the SCADA demo.

Simulates a pump-out tank station and exposes it as a Modbus TCP server, the
same way a real PLC would. The control logic matches
plc-programs/04_tank_level_control.st (hysteresis, duty/standby alternation,
high-high assist, low-low dry-run protection, latched alarm horn).

Run:  python3 plc_simulator.py          (Modbus TCP on port 5020)

Modbus map (0-based addresses)
  Holding registers                     Coils
  0  Level            cm  (read)        0  Auto mode           (read/write)
  1  Inflow           L/min (read)      1  Pump 1 running      (read)
  2  Start set-point  cm  (read/write)  2  Pump 2 running      (read)
  3  Stop set-point   cm  (read/write)  3  Pump 1 fault (sim)  (read/write)
  4  Pump cycles      count (read)      4  Pump 2 fault (sim)  (read/write)
                                        5  Alarm HIGH-HIGH     (read)
                                        6  Alarm LOW-LOW       (read)
                                        7  Alarm acknowledge   (write 1, auto-clears)
                                        8  Alarm horn latched  (read)
                                        9  Manual pump 1       (read/write)
                                       10  Manual pump 2       (read/write)
"""
import asyncio
import os
import random
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modbus"))
from modbus_tcp import ModbusTCPServer  # noqa: E402  (small Modbus TCP server, standard library only)

PORT = 5020
SCAN = 0.2              # s between PLC scans
SIM_SPEED = 20          # process runs 20x faster than real time so changes are visible

TANK_AREA_M2 = 2.0
PUMP_LPM = 450          # each pump
HIGH_HIGH_CM = 450
LOW_LOW_CM = 50

(C_AUTO, C_P1, C_P2, C_P1_FAULT, C_P2_FAULT, C_HH, C_LL,
 C_ACK, C_HORN, C_MAN1, C_MAN2) = range(11)


@dataclass
class TankPLC:
    """The control program. scan() is called once per PLC cycle."""
    sp_start: int = 350
    sp_stop: int = 100
    pumping: bool = False
    duty_is_p1: bool = True
    alarm_latched: bool = False
    cycles: int = 0
    out: dict = field(default_factory=dict)

    def scan(self, level_cm, auto, p1_fault, p2_fault, ack, man1=False, man2=False):
        if auto:
            if level_cm >= self.sp_start:
                self.pumping = True
            elif level_cm <= self.sp_stop:
                if self.pumping:                      # end of a cycle: alternate pumps
                    self.duty_is_p1 = not self.duty_is_p1
                    self.cycles += 1
                self.pumping = False
        else:
            self.pumping = False

        high_high = level_cm >= HIGH_HIGH_CM
        low_low = level_cm <= LOW_LOW_CM
        duty_fault, standby_fault = (p1_fault, p2_fault) if self.duty_is_p1 else (p2_fault, p1_fault)
        duty = self.pumping and not duty_fault
        standby = auto and ((self.pumping and duty_fault) or high_high)
        p1, p2 = (duty, standby) if self.duty_is_p1 else (standby, duty)

        if not auto:                                  # manual mode: operator buttons
            p1, p2 = man1, man2
        if low_low:                                   # dry-run protection
            p1 = p2 = False
        p1 = p1 and not p1_fault
        p2 = p2 and not p2_fault

        if high_high or low_low or p1_fault or p2_fault:
            self.alarm_latched = True
        if ack:
            self.alarm_latched = False

        self.out = dict(p1=p1, p2=p2, high_high=high_high, low_low=low_low, horn=self.alarm_latched)
        return self.out


class Process:
    """Very simple tank model with a wandering inflow."""
    def __init__(self):
        self.level_cm = 200.0
        self.inflow = 300.0

    def step(self, p1, p2, dt):
        self.inflow = min(600, max(100, self.inflow + random.uniform(-15, 15)))
        outflow = PUMP_LPM * (int(p1) + int(p2))
        d_level_m = (self.inflow - outflow) / 1000 / 60 * dt / TANK_AREA_M2
        self.level_cm = min(500.0, max(0.0, self.level_cm + d_level_m * 100))


def make_server():
    srv = ModbusTCPServer(coils=16, registers=16)
    srv.registers[2:4] = [350, 100]     # default start / stop set-points
    srv.coils[C_AUTO] = True
    return srv


async def run_plc(srv, plc=None, process=None):
    plc, process = plc or TankPLC(), process or Process()
    co, hr = srv.coils, srv.registers
    while True:
        plc.sp_start, plc.sp_stop = hr[2], hr[3]
        out = plc.scan(round(process.level_cm), co[C_AUTO], co[C_P1_FAULT], co[C_P2_FAULT],
                       co[C_ACK], co[C_MAN1], co[C_MAN2])
        process.step(out["p1"], out["p2"], SCAN * SIM_SPEED)

        hr[0], hr[1], hr[4] = round(process.level_cm), round(process.inflow), plc.cycles
        co[C_P1], co[C_P2] = out["p1"], out["p2"]
        co[C_HH], co[C_LL], co[C_HORN] = out["high_high"], out["low_low"], out["horn"]
        co[C_ACK] = False                 # acknowledge is a momentary command
        await asyncio.sleep(SCAN)


async def main():
    srv = make_server()
    asyncio.create_task(run_plc(srv))
    print(f"PLC simulator running - Modbus TCP on port {PORT}. Ctrl+C to stop.")
    await srv.serve(port=PORT)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
