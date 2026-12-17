# TourBox NEO Protocol Notes

[English](README.md)

记录 TourBox NEO 的 USB 输入事件如何对应按下、松开和旋转。这里保留采样工具、实验设计和整理后的规律。原始转储与第三方配置不随仓库分发。

```mermaid
flowchart LR
    N[NEO] -->|CDC| T[Timestamped samples]
    T --> M[Manual labels]
    M --> H[Event hypotheses]
    H --> D[Offline decoder]
    D --> V[Repeat on hardware]
```

## 从五个字节开始

运行 `python events.py 0A 8A 09 49 FF`。前两个字节是一对按下与松开，随后是同一候选轴的两个方向。最后一个字节没有已知映射，解码器保留为 unknown。无需硬件或第三方依赖。

| 层 | 观察结果 |
|---|---|
| USB CDC | CAFE:4001，115200 8N1 |
| 14 组按键 | 松开码等于按下码按位或 0x80 |
| 3 组旋转 | 每步一个字节，组内相差 0x40，方向待标定 |
| BLE 桥接 | FFF0 服务，FFF1 通知，FFF2 控制，FFF3 保留 |

[实验步骤与完整码表](docs/experiments.md) · [底座固件](https://github.com/changxi4848/esp32s3-relay-dock)

Windows 原型已验证，Android 规划中。BLE 接口属于桥接固件，NEO 本身使用 USB。

[MIT](LICENSE) · Independent research
