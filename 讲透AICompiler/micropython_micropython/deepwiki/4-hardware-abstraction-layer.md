<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 4 Hardware Abstraction Layer · fetched 2026-11-17 -->

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/index.rst](docs/library/index.rst)
- [docs/library/lcd160cr.rst](docs/library/lcd160cr.rst)
- [docs/library/machine.ADCWiPy.rst](docs/library/machine.ADCWiPy.rst)
- [docs/library/machine.DAC.rst](docs/library/machine.DAC.rst)
- [docs/library/machine.I2CTarget.rst](docs/library/machine.I2CTarget.rst)
- [docs/library/machine.I2S.rst](docs/library/machine.I2S.rst)
- [docs/library/machine.RTC.rst](docs/library/machine.RTC.rst)
- [docs/library/machine.SD.rst](docs/library/machine.SD.rst)
- [docs/library/machine.Timer.rst](docs/library/machine.Timer.rst)
- [docs/library/machine.TimerWiPy.rst](docs/library/machine.TimerWiPy.rst)
- [docs/library/machine.USBDevice.rst](docs/library/machine.USBDevice.rst)
- [docs/library/machine.WDT.rst](docs/library/machine.WDT.rst)
- [docs/library/machine.rst](docs/library/machine.rst)
- [docs/library/wm8960.rst](docs/library/wm8960.rst)
- [docs/library/zephyr.DiskAccess.rst](docs/library/zephyr.DiskAccess.rst)
- [docs/library/zephyr.FlashArea.rst](docs/library/zephyr.FlashArea.rst)
- [docs/pyboard/general.rst](docs/pyboard/general.rst)
- [docs/pyboard/tutorial/leds.rst](docs/pyboard/tutorial/leds.rst)
- [docs/pyboard/tutorial/repl.rst](docs/pyboard/tutorial/repl.rst)
- [docs/renesas-ra/quickref.rst](docs/renesas-ra/quickref.rst)
- [docs/wipy/general.rst](docs/wipy/general.rst)
- [docs/wipy/quickref.rst](docs/wipy/quickref.rst)
- [docs/wipy/tutorial/repl.rst](docs/wipy/tutorial/repl.rst)
- [extmod/extmod.cmake](extmod/extmod.cmake)
- [extmod/extmod.mk](extmod/extmod.mk)
- [extmod/machine_mem.c](extmod/machine_mem.c)
- [extmod/modmachine.c](extmod/modmachine.c)
- [extmod/modmachine.h](extmod/modmachine.h)
- [ports/alif/machine_mem_backup.c](ports/alif/machine_mem_backup.c)
- [ports/esp32/main/CMakeLists.txt](ports/esp32/main/CMakeLists.txt)
- [ports/mimxrt/machine_rtc.c](ports/mimxrt/machine_rtc.c)
- [ports/pic16bit/main.c](ports/pic16bit/main.c)
- [ports/pic16bit/mpconfigport.h](ports/pic16bit/mpconfigport.h)
- [ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json](ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json)
- [ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json](ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json)
- [ports/unix/coverage_backup.c](ports/unix/coverage_backup.c)
- [ports/unix/modmachine.c](ports/unix/modmachine.c)
- [tests/extmod/machine1.py](tests/extmod/machine1.py)
- [tests/extmod/machine_mem_backup.py](tests/extmod/machine_mem_backup.py)
- [tests/extmod/machine_mem_backup.py.exp](tests/extmod/machine_mem_backup.py.exp)
- [tests/extmod/machine_timer.py](tests/extmod/machine_timer.py)

</details>



The Hardware Abstraction Layer (HAL) in MicroPython provides a consistent interface for accessing hardware peripherals across diverse microcontroller platforms. It bridges the gap between the MicroPython core runtime and the specific hardware implementations for each supported port.

For details on the unified hardware control API, see the [Machine Module](#4.1) page. For architecture and peripherals on specific platforms, see the [STM32 Port](#4.2), [ESP32 Port](#4.3), [RP2 Port](#4.4), and [Other Ports](#4.5) pages.

## Architecture Overview

MicroPython abstracts hardware through a layered architecture [extmod/modmachine.c:30-67](). At the top level, user code interacts with high-level Python modules like `machine` [docs/library/machine.rst:1-12]() and `network` [docs/library/index.rst:108](). These modules delegate requests to low-level HAL functions (`mp_hal_*`), which are implemented per-port in `mphalport.c` and `mphalport.h`.

### HAL Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Python API Space"
        MachineModule["modmachine.c\n(machine module)"]
        NetworkModule["modnetwork.c\n(network module)"]
    end
    
    subgraph "HAL Interface Space"
        HALFuncs["mp_hal_* Functions\n(mphalport.h)"]
    end
    
    subgraph "Port Implementation Space"
        STM32Port["ports/stm32/mphalport.c"]
        ESP32Port["ports/esp32/mphalport.c"]
        RP2Port["ports/rp2/mphalport.c"]
    end
    
    MachineModule --> HALFuncs
    NetworkModule --> HALFuncs
    HALFuncs --> STM32Port
    HALFuncs --> ESP32Port
    HALFuncs --> RP2Port
```

Sources:
- [extmod/modmachine.c:30-67]()
- [docs/library/machine.rst:1-12]()
- [docs/library/index.rst:100-112]()

## HAL Components and Peripherals

The HAL standardizes core operations such as GPIO pin control, microsecond/millisecond delays, tick counters, and standard input/output streaming [extmod/extmod.mk:4-21](). Higher-level drivers (such as ADC, SPI, I2C, UART, and timers) are built using shared extmod components [extmod/extmod.mk:4-21]() or port-specific wrappers [extmod/extmod.cmake:10-24]().

### Hardware Peripherals Mapping

```mermaid
graph LR
    subgraph "Extmod Drivers"
        ADC["machine_adc.c"]
        I2C["machine_i2c.c"]
        SPI["machine_spi.c"]
        UART["machine_uart.c"]
        Timer["machine_timer.c"]
    end
    
    subgraph "Port HAL"
        PortHAL["mphalport.c"]
    end
    
    subgraph "Hardware Silicon"
        MCU["Microcontroller Peripherals"]
    end
    
    ADC --> PortHAL
    I2C --> PortHAL
    SPI --> PortHAL
    UART --> PortHAL
    Timer --> PortHAL
    PortHAL --> MCU
```

Sources:
- [extmod/extmod.mk:4-21]()
- [extmod/extmod.cmake:10-24]()

## Port Overview and Child Pages

MicroPython supports a wide range of hardware ports. Each port configures its features via `mpconfigport.h` [ports/esp32/main/CMakeLists.txt:1-11]() and implements board-specific definitions.

- **[Machine Module](#4.1)** — The machine module interface for hardware control across different ports, exposing memory access (`mem8`, `mem16`, `mem32`, `mem_backup`), clocks, and timers [docs/library/machine.rst:1-122]().
- **[STM32 Port](#4.2)** — Comprehensive coverage of the STM32 port including peripherals, bootloader (`mboot`), and hardware abstraction [docs/library/index.rst:134-143]().
- **[ESP32 Port](#4.3)** — ESP32 port implementation including network stack, FreeRTOS integration, and hardware features [docs/library/index.rst:160-170]().
- **[RP2 Port](#4.4)** — Raspberry Pi RP2040/RP2350 port including PIO support, DMA, and unique features [docs/library/index.rst:187-195]().
- **[Other Ports](#4.5)** — Coverage of additional hardware ports including nRF, MIMXRT, SAMD, Alif, Renesas-RA, Zephyr, ESP8266, QEMU, and Unix [docs/library/index.rst:177-205]().

Sources:
- [docs/library/machine.rst:1-122]()
- [docs/library/index.rst:134-205]()
- [ports/esp32/main/CMakeLists.txt:1-11]()

---

