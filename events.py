"""Classify observed NEO input bytes, without assuming physical positions."""
import sys

KEYS = bytes.fromhex("0a 02 22 23 2a 37 38 12 10 13 11 00 03 01")
AXES = bytes.fromhex("09 04 0f")


def decode(code):
    for index, base in enumerate(AXES, 1):
        if code in (base, base | 0x40):
            return f"axis {index} " + ("B" if code & 0x40 else "A")
    if code & 0x7f in KEYS:
        number = KEYS.index(code & 0x7f) + 1
        return f"K{number:02} " + ("up" if code & 0x80 else "down")
    return "unknown"


if __name__ == "__main__":
    stream = " ".join(sys.argv[1:]) or "0a 8a 09 49 ff"
    for value in bytes.fromhex(stream):
        print(f"{value:02X}  {decode(value)}")
