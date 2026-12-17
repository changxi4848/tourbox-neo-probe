# TourBox NEO Protocol Notes

[简体中文](README.zh-CN.md)

A notebook on button edges and rotary steps from the TourBox NEO USB interface. It includes capture tools, derived observations and an offline decoder. Raw dumps and vendor profiles are excluded.

```mermaid
flowchart LR
    N[NEO] -->|CDC| T[Timestamped samples]
    T --> M[Manual labels]
    M --> H[Event hypotheses]
    H --> D[Offline decoder]
    D --> V[Repeat on hardware]
```

## Start with five bytes

Run `python events.py 0A 8A 09 49 FF`. The first two bytes form a press and release. The next two suggest opposite directions on one axis. The last is intentionally unknown. No hardware or packages required.

| Layer | Observation |
|---|---|
| USB CDC | CAFE:4001 at 115200 8N1 |
| 14 button pairs | Release = press OR 0x80 |
| 3 rotary pairs | One byte per step, 0x40 apart, orientation unverified |
| BLE bridge | FFF0 service, FFF1 events, FFF2 control, FFF3 reserved |

[Reproduction and code table](docs/experiments.md) · [Dock firmware](https://github.com/changxi4848/esp32s3-relay-dock)

The original bridge ran on Windows. Android support is planned. BLE belongs to the bridge. The NEO itself communicates over USB.

[MIT](LICENSE) · Independent research
