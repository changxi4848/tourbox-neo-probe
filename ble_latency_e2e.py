# -*- coding: utf-8 -*-
"""端到端延迟：串口命令触发按键通知 → 测 PC 收到 BLE 通知的时间。

用 neo_sim 的 CLI：KP 00（按下 tall）/ KR 00（松开）。
测的是「触发 → 主机收到通知」的完整链路（UART + 设备处理 + BLE + Windows 栈）。
"""
import asyncio
import statistics
import sys
import time

import serial
from bleak import BleakClient, BleakScanner

NOTIFY_CHAR = "0000fff1-0000-1000-8000-00805f9b34fb"
WRITE_CHAR = "0000fff2-0000-1000-8000-00805f9b34fb"
UNLOCK = bytes.fromhex("5500078894001afe")
COM = sys.argv[1] if len(sys.argv) > 1 else "COM4"
SAMPLES = 25


class Meter:
    def __init__(self):
        self.t0 = 0.0
        self.pending = False
        self.lat = []
        self.stamps = []

    def on_notify(self, sender, data: bytearray):
        now = time.perf_counter()
        self.stamps.append((now, bytes(data)))
        if self.pending and bytes(data) == b"\x00":
            self.pending = False
            self.lat.append((now - self.t0) * 1000.0)


async def main():
    print("扫描 S3 Relay Dock ...")
    dev = await BleakScanner.find_device_by_filter(
        lambda d, ad: ad.local_name == "S3 Relay Dock", timeout=15.0)
    if not dev:
        print("未找到设备")
        return 1
    print(f"找到 {dev.name} [{dev.address}]")

    ser = serial.Serial(COM, 115200, timeout=0.05)
    meter = Meter()
    async with BleakClient(dev, timeout=20.0) as client:
        await client.start_notify(NOTIFY_CHAR, meter.on_notify)
        await asyncio.sleep(0.4)
        await client.write_gatt_char(WRITE_CHAR, UNLOCK, response=False)
        await asyncio.sleep(1.0)

        # 预热
        for _ in range(3):
            ser.write(b"KP 00\r\n")
            await asyncio.sleep(0.2)
            ser.write(b"KR 00\r\n")
            await asyncio.sleep(0.2)
        meter.lat.clear()

        for i in range(SAMPLES):
            meter.pending = True
            meter.t0 = time.perf_counter()
            ser.write(b"KP 00\r\n")
            dl = time.perf_counter() + 0.6
            while meter.pending and time.perf_counter() < dl:
                await asyncio.sleep(0.0005)
            if meter.pending:
                meter.pending = False
            ser.write(b"KR 00\r\n")
            await asyncio.sleep(0.12)

        await client.stop_notify(NOTIFY_CHAR)
    ser.close()

    d = sorted(meter.lat)
    if not d:
        print("无样本（板子是否连接？CLI 是否可用？）")
        return 1
    print()
    print(f"样本数     {len(d)}")
    print(f"最小       {d[0]:.2f} ms")
    print(f"中位       {statistics.median(d):.2f} ms")
    print(f"平均       {statistics.mean(d):.2f} ms")
    print(f"P90        {d[min(len(d)-1, int(len(d)*0.9))]:.2f} ms")
    print(f"最大       {d[-1]:.2f} ms")
    print(f"标准差     {statistics.pstdev(d):.2f} ms")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
