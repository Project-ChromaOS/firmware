# Project ChromaOS Shared Firmware Pool (`firmware`)

[![CI](https://github.com/Project-ChromaOS/firmware/actions/workflows/ci.yml/badge.svg)](https://github.com/Project-ChromaOS/firmware/actions/workflows/ci.yml)
[![License: GPL-3.0 (tooling)](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)
![Arch: ARM64](https://img.shields.io/badge/Arch-ARM64-informational)

Modular, deduplicated `/lib/firmware` repository for **Project ChromaOS** — organized by wireless chipset, SoC, and board calibration payloads.

Instead of bundling duplicate Qualcomm/Wi-Fi/Bluetooth blobs inside every `device_<vendor>` repository (`<codename>/`), each device declares `kernel.firmware_sets` in `device.yaml`:

```yaml
kernel:
  firmware_sets:
    - common/regulatory
    - wlan/qcom-wcn7860
    - soc/qcom-sm8750
    - board/xiaomi-piano
```

## Available Sets

| Set Path | Scope | Contents |
|---|---|---|
| `common/regulatory` | Universal | Linux wireless `regulatory.db` & `regulatory.db.p7s` |
| `wlan/qcom-wcn7860` | Chipset | `ath12k/WCN7860/hw2.0/*` + `qca/gngbtfw*` / `gngbtnv*` |
| `soc/qcom-sm8750` | SoC (SD 8 Elite) | Adreno `gen80000_*` firmware + `qcom/sm8750/vpu35_4v.mbn` |
| `board/xiaomi-piano` | Xiaomi Pad 8 Pro | Signed ADSP/CDSP/ZAP DSPs, FS19xx, NT36532 TP FW, WN8030 MCU, UCM topology |

## Staging Tool

```bash
python3 tools/stage-firmware.py \
  --sets common/regulatory wlan/qcom-wcn7860 soc/qcom-sm8750 board/xiaomi-piano \
  --out /tmp/fw-stage \
  --manifest ../device_xiaomi/piano/firmware/firmware.manifest
```

See [`sets.yaml`](sets.yaml) for the declarative catalog.

## Community

- **QQ Group (交流群)**: `1092274657`
