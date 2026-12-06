# Performance Analysis – Memory and Timing

## 1. Memory Usage Comparison

To understand how much memory each firmware version uses, I measured the compiled firmware using the GNU ARM `size` utility.

The measurements are shown below:

| Firmware Mode | Text (bytes) | Data (bytes) | BSS (bytes) | Total (bytes) |
|---------------|--------------|-------------|------------|---------------|
| Healthy       | 526          | 0           | 4          | 530           |
| Stuck-high    | 798          | 0           | 12         | 810           |
| Stuck-low     | 802          | 0           | 12         | 814           |
| Intermittent  | 794          | 0           | 12         | 806           |

The total is calculated by adding the Text, Data and BSS sections.

## 2. Memory Analysis

A comparison of the four builds shows that the healthy firmware uses the least memory. The fault-injection versions require more space because they include additional code and variables for detecting faults, tracking fault events and performing fallback recovery.

The BSS section also increases from 4 bytes in the healthy build to 12 bytes in the fault-injection builds.

Among the fault-injection versions, stuck-low has the highest total memory usage at 814 bytes, while intermittent has the lowest at 806 bytes.

## 3. Interpretation

The increase in memory usage is expected because the firmware needs additional instructions and variables to handle different fault conditions.

The Text section contains the program code and read-only data, while Data and BSS contain global and static variables that occupy RAM during execution.

It is worth noting that the reported total is the combined size of these sections. It does not represent the complete RAM requirement of the firmware.

Overall, the measurements show that adding fault-detection and recovery features introduces some memory overhead.

## 4. Preliminary Timing Analysis

Along with memory usage, I also wanted to get an idea of how long each firmware version takes to complete its execution.

For this, I used a Python script to launch QEMU and measure the time until the firmware printed the `Run complete.` message.

Each firmware mode was tested 20 times, and the average time was calculated.

| Firmware Mode | Average Time (seconds) |
|---------------|------------------------|
| Healthy       | 0.0415                 |
| Stuck-high    | 0.0428                 |
| Stuck-low     | 0.0413                 |
| Intermittent  | 0.0425                 |

### Observations

The measured times were quite close across all four firmware versions.

- Healthy completed in an average of 0.0415 seconds.
- Stuck-high recorded the highest average time of 0.0428 seconds.
- Stuck-low recorded the lowest average time of 0.0413 seconds.
- Intermittent completed in an average of 0.0425 seconds.

The difference between the highest and lowest averages was approximately 1.5 milliseconds.

### Measurement Limitations

These timings were recorded while running the firmware in QEMU on the host computer. Therefore, they include more than just the time taken by the firmware itself.

Factors such as QEMU startup, host scheduling and UART output also affect the measured time.

For this reason, the results should be treated as preliminary simulation timings rather than actual Cortex-M3 execution times. A dedicated hardware timer or cycle-counting mechanism would be needed to measure the processor's execution time more accurately.

## 5. Measurement Environment

The experiments were carried out using the following setup:

- Target architecture: ARM Cortex-M3
- Emulator: QEMU 10.2.1
- Emulated machine: mps2-an385
- Compiler: arm-none-eabi-gcc
- Optimization level: -O2
- Python: 3.14.4
- Timing repetitions: 20 per firmware mode

## 6. Conclusion

The memory analysis shows that the fault-injection and recovery features require some additional memory compared with the healthy firmware.

The timing experiment also showed that all four firmware versions had very similar QEMU startup-to-completion times.

Although these measurements give us a useful initial understanding of the firmware's resource usage, they are limited to the emulated environment. Further testing on physical hardware would be needed to determine the actual execution performance of the Cortex-M3 implementation.
