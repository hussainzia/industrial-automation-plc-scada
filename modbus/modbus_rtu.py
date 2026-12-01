#!/usr/bin/env python3
"""
Modbus RTU frames by hand: build requests, compute the CRC-16 and decode
replies. Useful for understanding the protocol and for debugging with a
USB-RS485 adapter and a serial terminal.

    python3 modbus_rtu.py
"""
import struct


def crc16_modbus(data: bytes) -> int:
    """CRC-16/MODBUS: poly 0xA001 (reflected 0x8005), init 0xFFFF."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def add_crc(pdu: bytes) -> bytes:
    """Append the CRC low byte first, as Modbus RTU requires."""
    return pdu + struct.pack("<H", crc16_modbus(pdu))


def check_crc(frame: bytes) -> bool:
    return len(frame) >= 4 and crc16_modbus(frame[:-2]) == struct.unpack("<H", frame[-2:])[0]


def read_holding_registers(slave: int, start: int, count: int) -> bytes:
    """Function 03. start is the 0-based offset (40001 -> 0)."""
    if not 1 <= count <= 125:
        raise ValueError("count must be 1..125")
    return add_crc(struct.pack(">BBHH", slave, 0x03, start, count))


def write_single_register(slave: int, address: int, value: int) -> bytes:
    """Function 06."""
    return add_crc(struct.pack(">BBHH", slave, 0x06, address, value & 0xFFFF))


def write_single_coil(slave: int, address: int, on: bool) -> bytes:
    """Function 05: ON = 0xFF00, OFF = 0x0000."""
    return add_crc(struct.pack(">BBHH", slave, 0x05, address, 0xFF00 if on else 0x0000))


EXCEPTIONS = {1: "illegal function", 2: "illegal data address", 3: "illegal data value",
              4: "slave device failure", 6: "slave device busy"}


def parse_read_registers_reply(frame: bytes) -> list:
    """Decode a function 03/04 reply into a list of 16-bit register values."""
    if not check_crc(frame):
        raise ValueError("CRC error")
    slave, func = frame[0], frame[1]
    if func & 0x80:
        raise ValueError(f"slave {slave} exception: {EXCEPTIONS.get(frame[2], frame[2])}")
    byte_count = frame[2]
    return list(struct.unpack(f">{byte_count // 2}H", frame[3:3 + byte_count]))


def registers_to_float(hi: int, lo: int, swap_words=False) -> float:
    """Two 16-bit registers -> IEEE-754 float (word order differs between devices)."""
    if swap_words:
        hi, lo = lo, hi
    return struct.unpack(">f", struct.pack(">HH", hi, lo))[0]


def hexs(frame: bytes) -> str:
    return " ".join(f"{b:02X}" for b in frame)


if __name__ == "__main__":
    req = read_holding_registers(slave=1, start=0, count=10)
    print("Read 10 holding registers from slave 1 :", hexs(req))
    print("Write 1234 to register 40002, slave 17 :", hexs(write_single_register(17, 1, 1234)))
    print("Switch coil 00001 ON, slave 1          :", hexs(write_single_coil(1, 0, True)))

    reply = add_crc(bytes([0x01, 0x03, 0x04, 0x43, 0x66, 0x80, 0x00]))   # 230.5 as a float
    regs = parse_read_registers_reply(reply)
    print("Reply", hexs(reply), "-> registers", regs, "-> float", registers_to_float(*regs))
