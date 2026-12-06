# Performance Analysis – Speed and Memory

## 1. Memory Usage Comparison

Memory usage was measured using:

arm-none-eabi-size build/firmware.elf

| Firmware Mode | Text (bytes) | Data (bytes) | BSS (bytes) | Total (bytes) |
|---------------|--------------|-------------|------------|---------------|
| Healthy       | 526          | 0           | 4          | 530           |
| Stuck-high    | 798          | 0           | 12         | 810           |
| Stuck-low     | 802          | 0           | 12         | 814           |
| Intermittent  | 794          | 0           | 12         | 806           |

## 2. Observations

- The healthy firmware has the lowest memory footprint.
- Fault-injection firmware uses additional program memory.
- BSS usage increases from 4 bytes to 12 bytes in fault-injection builds.
- Stuck-low has the highest total memory usage at 814 bytes.
- Intermittent has the lowest memory usage among the fault-injection builds at 806 bytes.

## 3. Interpretation

The additional memory usage is associated with the extra instructions and state required for fault injection, fault detection, fault counting, and fallback recovery.

The results are consistent with the general expectation that software-based fault-handling mechanisms introduce resource overhead.

## 4. Measurement Environment

- Target architecture: ARM Cortex-M3
- Emulator: QEMU (mps2-an385)
- Compiler: arm-none-eabi-gcc
- Optimization: -O2

Note: These measurements represent the compiled firmware memory footprint.
They do not represent execution-time measurements on physical hardware.
