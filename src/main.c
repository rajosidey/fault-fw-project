#include <stdint.h>

#define UART0_BASE     0x40004000U
#define UART0_DATA     (*(volatile uint32_t *)(UART0_BASE + 0x00U))
#define UART0_STATE    (*(volatile uint32_t *)(UART0_BASE + 0x04U))
#define UART0_CTRL     (*(volatile uint32_t *)(UART0_BASE + 0x08U))

#define UART_STATE_TXFULL  (1U << 0)
#define UART_CTRL_TXEN     (1U << 0)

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

int main(void) {
    uart0_init();
    uart0_puts("Milestone 1: Hello from Virtual Cortex-M3!\n");

    while (1) {
    }
}
