#include <stdint.h>
#ifndef FAULT_MODE
#define FAULT_MODE 0
#endif
/* CMSDK UART0 base address on MPS2-AN385 */
#define UART0_BASE     0x40004000U
#define UART0_DATA     (*(volatile uint32_t *)(UART0_BASE + 0x00U))
#define UART0_STATE    (*(volatile uint32_t *)(UART0_BASE + 0x04U))
#define UART0_CTRL     (*(volatile uint32_t *)(UART0_BASE + 0x08U))

#define UART_STATE_TXFULL  (1U << 0)
#define UART_CTRL_TXEN     (1U << 0)


static volatile uint32_t fault_count = 0U;
static uint32_t consecutive_faults = 0U;
static uint32_t persistent_fault_count = 0U;

static void uart0_init(void) {
    UART0_CTRL = UART_CTRL_TXEN;
}

static void uart0_putc(char c) {
    while (UART0_STATE & UART_STATE_TXFULL) {
    }
    UART0_DATA = (uint32_t)c;
}

static void uart0_puts(const char *s) {
    while (*s != '\0') {
        if (*s == '\n') {
            uart0_putc('\r');
        }
        uart0_putc(*s++);
    }
}

static void uart0_put_u32(uint32_t val) {
    char buf[11];
    int i = 0;

    if (val == 0U) {
        uart0_putc('0');
        return;
    }
    while (val > 0U && i < 10) {
        buf[i++] = (char)('0' + (val % 10U));
        val /= 10U;
    }
    while (i > 0) {
        uart0_putc(buf[--i]);
    }
}

static uint32_t read_sensor_raw(uint32_t sample) {

    #if FAULT_MODE == 1

        if (sample >= 2U) {
            return 999U; /* Persistent stuck-high fault */
        }

    #elif FAULT_MODE == 2

        if (sample >= 2U) {
            return 0U; /* Persistent stuck-low fault */
        }

    #elif FAULT_MODE == 3

        if (sample == 1U || sample == 3U || sample == 4U) {
            return 999U; /* Intermittent fault */
        }

    #endif

    return 25U + (sample * 5U);
}

int main(void) {
    const uint32_t safe_fallback = 25U;   
    uint32_t sample;

    uart0_init();
    uart0_puts("Boot OK: Cortex-M3 Fault-Injection Demo\n");

    for (sample = 0U; sample < 5U; sample++) {
        uint32_t raw = read_sensor_raw(sample);
        if (raw == 0U || raw > 100U)  {
            fault_count++;
            consecutive_faults++;
            if (consecutive_faults == 2U) {
               persistent_fault_count++;
               uart0_puts("[PERSISTENT FAULT] Sensor failure confirmed!\n");
            }
            uart0_puts("[FAULT] sample=");
            uart0_put_u32(sample);
            uart0_puts(" raw=");
            uart0_put_u32(raw);
            uart0_puts(" -> fallback=");
            uart0_put_u32(safe_fallback);
            uart0_puts(" faults=");
            uart0_put_u32(fault_count);
            uart0_puts("\n");
            raw = safe_fallback;
	    uart0_puts("Verified corrected value=");
            uart0_put_u32(raw);
            uart0_puts("\n");

        } else {
            consecutive_faults = 0U;
            uart0_puts("[OK] sample=");
            uart0_put_u32(sample);
            uart0_puts(" val=");
            uart0_put_u32(raw);
            uart0_puts("\n");
        }
    }

    uart0_puts("Run complete. Total faults: ");
    uart0_put_u32(fault_count);
    uart0_puts("\n");
    uart0_puts("Persistent fault events: ");
    uart0_put_u32(persistent_fault_count);
    uart0_puts("\n");

    while (1) {
    }
}
