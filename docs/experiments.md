# Repeating the observations · 复现实验

## 1. Offline · 离线

Run `python -m unittest -v` from the root. The tests cover the 34 classified bytes and the count of unknown values across all 256 possibilities. These checks verify the model, not the device.

编号只表示原始观察顺序，不能据此指定物理位置。下表从实测笔记整理。

| Label | Press | Release |
|---|---|---|
| K01 | 0A | 8A |
| K02 | 02 | 82 |
| K03 | 22 | A2 |
| K04 | 23 | A3 |
| K05 | 2A | AA |
| K06 | 37 | B7 |
| K07 | 38 | B8 |
| K08 | 12 | 92 |
| K09 | 10 | 90 |
| K10 | 13 | 93 |
| K11 | 11 | 91 |
| K12 | 00 | 80 |
| K13 | 03 | 83 |
| K14 | 01 | 81 |

| Axis hypothesis | A | B |
|---|---|---|
| 1 | 09 | 49 |
| 2 | 04 | 44 |
| 3 | 0F | 4F |

Rotary steps have no matching release. Do not interpret every byte below 80 hex as a button press. 旋钮方向与具体轴的位置需要逐个标注。

## 2. Direct capture · 直连采样

Connect NEO directly to the PC without the dock. Use the device's own serial port. Close software holding that port. The passive recorder expects an active stream and does not initialize the controller.

```powershell
python -m pip install -r requirements.txt
python capture.py --port COM3 --seconds 120
```

1. Leave three seconds idle. Enter a label before each control. 静置三秒，输入控件名并回车打标。
2. Tap and release once. Wait two seconds. Repeat three times. 每次只操作一个按键，分开记录长按和短按。
3. Rotate one detent each way. Reverse the order on a second run. 对照动作方向，避免用时间顺序猜测轴号。
4. Compare repeated bytes. A 20 ms idle gap splits logging chunks, not protocol frames. 无输出时先检查端口占用和设备初始化状态。原始日志留在本机 captures 目录。

## 3. Bridge timing · 桥接计时

Use the default dock firmware, no battery, right COM port to PC, left port empty. Stop other serial and BLE clients. Run `python ble_latency_e2e.py COM4`. The script issues simulated key events and times the path from a serial command to a matching BLE notification. Three warm-ups precede 25 trials.

该实验包含串口、模拟输入处理、无线传输和主机调度，不含真实 NEO 的 USB 采样。记录成功样本数和超时次数，勿与真实按键转发延迟混用。
