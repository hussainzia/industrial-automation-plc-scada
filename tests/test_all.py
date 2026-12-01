"""Tests for the Python code in this repository.  Run:  python3 -m pytest tests"""
import asyncio, os, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("modbus", "scada-demo", "modulation"):
    sys.path.insert(0, os.path.join(ROOT, sub))

import modbus_rtu as m
import modbus_tcp as mt
import plc_simulator as sim


def test_crc_matches_standard_example():
    # Well-known frame: read 10 holding registers from slave 1 = 01 03 00 00 00 0A C5 CD
    assert m.hexs(m.read_holding_registers(1, 0, 10)) == "01 03 00 00 00 0A C5 CD"


def test_reply_parsing_and_float():
    reply = m.add_crc(bytes([0x01, 0x03, 0x04, 0x43, 0x66, 0x80, 0x00]))
    regs = m.parse_read_registers_reply(reply)
    assert regs == [0x4366, 0x8000] and abs(m.registers_to_float(*regs) - 230.5) < 1e-6


def test_exception_and_bad_crc():
    exc = m.add_crc(bytes([0x01, 0x83, 0x02]))
    try:
        m.parse_read_registers_reply(exc); assert False
    except ValueError as e:
        assert "illegal data address" in str(e)
    bad = bytearray(m.read_holding_registers(1, 0, 10)); bad[-1] ^= 1
    assert not m.check_crc(bytes(bad))


def test_tank_logic_hysteresis_alternation_and_alarms():
    plc = sim.TankPLC()
    assert plc.scan(200, True, False, False, False) ["p1"] is False      # between set-points: idle
    o = plc.scan(360, True, False, False, False); assert o["p1"] and not o["p2"]   # start duty P1
    o = plc.scan(200, True, False, False, False); assert o["p1"]                   # keeps running (hysteresis)
    o = plc.scan(90, True, False, False, False); assert not o["p1"] and plc.cycles == 1
    o = plc.scan(360, True, False, False, False); assert o["p2"] and not o["p1"]   # alternated to P2
    o = plc.scan(360, True, False, True, False);  assert o["p1"] and not o["p2"] and o["horn"]  # P2 fault -> standby P1
    o = plc.scan(460, True, False, False, True); assert o["p1"] and o["p2"] and o["high_high"]  # assist
    o = plc.scan(40, False, False, False, True, man1=True); assert not o["p1"] and o["low_low"]  # dry-run blocks manual
    o = plc.scan(200, False, False, False, True, man1=True); assert o["p1"] and not o["horn"]   # manual + ack


def _start(coro_factory):
    threading.Thread(target=lambda: asyncio.run(coro_factory()), daemon=True).start()
    time.sleep(1.0)


def test_modbus_tcp_interop_with_pymodbus():
    """The server in modbus_tcp.py must answer a standard third-party client correctly."""
    from pymodbus.client import ModbusTcpClient
    srv = mt.ModbusTCPServer()
    srv.registers[0:3] = [123, 456, 789]
    _start(lambda: srv.serve("127.0.0.1", 5098))
    c = ModbusTcpClient("127.0.0.1", port=5098); assert c.connect()
    assert c.read_holding_registers(0, count=3).registers == [123, 456, 789]
    assert not c.write_register(5, 4321).isError() and srv.registers[5] == 4321
    assert not c.write_coil(9, True).isError() and srv.coils[9]
    assert c.read_coils(8, count=3).bits[:3] == [False, True, False]
    assert not c.write_registers(10, [1, 2, 3]).isError() and srv.registers[10:13] == [1, 2, 3]
    assert not c.write_coils(20, [True, False, True]).isError() and srv.coils[20:23] == [True, False, True]
    assert c.read_holding_registers(60, count=10).isError()          # past the end -> exception 2
    c.close()
    ours = mt.ModbusTCPClient("127.0.0.1", 5098)
    assert ours.read_holding_registers(0, 3) == [123, 456, 789]
    try:
        ours.read_holding_registers(60, 10); assert False
    except mt.ModbusError as e:
        assert "2" in str(e)


def test_live_plc_simulator_and_hmi():
    srv = sim.make_server()

    async def go():
        asyncio.create_task(sim.run_plc(srv))
        await srv.serve("127.0.0.1", 5099)
    _start(go)

    os.environ["PLC_PORT"] = "5099"
    import importlib, hmi_server
    importlib.reload(hmi_server)
    c = hmi_server.app.test_client()
    assert b"Tank Station" in c.get("/").data
    s = c.get("/api/state").get_json()
    assert s["ok"] and s["auto"] and s["sp_start"] == 350 and 0 < s["level_cm"] <= 500

    assert c.post("/api/write", json={"name": "sp_start", "value": 150}).get_json()["ok"]
    assert c.post("/api/write", json={"name": "level_cm", "value": 1}).status_code == 400   # read-only
    time.sleep(0.6)
    s = c.get("/api/state").get_json()
    assert s["sp_start"] == 150 and (s["p1"] or s["p2"])      # level ~200 >= new start 150 -> pumping

    c.post("/api/write", json={"name": "auto", "value": 0}); time.sleep(0.5)
    s = c.get("/api/state").get_json()
    assert not s["auto"] and not s["p1"] and not s["p2"]

    c.post("/api/write", json={"name": "man1", "value": 1}); time.sleep(0.5)
    assert c.get("/api/state").get_json()["p1"]


def test_hmi_reports_plc_offline():
    os.environ["PLC_PORT"] = "5097"            # nothing listening here
    import importlib, hmi_server
    importlib.reload(hmi_server)
    r = hmi_server.app.test_client().get("/api/state")
    assert r.status_code == 503 and r.get_json()["ok"] is False


def test_modulation_plot(tmp_path):
    import modulation_demo as md
    out = tmp_path / "w.png"; md.main(str(out))
    assert out.stat().st_size > 50000
    t, s = md.hart_fsk([1, 0])
    assert len(s) == 160 and abs(max(s)) <= 0.5 + 1e-9
