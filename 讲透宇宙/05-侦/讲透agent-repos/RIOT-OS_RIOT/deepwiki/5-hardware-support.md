<!-- source: DeepWiki mcp.deepwiki.com · repo RIOT-OS/RIOT · page 5 Hardware Support · fetched 2026-11-19 -->

# Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu/esp32/Kconfig](cpu/esp32/Kconfig)
- [cpu/esp32/Kconfig.common](cpu/esp32/Kconfig.common)
- [cpu/esp32/Kconfig.esp32](cpu/esp32/Kconfig.esp32)
- [cpu/esp32/Kconfig.esp32c3](cpu/esp32/Kconfig.esp32c3)
- [cpu/esp32/Kconfig.esp32s2](cpu/esp32/Kconfig.esp32s2)
- [cpu/esp32/Kconfig.esp32s3](cpu/esp32/Kconfig.esp32s3)
- [cpu/esp32/Kconfig.esp32x](cpu/esp32/Kconfig.esp32x)
- [cpu/esp32/Makefile](cpu/esp32/Makefile)
- [cpu/esp32/Makefile.dep](cpu/esp32/Makefile.dep)
- [cpu/esp32/Makefile.features](cpu/esp32/Makefile.features)
- [cpu/esp32/Makefile.include](cpu/esp32/Makefile.include)
- [cpu/esp32/esp_ztimer.c](cpu/esp32/esp_ztimer.c)
- [cpu/esp32/include/adc_arch.h](cpu/esp32/include/adc_arch.h)
- [cpu/esp32/include/adc_arch_private.h](cpu/esp32/include/adc_arch_private.h)
- [cpu/esp32/include/can_esp.h](cpu/esp32/include/can_esp.h)
- [cpu/esp32/include/gpio_arch.h](cpu/esp32/include/gpio_arch.h)
- [cpu/esp32/include/irq_arch.h](cpu/esp32/include/irq_arch.h)
- [cpu/esp32/include/periph_cpu.h](cpu/esp32/include/periph_cpu.h)
- [cpu/esp32/include/periph_cpu_esp32.h](cpu/esp32/include/periph_cpu_esp32.h)
- [cpu/esp32/include/periph_cpu_esp32c3.h](cpu/esp32/include/periph_cpu_esp32c3.h)
- [cpu/esp32/include/periph_cpu_esp32s2.h](cpu/esp32/include/periph_cpu_esp32s2.h)
- [cpu/esp32/include/periph_cpu_esp32s3.h](cpu/esp32/include/periph_cpu_esp32s3.h)
- [cpu/esp32/include/sdkconfig.h](cpu/esp32/include/sdkconfig.h)
- [cpu/esp32/include/sdkconfig_esp32.h](cpu/esp32/include/sdkconfig_esp32.h)
- [cpu/esp32/include/sdkconfig_esp32c3.h](cpu/esp32/include/sdkconfig_esp32c3.h)
- [cpu/esp32/include/sdkconfig_esp32s2.h](cpu/esp32/include/sdkconfig_esp32s2.h)
- [cpu/esp32/include/sdkconfig_esp32s3.h](cpu/esp32/include/sdkconfig_esp32s3.h)
- [cpu/esp32/irq_arch.c](cpu/esp32/irq_arch.c)
- [cpu/esp32/periph/Kconfig](cpu/esp32/periph/Kconfig)
- [cpu/esp32/periph/adc.c](cpu/esp32/periph/adc.c)
- [cpu/esp32/periph/adc_arch_esp32h2.c](cpu/esp32/periph/adc_arch_esp32h2.c)
- [cpu/esp32/periph/adc_arch_esp32s3.c](cpu/esp32/periph/adc_arch_esp32s3.c)
- [cpu/esp32/periph/can.c](cpu/esp32/periph/can.c)
- [cpu/esp32/periph/dac.c](cpu/esp32/periph/dac.c)
- [cpu/esp32/periph/gpio.c](cpu/esp32/periph/gpio.c)
- [cpu/esp32/periph/gpio_arch_esp32h2.c](cpu/esp32/periph/gpio_arch_esp32h2.c)
- [cpu/esp32/periph/gpio_arch_esp32s3.c](cpu/esp32/periph/gpio_arch_esp32s3.c)
- [cpu/esp32/periph/i2c_hw.c](cpu/esp32/periph/i2c_hw.c)
- [cpu/esp32/periph/pm.c](cpu/esp32/periph/pm.c)
- [cpu/esp32/periph/pwm.c](cpu/esp32/periph/pwm.c)
- [cpu/esp32/periph/rtt.c](cpu/esp32/periph/rtt.c)
- [cpu/esp32/periph/rtt_hw_rtc.c](cpu/esp32/periph/rtt_hw_rtc.c)
- [cpu/esp32/periph/rtt_hw_sys.c](cpu/esp32/periph/rtt_hw_sys.c)
- [cpu/esp32/periph/spi.c](cpu/esp32/periph/spi.c)
- [cpu/esp32/periph/timer.c](cpu/esp32/periph/timer.c)
- [cpu/esp32/periph/uart.c](cpu/esp32/periph/uart.c)
- [cpu/esp32/startup.c](cpu/esp32/startup.c)
- [cpu/esp32/stdatomic.c](cpu/esp32/stdatomic.c)
- [cpu/esp32/syscalls.c](cpu/esp32/syscalls.c)
- [cpu/esp32/usb_reset.c](cpu/esp32/usb_reset.c)
- [cpu/esp8266/include/gpio_arch.h](cpu/esp8266/include/gpio_arch.h)
- [cpu/esp_common/include/gpio_arch_common.h](cpu/esp_common/include/gpio_arch_common.h)
- [cpu/esp_common/periph/i2c_sw.c](cpu/esp_common/periph/i2c_sw.c)
- [cpu/esp_common/periph/uart.c](cpu/esp_common/periph/uart.c)
- [cpu/native/Makefile](cpu/native/Makefile)
- [cpu/native/Makefile.include](cpu/native/Makefile.include)
- [cpu/native/include/c11_atomics_compat_cpu.hpp](cpu/native/include/c11_atomics_compat_cpu.hpp)
- [cpu/native/include/cpu.h](cpu/native/include/cpu.h)
- [cpu/native/include/native_internal.h](cpu/native/include/native_internal.h)
- [cpu/native/include/util/ucontext.h](cpu/native/include/util/ucontext.h)
- [cpu/native/mtd/Makefile](cpu/native/mtd/Makefile)
- [cpu/native/netdev_tap/Makefile](cpu/native/netdev_tap/Makefile)
- [cpu/native/socket_zep/Makefile](cpu/native/socket_zep/Makefile)
- [cpu/native/startup.c](cpu/native/startup.c)
- [cpu/native/syscalls.c](cpu/native/syscalls.c)
- [sys/shell/Makefile](sys/shell/Makefile)

</details>



This document provides an overview of the hardware platforms supported by RIOT OS and how the system abstracts hardware differences through a common interface. For information about specific board configurations, see the relevant board-specific documentation pages.

## Supported Hardware Platforms

RIOT OS supports a diverse range of hardware platforms, from microcontrollers to emulated environments. The architecture is designed to provide consistent APIs across different hardware while still allowing access to platform-specific features.

### CPU Architecture Support

```mermaid
graph TD
    A["RIOT OS CPU Support"] --> B1["ESP32 Family"]
    A --> B2["SAM0 Family"]
    A --> B3["Native CPU"]
    A --> B4["Other CPU Families"]
    
    B1 --> C1["ESP32 (Xtensa LX6)"]
    B1 --> C2["ESP32-S2/S3 (Xtensa LX7)"]
    B1 --> C3["ESP32-C3 (RISC-V)"]
    
    B2 --> D1["SAMD21"]
    B2 --> D2["SAML21"]
    B2 --> D3["SAMR21"]
    
    B3 --> E1["Linux Process"]
    B3 --> E2["macOS Process"]
```

Sources: [cpu/esp32/Makefile.features:1-32](). [cpu/esp32/Kconfig:1-40](). [cpu/sam0_common/Makefile.features:1-52](). [cpu/native/include/cpu.h:1-10]().

### Hardware Abstraction Layer Architecture

The RIOT OS hardware abstraction follows a layered architecture that provides consistent APIs while allowing specific implementations for different hardware platforms:

```mermaid
graph TD
    A["Application Code"] --> B["Hardware Abstraction Layer"]
    
    B --> C1["periph_gpio"]
    B --> C2["periph_uart"]
    B --> C3["periph_spi"]
    B --> C4["periph_i2c"]
    B --> C5["periph_timer"]
    B --> C6["periph_adc/dac"]
    
    C1 --> D1["esp32_gpio_implementation"]
    C1 --> D2["sam0_gpio_implementation"]
    C1 --> D3["native_gpio_implementation"]
    
    C2 --> E1["esp32_uart_implementation"]
    C2 --> E2["sam0_uart_implementation"]
    C2 --> E3["native_uart_implementation"]
    
    D1 --> F1["Physical Hardware"]
    D2 --> F1
    D3 --> F2["Host OS"]
    E1 --> F1
    E2 --> F1
    E3 --> F2
```

Sources: [cpu/esp32/periph/gpio.c:1-50](). [cpu/sam0_common/periph/gpio.c:1-60](). [cpu/sam0_common/include/periph_cpu_common.h:1-50](). [cpu/native/periph/timer.c:1-30]().

## ESP32 Family Support

RIOT OS supports multiple variants of the ESP32 platform with different CPU architectures:

```mermaid
graph TD
    A["cpu/esp32/"] --> B1["ESP32 (Xtensa-LX6)"]
    A --> B2["ESP32-C3 (RISC-V)"]
    A --> B3["ESP32-S2 (Xtensa-LX7)"]
    A --> B4["ESP32-S3 (Xtensa-LX7)"]
    
    B1 --> C1["Peripherals"]
    B2 --> C1
    B3 --> C1
    B4 --> C1
    
    C1 --> D1["gpio_module"]
    C1 --> D2["adc_module"]
    C1 --> D3["i2c_module"]
    C1 --> D4["spi_module"]
    C1 --> D5["uart_module"]
    
    B1 --> E1["Network Interfaces"]
    B2 --> E1
    B3 --> E1
    B4 --> E1
    
    E1 --> F1["wifi_module"]
    E1 --> F2["ble_module"]
    E1 --> F3["ethernet_module"]
```

Sources: [cpu/esp32/Makefile.dep:1-35](). [cpu/esp32/doc.txt:1-100](). [cpu/esp32/Makefile.include:1-100]().

### ESP32 Configuration

The ESP32 family in RIOT OS offers extensive configuration options for various peripherals and features. These configurations can be specified through board definitions or application-specific overrides.

```
# Example of ESP32 configuration options
CONFIG_ESP_CONSOLE_UART_NUM=0    # UART device used for console
FLASH_MODE=dio                   # Flash mode (dio, dout, qio, qout)
FLASH_FREQ=80m                   # Flash frequency (40m, 80m)
FLASH_SIZE=4                     # Flash size in MB
```

Sources: [cpu/esp32/Makefile.include:10-30](). [cpu/esp32/doc.txt:80-150]().

## SAM0 Family Support

The SAM0 family includes Atmel/Microchip ARM Cortex-M0+ microcontrollers, with shared peripheral implementations and specific adaptations for each variant:

```mermaid
graph TD
    A["cpu/sam0_common/"] --> B1["Peripheral APIs"]
    A --> B2["CPU Features"]
    
    B1 --> C1["gpio.c"]
    B1 --> C2["uart.c"]
    B1 --> C3["spi.c"]
    B1 --> C4["i2c.c"]
    B1 --> C5["adc.c"]
    B1 --> C6["timer.c"]
    
    B2 --> D1["DMA Support"]
    B2 --> D2["RTC Support"]
    B2 --> D3["Flash Support"]
    B2 --> D4["USB Support"]
```

Sources: [cpu/sam0_common/periph/uart.c:1-30](). [cpu/sam0_common/periph/gpio.c:1-30](). [cpu/sam0_common/Makefile.features:1-30]().

### Peripheral Driver Implementation

The SAM0 peripheral drivers are structured to provide a unified API while accommodating hardware differences between SAM0 variants:

```
/* Example of GPIO initialization in SAM0 */
int gpio_init(gpio_t pin, gpio_mode_t mode)
{
    PortGroup* port = _port(pin);
    int pin_pos = _pin_pos(pin);
    int pin_mask = _pin_mask(pin);

    /* set pin direction */
    if (mode & 0x2) {
        port->DIRCLR.reg = pin_mask;  // Input mode
    }
    else {
        port->DIRSET.reg = pin_mask;  // Output mode
    }

    /* configure the pin pull-up/pull-down */
    if (mode == GPIO_IN_PU) {
        port->OUTSET.reg = pin_mask;  // Enable pull-up
    }
    else if (mode == GPIO_IN_PD) {
        port->OUTCLR.reg = pin_mask;  // Enable pull-down
    }

    return 0;
}
```

Sources: [cpu/sam0_common/periph/gpio.c:157-193](). [cpu/sam0_common/include/periph_cpu_common.h:67-95]().

## Native CPU Support

The Native CPU implementation allows running RIOT OS as a process on Linux or macOS, which is particularly useful for development and testing without physical hardware:

```mermaid
graph TD
    A["cpu/native/"] --> B1["syscalls.c"]
    A --> B2["startup.c"]
    A --> B3["periph/"]
    
    B3 --> C1["timer.c"]
    B3 --> C2["uart.c"]
    B3 --> C3["gpio.c"]
    
    B1 --> D1["System Call Wrappers"]
    B2 --> D2["Initialization Process"]
    
    D1 --> E1["Host OS System Calls"]
    D2 --> E2["RIOT Kernel"]
```

Sources: [cpu/native/syscalls.c:1-50](). [cpu/native/startup.c:1-50](). [cpu/native/periph/timer.c:1-50]().

### Native CPU Initialization

The Native CPU implementation provides a special initialization process that handles command-line arguments and sets up virtual peripherals:

```
/* Simplified native CPU startup sequence */
__attribute__((constructor)) static void startup(int argc, char **argv, char **envp)
{
    _native_init_syscalls();
    /* Parse command line args */
    /* Initialize virtual peripherals */
    native_cpu_init();
    native_interrupt_init();
    periph_init();
    board_init();
    /* Start RIOT kernel */
    kernel_init();
}
```

Sources: [cpu/native/startup.c:137-175](). [cpu/native/include/native_internal.h:63-81]().

## Peripheral Interfaces

RIOT OS provides a unified API for peripheral access across different platforms, allowing application code to be portable while still accessing hardware-specific features.

### GPIO Interface

```mermaid
graph TD
    A["periph/gpio.h"] --> B1["gpio_init()"]
    A --> B2["gpio_read()"]
    A --> B3["gpio_write()"]
    A --> B4["gpio_set()/clear()"]
    A --> B5["gpio_irq_enable()"]
    
    B1 --> C1["ESP32 Implementation"]
    B1 --> C2["SAM0 Implementation"]
    B1 --> C3["Native Implementation"]
    
    B2 --> C1
    B2 --> C2
    B2 --> C3
    
    C1 --> D1["hardware_gpio_registers"]
    C2 --> D2["port_registers"]
    C3 --> D3["simulated_gpio"]
```

Sources: [cpu/sam0_common/periph/gpio.c:157-193](). [cpu/esp32/include/periph_cpu.h:70-90]().

### UART Interface

```mermaid
graph TD
    A["periph/uart.h"] --> B1["uart_init()"]
    A --> B2["uart_write()"]
    A --> B3["uart_poweron()/off()"]
    
    B1 --> C1["ESP32 Implementation"]
    B1 --> C2["SAM0 Implementation"]
    B1 --> C3["Native Implementation"]
    
    C2 --> D1["sercom_usart_configuration"]
    C3 --> D2["file_descriptors"]
```

Sources: [cpu/sam0_common/periph/uart.c:179-299](). [cpu/native/syscalls.c:165-193]().

## Configuration System

Hardware configurations in RIOT OS are managed through various mechanisms:

### Board and CPU Configuration

```mermaid
graph LR
    A["Application Makefile"] --> B["RIOT Build System"]
    B --> C1["Board Configuration"]
    B --> C2["CPU Configuration"]
    
    C1 --> D1["Board-specific Peripherals"]
    C1 --> D2["Pin Mappings"]
    
    C2 --> E1["CPU-specific Features"]
    C2 --> E2["Peripheral Implementations"]
    
    D1 --> F["Final Binary"]
    D2 --> F
    E1 --> F
    E2 --> F
```

Sources: [cpu/esp32/Makefile.include:1-30](). [cpu/sam0_common/Makefile.features:1-30](). [cpu/native/Makefile.include:1-30]().

### ESP32 Configuration Example

```
# ESP32 specific configurations
FLASH_MODE=dio                 # Flash mode (dio/dout/qio/qout)
FLASH_FREQ=80m                 # Flash frequency (40m/80m/120m)
FLASH_SIZE=4                   # Flash size in MB
CPU_ARCH=xtensa               # Architecture (xtensa/rv32)
FEATURES_PROVIDED=periph_gpio  # Provided features
```

Sources: [cpu/esp32/Makefile.features:1-30](). [cpu/esp32/Makefile.include:12-30]().

## Flashing and Debugging Tools

RIOT OS includes tools for flashing and debugging different hardware platforms:

### ESP32 Toolchain

The ESP32 toolchain includes specialized tools for building, flashing, and debugging ESP32 devices:

```
# ESP32 toolchain components
ESP32_GCC_RELEASE="esp-14.2.0_20241119"
ESP32_OPENOCD_VERSION="v0.12.0-esp32-20241016"
ESP32_QEMU_VERSION="esp-develop-9.0.0-20240606"
```

Sources: [dist/tools/esptools/install.sh:1-30](). [dist/tools/esptools/export.sh:1-30]().

## Conclusion

RIOT OS provides a comprehensive hardware support system with a layered architecture that enables portability across different platforms while still allowing access to platform-specific features. The hardware abstraction layer provides a consistent API for peripheral access, while platform-specific implementations handle the details of interacting with the hardware.

The supported platforms include a wide range of microcontrollers like the ESP32 family and SAM0 family, as well as a Native CPU implementation for development and testing on desktop systems. Each platform has specific features and configurations, but the unified API allows applications to be written in a portable manner.

Sources: [cpu/esp32/doc.txt:80-150](). [cpu/sam0_common/periph_cpu_common.h:30-60](). [cpu/native/include/cpu.h:1-30]().

---

