"""Probe NEO serial port with various DTR/RTS combinations to find what wakes it up."""
import itertools
import time

import serial

PORT = "COM3"
BAUD = 115200


def probe(dtr, rts, baud=BAUD, seconds=2.0):
    try:
        s = serial.Serial()
        s.port = PORT
        s.baudrate = baud
        s.timeout = 0.05
        s.dtr = dtr
        s.rts = rts
        s.open()
        s.reset_input_buffer()
        t0 = time.time()
        data = b""
        while time.time() - t0 < seconds:
            data += s.read(256)
        s.close()
        return len(data), data
    except Exception as e:  # noqa: BLE001
        return -1, str(e).encode()


def main():
    print("== DTR/RTS combinations @115200, 2s each ==")
    for dtr, rts in itertools.product([True, False], repeat=2):
        n, data = probe(dtr, rts)
        print(f"dtr={dtr!s:5} rts={rts!s:5} -> {n:4} bytes | {data[:80].hex(' ')}")

    print("== ascend baud while toggling DTR ==")
    for baud in (115200, 921600, 230400, 460800, 1000000):
        n, data = probe(False, True, baud=baud, seconds=1.5)
        print(f"baud={baud:7} dtr=False rts=True -> {n:4} bytes | {data[:80].hex(' ')}")


if __name__ == "__main__":
    main()
