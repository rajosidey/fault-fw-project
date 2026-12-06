# Fault-Tolerant Embedded Firmware

A bare-metal embedded firmware project demonstrating sensor fault detection, fault injection, and safe fallback recovery on an ARM Cortex-M3 target using QEMU.

## Overview

This project explores how embedded firmware can respond to abnormal sensor readings instead of blindly accepting invalid data.

A simulated sensor provides readings to the firmware. When an abnormal value is detected, the firmware applies a predefined fallback value and verifies the corrected result.

The project also identifies persistent faults, tracks fault events, and validates the behaviour through automated tests.

## Key Features

- Bare-metal firmware development in C
- ARM Cortex-M3 target using QEMU (`mps2-an385`)
- UART-based serial output
- Sensor fault injection:
  - Healthy operation
  - Stuck-high fault
  - Stuck-low fault
  - Intermittent fault
- Abnormal reading detection
- Fallback-based recovery
- Persistent fault detection
- Fault event tracking
- Automated Python-based validation
- Memory footprint and execution-time analysis

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | C |
| Target architecture | ARM Cortex-M3 |
| Compiler | ARM GNU Toolchain |
| Emulator | QEMU |
| Build system | GNU Make |
| Testing | Python |
| Debugging support | GDB Multiarch |
| Development environment | WSL2 / Ubuntu |

## Project Structure

```text
fault-fw-project/
├── src/
│   ├── main.c
│   ├── startup.c
│   └── linker.ld
├── tests/
│   ├── test_firmware.py
│   └── measure_timing.py
├── build/
├── Makefile
├── PERFORMANCE_ANALYSIS.md
└── README.md
```

## Build and Test

Build the different firmware configurations using GNU Make:

```bash
make healthy
make stuck_high
make stuck_low
make intermittent
```

Run the automated validation:

```bash
python3 tests/test_firmware.py
```

The automated test suite validates all four operating scenarios.

## Performance Analysis

Memory footprint and preliminary execution-time measurements are documented in [PERFORMANCE_ANALYSIS.md](PERFORMANCE_ANALYSIS.md).

Execution-time measurements are based on QEMU host-side wall-clock observations, not direct Cortex-M3 hardware cycle measurements.

## Project Status

**Completed:** Fault injection, detection, fallback recovery, persistent fault tracking, automated validation, and preliminary performance analysis.

All four automated test scenarios passed during validation.

## Learning Outcomes

- Understanding bare-metal firmware execution
- Working with ARM Cortex-M architecture
- Using UART for firmware debugging
- Implementing fault detection and recovery logic
- Building automated firmware validation workflows
- Measuring and interpreting embedded software performance
