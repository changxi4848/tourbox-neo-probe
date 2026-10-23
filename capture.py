"""
TourBox NEO serial capture tool.

Purpose: record raw bytes from the TourBox NEO (VID_CAFE PID_4001, COM3)
with millisecond timestamps and low-latency chunk boundaries, so each chunk can be
matched to the physical control the user pressed.

Usage:
    python capture.py                 # capture to captures/session_<time>.log
    python capture.py --port COM3
    python capture.py --seconds 120   # auto stop after N seconds

While capturing, type a label + Enter to inject a marker into the log, e.g.
    > undo
The marker is written with the current timestamp so you can align your actions later.

Press Ctrl+C or type 'q' + Enter to stop.

Output format (one line per event):
    [hh:mm:ss.mmm] MARK | <text>                                  user marker
    [hh:mm:ss.mmm] +0.012s | 14 bytes | 02 0a ff ...               data chunk
Attribute the chunk delta (+Xs) = time since previous chunk.
"""

import argparse
import os
import queue
import re
import sys
import threading
import time
from datetime import datetime

try:
    import serial
except ImportError:
    sys.exit("pyserial is required:  python -m pip install pyserial")


def now_stamp():
    t = datetime.now()
    return t.strftime("%H:%M:%S.") + f"{t.microsecond // 1000:03d}"


def hexstr(data: bytes) -> str:
    return " ".join(f"{b:02x}" for b in data)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="COM3")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--seconds", type=float, default=0, help="0 = run until stopped")
    ap.add_argument("--out", default="", help="log file path")
    ap.add_argument(
        "--idle-gap",
        type=float,
        default=0.02,
        help="seconds of silence that splits one chunk from the next (default 0.02)",
    )
    args = ap.parse_args()

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "captures")
    os.makedirs(out_dir, exist_ok=True)
    if not args.out:
        args.out = os.path.join(out_dir, "session_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".log")

    print(f"[i] port      : {args.port} @ {args.baud}")
    print(f"[i] log file  : {args.out}")
    print("[i] type a label + Enter to insert a MARKER; type 'q' to stop")

    try:
        ser = serial.Serial(args.port, args.baud, timeout=0.005, parity=serial.PARITY_NONE,
                            bytesize=serial.EIGHTBITS, stopbits=serial.STOPBITS_ONE)
    except Exception as e:  # noqa: BLE001
        print(f"[!] cannot open {args.port}: {type(e).__name__}: {e}")
        print("    -> make sure host software is fully closed (it holds the port exclusively)")
        return 1

    log = open(args.out, "w", encoding="utf-8", buffering=1)
    log.write(f"# TourBox NEO capture\n# port={args.port} baud={args.baud}\n")
    log.write(f"# started={datetime.now().isoformat(timespec='milliseconds')}\n")
    log.write(f"# idle_gap={args.idle_gap}s\n\n")

    stop = threading.Event()
    marks: "queue.Queue[str]" = queue.Queue()

    def reader():
        try:
            while sys.stdin:
                line = sys.stdin.readline()
                if not line:
                    break
                line = line.strip()
                if line.lower() in ("q", "quit", "exit"):
                    stop.set()
                    break
                if line:
                    marks.put(line)
        except Exception:  # noqa: BLE001
            pass

    threading.Thread(target=reader, daemon=True).start()

    t_start = time.perf_counter()
    t_prev_chunk = t_start
    buf = bytearray()
    last_rx = None
    total_chunks = 0
    total_bytes = 0
    chunk_counter = 0

    def flush_chunk():
        nonlocal buf, t_prev_chunk, total_chunks, total_bytes, chunk_counter
        if not buf:
            return
        dt = time.perf_counter() - t_prev_chunk
        t_prev_chunk = time.perf_counter()
        total_chunks += 1
        total_bytes += len(buf)
        chunk_counter += 1
        line = f"[{now_stamp()}] #{chunk_counter:04d} +{dt:7.3f}s | {len(buf):3d} bytes | {hexstr(bytes(buf))}"
        print(line, flush=True)
        log.write(line + "\n")
        buf = bytearray()

    print("[>] capturing...")
    try:
        while not stop.is_set():
            if args.seconds and (time.perf_counter() - t_start) >= args.seconds:
                break
            while not marks.empty():
                m = marks.get()
                flush_chunk()
                line = f"[{now_stamp()}] MARK | {m}"
                print(line, flush=True)
                log.write(line + "\n")
            data = ser.read(256)
            if data:
                now = time.perf_counter()
                if buf and last_rx is not None and (now - last_rx) > args.idle_gap:
                    flush_chunk()
                buf.extend(data)
                last_rx = now
            else:
                if buf and last_rx is not None and (time.perf_counter() - last_rx) > args.idle_gap:
                    flush_chunk()
    except KeyboardInterrupt:
        print("\n[i] interrupted")
    finally:
        flush_chunk()
        ser.close()
        el = time.perf_counter() - t_start
        summary = f"# END chunks={total_chunks} bytes={total_bytes} elapsed={el:.1f}s"
        log.write("\n" + summary + "\n")
        log.close()
        print(f"[i] {summary}")
        print(f"[i] saved -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
