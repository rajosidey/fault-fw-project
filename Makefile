.RECIPEPREFIX := >

CC      = arm-none-eabi-gcc
OBJCOPY = arm-none-eabi-objcopy
SIZE    = arm-none-eabi-size

CFLAGS  = -mcpu=cortex-m3 -mthumb -O2 -Wall -Wextra -ffreestanding -nostdlib
LDFLAGS = -mcpu=cortex-m3 -mthumb -T src/linker.ld -nostartfiles -Wl,--gc-sections

BUILD_DIR = build
TARGET    = $(BUILD_DIR)/firmware

SRCS = src/startup.c src/main.c
OBJS = $(patsubst src/%.c,$(BUILD_DIR)/%.o,$(SRCS))

all: $(TARGET).elf $(TARGET).bin

$(BUILD_DIR):
>mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/%.o: src/%.c | $(BUILD_DIR)
>$(CC) $(CFLAGS) -c $< -o $@

$(TARGET).elf: $(OBJS)
>$(CC) $(OBJS) $(LDFLAGS) -o $@
>$(SIZE) $@

$(TARGET).bin: $(TARGET).elf
>$(OBJCOPY) -O binary $< $@

healthy:
>$(MAKE) clean
>$(MAKE) all CFLAGS="$(CFLAGS) -DFAULT_MODE=0"

stuck_high:
>$(MAKE) clean
>$(MAKE) all CFLAGS="$(CFLAGS) -DFAULT_MODE=1"

stuck_low:
>$(MAKE) clean
>$(MAKE) all CFLAGS="$(CFLAGS) -DFAULT_MODE=2"

intermittent:
>$(MAKE) clean
>$(MAKE) all CFLAGS="$(CFLAGS) -DFAULT_MODE=3"

clean:
>rm -rf $(BUILD_DIR)

.PHONY: all clean healthy stuck_high stuck_low intermittent
