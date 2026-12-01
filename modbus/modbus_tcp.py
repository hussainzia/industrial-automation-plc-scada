#!/usr/bin/env python3
"""
A small, dependency-free Modbus TCP server and client (standard library only).

Supports the most-used function codes:
  01 read coils, 02 read discrete inputs, 03 read holding registers,
  04 read input registers, 05 write single coil, 06 write single register,
  15 write multiple coils, 16 write multiple registers.

It is meant for learning and simulation (the SCADA demo uses it as its "PLC").
Any standard Modbus tool (pymodbus, Modbus Poll, QModMaster, a SCADA driver)
can talk to the server.

    python3 modbus_tcp.py      # starts a test server on port 5020
"""
import asyncio
import socket
import struct
import threading

ILLEGAL_FUNCTION, ILLEGAL_ADDRESS, ILLEGAL_VALUE = 1, 2, 3


class ModbusError(Exception):
    pass


def _pack_bits(bits):
    out = bytearray((len(bits) + 7) // 8)
    for i, bit in enumerate(bits):
        if bit:
            out[i // 8] |= 1 << (i % 8)          # first bit = LSB of first byte
    return bytes(out)


def _unpack_bits(data, count):
    return [bool(data[i // 8] >> (i % 8) & 1) for i in range(count)]


class ModbusTCPServer:
    """Coils and holding registers live in plain Python lists (0-based)."""

    def __init__(self, coils=64, registers=64):
        self.coils = [False] * coils
        self.registers = [0] * registers

    # ---- protocol ----
    def process(self, pdu: bytes) -> bytes:
        fc = pdu[0]
        try:
            if fc in (1, 2):
                addr, count = struct.unpack(">HH", pdu[1:5])
                self._check(addr, count, len(self.coils), 2000)
                data = _pack_bits(self.coils[addr:addr + count])
                return bytes([fc, len(data)]) + data
            if fc in (3, 4):
                addr, count = struct.unpack(">HH", pdu[1:5])
                self._check(addr, count, len(self.registers), 125)
                return bytes([fc, 2 * count]) + struct.pack(f">{count}H", *self.registers[addr:addr + count])
            if fc == 5:
                addr, value = struct.unpack(">HH", pdu[1:5])
                self._check(addr, 1, len(self.coils), 1)
                if value not in (0xFF00, 0x0000):
                    raise ModbusError(ILLEGAL_VALUE)
                self.coils[addr] = value == 0xFF00
                return pdu[:5]
            if fc == 6:
                addr, value = struct.unpack(">HH", pdu[1:5])
                self._check(addr, 1, len(self.registers), 1)
                self.registers[addr] = value
                return pdu[:5]
            if fc == 15:
                addr, count, _ = struct.unpack(">HHB", pdu[1:6])
                self._check(addr, count, len(self.coils), 1968)
                self.coils[addr:addr + count] = _unpack_bits(pdu[6:], count)
                return pdu[:5]
            if fc == 16:
                addr, count, _ = struct.unpack(">HHB", pdu[1:6])
                self._check(addr, count, len(self.registers), 123)
                self.registers[addr:addr + count] = list(struct.unpack(f">{count}H", pdu[6:6 + 2 * count]))
                return pdu[:5]
            raise ModbusError(ILLEGAL_FUNCTION)
        except ModbusError as exc:
            return bytes([fc | 0x80, exc.args[0]])
        except struct.error:
            return bytes([fc | 0x80, ILLEGAL_VALUE])

    @staticmethod
    def _check(addr, count, size, max_count):
        if not 1 <= count <= max_count:
            raise ModbusError(ILLEGAL_VALUE)
        if addr + count > size:
            raise ModbusError(ILLEGAL_ADDRESS)

    # ---- networking ----
    async def _handle(self, reader, writer):
        try:
            while True:
                header = await reader.readexactly(7)                  # MBAP header
                tid, pid, length, unit = struct.unpack(">HHHB", header)
                pdu = await reader.readexactly(length - 1)
                resp = self.process(pdu)
                writer.write(struct.pack(">HHHB", tid, pid, len(resp) + 1, unit) + resp)
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            writer.close()

    async def serve(self, host="0.0.0.0", port=502):
        server = await asyncio.start_server(self._handle, host, port)
        async with server:
            await server.serve_forever()


class ModbusTCPClient:
    """Blocking client. Thread-safe: one request at a time."""

    def __init__(self, host, port=502, unit_id=1, timeout=1.0):
        self.host, self.port, self.unit_id, self.timeout = host, port, unit_id, timeout
        self.sock = None
        self.tid = 0
        self.lock = threading.Lock()

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def _recv(self, n):
        data = b""
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise ConnectionError("connection closed")
            data += chunk
        return data

    def request(self, pdu: bytes) -> bytes:
        with self.lock:
            try:
                if self.sock is None:
                    self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
                self.tid = (self.tid + 1) & 0xFFFF
                self.sock.sendall(struct.pack(">HHHB", self.tid, 0, len(pdu) + 1, self.unit_id) + pdu)
                tid, _, length, _ = struct.unpack(">HHHB", self._recv(7))
                resp = self._recv(length - 1)
            except OSError:
                self.close()
                raise
        if resp[0] & 0x80:
            raise ModbusError(f"exception code {resp[1]}")
        return resp

    def read_coils(self, addr, count):
        return _unpack_bits(self.request(struct.pack(">BHH", 1, addr, count))[2:], count)

    def read_holding_registers(self, addr, count):
        resp = self.request(struct.pack(">BHH", 3, addr, count))
        return list(struct.unpack(f">{count}H", resp[2:2 + 2 * count]))

    def write_coil(self, addr, on):
        self.request(struct.pack(">BHH", 5, addr, 0xFF00 if on else 0))

    def write_register(self, addr, value):
        self.request(struct.pack(">BHH", 6, addr, value & 0xFFFF))


if __name__ == "__main__":
    srv = ModbusTCPServer()
    srv.registers[0:3] = [123, 456, 789]
    print("Test Modbus TCP server on port 5020 - holding registers 0..2 = 123, 456, 789")
    asyncio.run(srv.serve(port=5020))
