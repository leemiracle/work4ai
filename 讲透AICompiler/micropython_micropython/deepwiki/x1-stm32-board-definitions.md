<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · extra page STM32 Board Definitions · fetched 2026-11-17 -->

# STM32 Board Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drivers/ninaw10/machine_pin_nina.c](drivers/ninaw10/machine_pin_nina.c)
- [ports/esp32/boards/ARDUINO_NANO_ESP32/pins.csv](ports/esp32/boards/ARDUINO_NANO_ESP32/pins.csv)
- [ports/esp32/boards/LILYGO_TTGO_LORA32/manifest.py](ports/esp32/boards/LILYGO_TTGO_LORA32/manifest.py)
- [ports/esp32/boards/LOLIN_S2_PICO/manifest.py](ports/esp32/boards/LOLIN_S2_PICO/manifest.py)
- [ports/esp32/boards/manifest.py](ports/esp32/boards/manifest.py)
- [ports/esp8266/boards/manifest.py](ports/esp8266/boards/manifest.py)
- [ports/esp8266/hspi.h](ports/esp8266/hspi.h)
- [ports/mimxrt/boards/manifest.py](ports/mimxrt/boards/manifest.py)
- [ports/renesas-ra/boards/ARDUINO_PORTENTA_C33/pins.csv](ports/renesas-ra/boards/ARDUINO_PORTENTA_C33/pins.csv)
- [ports/renesas-ra/boards/RA4M1_CLICKER/manifest.py](ports/renesas-ra/boards/RA4M1_CLICKER/manifest.py)
- [ports/renesas-ra/boards/manifest.py](ports/renesas-ra/boards/manifest.py)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/board.json](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/board.json)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/manifest.py](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/manifest.py)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.cmake](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.cmake)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.h](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.h)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/pins.csv](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/pins.csv)
- [ports/rp2/boards/manifest.py](ports/rp2/boards/manifest.py)
- [ports/stm32/README.md](ports/stm32/README.md)
- [ports/stm32/boards/ARDUINO_GIGA/bdev.c](ports/stm32/boards/ARDUINO_GIGA/bdev.c)
- [ports/stm32/boards/ARDUINO_GIGA/board.json](ports/stm32/boards/ARDUINO_GIGA/board.json)
- [ports/stm32/boards/ARDUINO_GIGA/board_init.c](ports/stm32/boards/ARDUINO_GIGA/board_init.c)
- [ports/stm32/boards/ARDUINO_GIGA/deploy.md](ports/stm32/boards/ARDUINO_GIGA/deploy.md)
- [ports/stm32/boards/ARDUINO_GIGA/manifest.py](ports/stm32/boards/ARDUINO_GIGA/manifest.py)
- [ports/stm32/boards/ARDUINO_GIGA/mbedtls_config_board.h](ports/stm32/boards/ARDUINO_GIGA/mbedtls_config_board.h)
- [ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.h](ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.mk](ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.mk)
- [ports/stm32/boards/ARDUINO_GIGA/pins.csv](ports/stm32/boards/ARDUINO_GIGA/pins.csv)
- [ports/stm32/boards/ARDUINO_GIGA/stm32h747.ld](ports/stm32/boards/ARDUINO_GIGA/stm32h747.ld)
- [ports/stm32/boards/ARDUINO_GIGA/stm32h7xx_hal_conf.h](ports/stm32/boards/ARDUINO_GIGA/stm32h7xx_hal_conf.h)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/bdev.c](ports/stm32/boards/ARDUINO_NICLA_VISION/bdev.c)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/board.json](ports/stm32/boards/ARDUINO_NICLA_VISION/board.json)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/board_init.c](ports/stm32/boards/ARDUINO_NICLA_VISION/board_init.c)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/deploy.md](ports/stm32/boards/ARDUINO_NICLA_VISION/deploy.md)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/manifest.py](ports/stm32/boards/ARDUINO_NICLA_VISION/manifest.py)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/mbedtls_config_board.h](ports/stm32/boards/ARDUINO_NICLA_VISION/mbedtls_config_board.h)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.h](ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.mk](ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.mk)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/pins.csv](ports/stm32/boards/ARDUINO_NICLA_VISION/pins.csv)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h747.ld](ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h747.ld)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h7xx_hal_conf.h](ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h7xx_hal_conf.h)
- [ports/stm32/boards/ARDUINO_OPTA/mpconfigboard.h](ports/stm32/boards/ARDUINO_OPTA/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/bdev.c](ports/stm32/boards/ARDUINO_PORTENTA_H7/bdev.c)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/board.json](ports/stm32/boards/ARDUINO_PORTENTA_H7/board.json)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/deploy.md](ports/stm32/boards/ARDUINO_PORTENTA_H7/deploy.md)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/manifest.py](ports/stm32/boards/ARDUINO_PORTENTA_H7/manifest.py)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/mbedtls_config_board.h](ports/stm32/boards/ARDUINO_PORTENTA_H7/mbedtls_config_board.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h](ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.mk](ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.mk)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/pins.csv](ports/stm32/boards/ARDUINO_PORTENTA_H7/pins.csv)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h747.ld](ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h747.ld)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h7xx_hal_conf.h](ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h7xx_hal_conf.h)
- [ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.h](ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.h)
- [ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.mk](ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.mk)
- [ports/stm32/boards/B_L072Z_LRWAN1/pins.csv](ports/stm32/boards/B_L072Z_LRWAN1/pins.csv)
- [ports/stm32/boards/B_L072Z_LRWAN1/stm32l0xx_hal_conf.h](ports/stm32/boards/B_L072Z_LRWAN1/stm32l0xx_hal_conf.h)
- [ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.h](ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.h)
- [ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.mk](ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.mk)
- [ports/stm32/boards/LEGO_HUB_NO6/appupdate.py](ports/stm32/boards/LEGO_HUB_NO6/appupdate.py)
- [ports/stm32/boards/LEGO_HUB_NO6/bdev.c](ports/stm32/boards/LEGO_HUB_NO6/bdev.c)
- [ports/stm32/boards/LEGO_HUB_NO6/bluetooth_init_cc2564C_1.5.c](ports/stm32/boards/LEGO_HUB_NO6/bluetooth_init_cc2564C_1.5.c)
- [ports/stm32/boards/LEGO_HUB_NO6/board_init.c](ports/stm32/boards/LEGO_HUB_NO6/board_init.c)
- [ports/stm32/boards/LEGO_HUB_NO6/cc2564.c](ports/stm32/boards/LEGO_HUB_NO6/cc2564.c)
- [ports/stm32/boards/LEGO_HUB_NO6/hub_display.c](ports/stm32/boards/LEGO_HUB_NO6/hub_display.c)
- [ports/stm32/boards/LEGO_HUB_NO6/hub_display.h](ports/stm32/boards/LEGO_HUB_NO6/hub_display.h)
- [ports/stm32/boards/LEGO_HUB_NO6/manifest.py](ports/stm32/boards/LEGO_HUB_NO6/manifest.py)
- [ports/stm32/boards/LEGO_HUB_NO6/mboot_memory.ld](ports/stm32/boards/LEGO_HUB_NO6/mboot_memory.ld)
- [ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.h](ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.h)
- [ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.mk](ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.mk)
- [ports/stm32/boards/LEGO_HUB_NO6/pins.csv](ports/stm32/boards/LEGO_HUB_NO6/pins.csv)
- [ports/stm32/boards/LEGO_HUB_NO6/spiflash.c](ports/stm32/boards/LEGO_HUB_NO6/spiflash.c)
- [ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.h](ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.mk](ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.h](ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.mk](ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_G0B1RE/pins.csv](ports/stm32/boards/NUCLEO_G0B1RE/pins.csv)
- [ports/stm32/boards/NUCLEO_G0B1RE/stm32g0xx_hal_conf.h](ports/stm32/boards/NUCLEO_G0B1RE/stm32g0xx_hal_conf.h)
- [ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.h](ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.mk](ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_L073RZ/pins.csv](ports/stm32/boards/NUCLEO_L073RZ/pins.csv)
- [ports/stm32/boards/NUCLEO_L073RZ/stm32l0xx_hal_conf.h](ports/stm32/boards/NUCLEO_L073RZ/stm32l0xx_hal_conf.h)
- [ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.h](ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.mk](ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_L432KC/pins.csv](ports/stm32/boards/NUCLEO_L432KC/pins.csv)
- [ports/stm32/boards/NUCLEO_L432KC/stm32l4xx_hal_conf.h](ports/stm32/boards/NUCLEO_L432KC/stm32l4xx_hal_conf.h)
- [ports/stm32/boards/NUCLEO_WB55/mboot_keys.h](ports/stm32/boards/NUCLEO_WB55/mboot_keys.h)
- [ports/stm32/boards/NUCLEO_WB55/mpconfigboard.h](ports/stm32/boards/NUCLEO_WB55/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_WB55/mpconfigboard.mk](ports/stm32/boards/NUCLEO_WB55/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_WB55/pins.csv](ports/stm32/boards/NUCLEO_WB55/pins.csv)
- [ports/stm32/boards/NUCLEO_WB55/stm32wbxx_hal_conf.h](ports/stm32/boards/NUCLEO_WB55/stm32wbxx_hal_conf.h)
- [ports/stm32/boards/PYBD_SF2/bdev.c](ports/stm32/boards/PYBD_SF2/bdev.c)
- [ports/stm32/boards/PYBD_SF2/board_init.c](ports/stm32/boards/PYBD_SF2/board_init.c)
- [ports/stm32/boards/PYBD_SF2/f722_qspi.ld](ports/stm32/boards/PYBD_SF2/f722_qspi.ld)
- [ports/stm32/boards/PYBD_SF2/manifest.py](ports/stm32/boards/PYBD_SF2/manifest.py)
- [ports/stm32/boards/PYBD_SF2/mpconfigboard.h](ports/stm32/boards/PYBD_SF2/mpconfigboard.h)
- [ports/stm32/boards/PYBD_SF2/mpconfigboard.mk](ports/stm32/boards/PYBD_SF2/mpconfigboard.mk)
- [ports/stm32/boards/PYBD_SF3/mpconfigboard.mk](ports/stm32/boards/PYBD_SF3/mpconfigboard.mk)
- [ports/stm32/boards/PYBD_SF6/board_init.c](ports/stm32/boards/PYBD_SF6/board_init.c)
- [ports/stm32/boards/PYBD_SF6/f767.ld](ports/stm32/boards/PYBD_SF6/f767.ld)
- [ports/stm32/boards/PYBD_SF6/mpconfigboard.h](ports/stm32/boards/PYBD_SF6/mpconfigboard.h)
- [ports/stm32/boards/PYBD_SF6/mpconfigboard.mk](ports/stm32/boards/PYBD_SF6/mpconfigboard.mk)
- [ports/stm32/boards/STM32F769DISC/f769_qspi.ld](ports/stm32/boards/STM32F769DISC/f769_qspi.ld)
- [ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.h](ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.h)
- [ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.mk](ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.mk)
- [ports/stm32/boards/USBDONGLE_WB55/pins.csv](ports/stm32/boards/USBDONGLE_WB55/pins.csv)
- [ports/stm32/boards/USBDONGLE_WB55/stm32wbxx_hal_conf.h](ports/stm32/boards/USBDONGLE_WB55/stm32wbxx_hal_conf.h)
- [ports/stm32/boards/common_basic.ld](ports/stm32/boards/common_basic.ld)
- [ports/stm32/boards/common_bl.ld](ports/stm32/boards/common_bl.ld)
- [ports/stm32/boards/common_blifs.ld](ports/stm32/boards/common_blifs.ld)
- [ports/stm32/boards/common_extratext_data_in_flash.ld](ports/stm32/boards/common_extratext_data_in_flash.ld)
- [ports/stm32/boards/common_ifs.ld](ports/stm32/boards/common_ifs.ld)
- [ports/stm32/boards/manifest.py](ports/stm32/boards/manifest.py)
- [ports/stm32/boards/manifest_pyboard.py](ports/stm32/boards/manifest_pyboard.py)
- [ports/stm32/boards/stm32f0xx_hal_conf_base.h](ports/stm32/boards/stm32f0xx_hal_conf_base.h)
- [ports/stm32/boards/stm32f4xx_hal_conf_base.h](ports/stm32/boards/stm32f4xx_hal_conf_base.h)
- [ports/stm32/boards/stm32f7xx_hal_conf_base.h](ports/stm32/boards/stm32f7xx_hal_conf_base.h)
- [ports/stm32/boards/stm32g0b1_af.csv](ports/stm32/boards/stm32g0b1_af.csv)
- [ports/stm32/boards/stm32g0b1xe.ld](ports/stm32/boards/stm32g0b1xe.ld)
- [ports/stm32/boards/stm32g0xx_hal_conf_base.h](ports/stm32/boards/stm32g0xx_hal_conf_base.h)
- [ports/stm32/boards/stm32g4xx_hal_conf_base.h](ports/stm32/boards/stm32g4xx_hal_conf_base.h)
- [ports/stm32/boards/stm32h573_af.csv](ports/stm32/boards/stm32h573_af.csv)
- [ports/stm32/boards/stm32h573xi.ld](ports/stm32/boards/stm32h573xi.ld)
- [ports/stm32/boards/stm32h5xx_hal_conf_base.h](ports/stm32/boards/stm32h5xx_hal_conf_base.h)
- [ports/stm32/boards/stm32h7xx_hal_conf_base.h](ports/stm32/boards/stm32h7xx_hal_conf_base.h)
- [ports/stm32/boards/stm32l0xx_hal_conf_base.h](ports/stm32/boards/stm32l0xx_hal_conf_base.h)
- [ports/stm32/boards/stm32l1xx_hal_conf_base.h](ports/stm32/boards/stm32l1xx_hal_conf_base.h)
- [ports/stm32/boards/stm32l4xx_hal_conf_base.h](ports/stm32/boards/stm32l4xx_hal_conf_base.h)
- [ports/stm32/boards/stm32u5xx_hal_conf_base.h](ports/stm32/boards/stm32u5xx_hal_conf_base.h)
- [ports/stm32/boards/stm32wb55xg.ld](ports/stm32/boards/stm32wb55xg.ld)
- [ports/stm32/boards/stm32wbxx_hal_conf_base.h](ports/stm32/boards/stm32wbxx_hal_conf_base.h)
- [ports/stm32/mboot/stm32_memory.ld](ports/stm32/mboot/stm32_memory.ld)
- [ports/stm32/ulpi.c](ports/stm32/ulpi.c)
- [ports/stm32/ulpi.h](ports/stm32/ulpi.h)

</details>



The STM32 port in MicroPython supports a wide array of target development boards and custom hardware. To accommodate diverse clock configurations, memory architectures, pinout maps, and peripheral feature sets, each supported board is encapsulated in its own subdirectory under `ports/stm32/boards/`. 

This section covers the core files that constitute an STM32 board definition: `mpconfigboard.h`, `mpconfigboard.mk`, `pins.csv`, board-specific linker scripts (`*.ld`), and hardware abstraction layer (HAL) configurations.

---

## 1. Board Directory Structure

Each board definition resides in a dedicated directory named after the board (e.g., `ARDUINO_PORTENTA_H7`, `PYBD_SF2`, `LEGO_HUB_NO6`). The build system locates these directories when passed the `BOARD=<BOARD_NAME>` argument during compilation.

A typical board directory contains:
*   `mpconfigboard.h`: Preprocessor definitions for board features, clock trees, and peripheral mappings.
*   `mpconfigboard.mk`: Make variables specifying MCU series, build flags, and linker script selection.
*   `pins.csv`: A comma-separated mapping of physical package pins to MicroPython pin objects and alternate functions.
*   Linker script(s) (`*.ld`): Memory layout definitions mapping flash regions, RAM segments, and external memories.
*   Optional source files (`board_init.c`, `manifest.py`): Early startup hooks and frozen package manifests.

```mermaid
graph TD
    sub-dir[""ports/stm32/boards/<BOARD_NAME>/""]
    mp_h[""mpconfigboard.h""] -->|"Defines features & clocks"| build_sys[""MicroPython Build System""]
    mp_mk[""mpconfigboard.mk""] -->|"Sets MCU & linker flags"| build_sys
    pins_csv[""pins.csv""] -->|"Generates pin table"| build_sys
    ld_script[""*.ld""] -->|"Defines memory regions"| linker[""GNU Linker (arm-none-eabi-ld)""]
    
    Sources: [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:1-160](), [ports/stm32/boards/PYBD_SF2/mpconfigboard.h:1-55]()
```

---

## 2. Board Configuration (`mpconfigboard.h` and `mpconfigboard.mk`)

### Compile-Time Options (`mpconfigboard.h`)
The `mpconfigboard.h` header file acts as the primary configuration nexus for the board. It defines hardware capabilities, peripheral defaults, USB attributes, and clock multipliers.

For instance, the Arduino Portenta H7 configures its MCU name, storage options, and PLL clock settings via preprocessor macros:
*   `MICROPY_HW_BOARD_NAME` and `MICROPY_HW_MCU_NAME` identify the target [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:7-8]().
*   Enabling subsystems like USB, RTC, RNG, ADC, and DAC [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:17-21]().
*   Clock tree multipliers (`MICROPY_HW_CLK_PLLM`, `MICROPY_HW_CLK_PLLN`, etc.) configuring internal Phase-Locked Loops [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:60-88]().

Similarly, `PYBD_SF2` configures dual SPI flash chips and peripheral pins [ports/stm32/boards/PYBD_SF2/mpconfigboard.h:75-109]().

### Build Variables (`mpconfigboard.mk`)
The `mpconfigboard.mk` file configures Makefile-level properties, such as the target STM32 series (`MCU_SERIES`), transport protocols, and floating-point unit (FPU) configurations.

Sources: [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:1-160](), [ports/stm32/boards/PYBD_SF2/mpconfigboard.h:1-163]()

---

## 3. Pin Definitions (`pins.csv`)

The `pins.csv` file defines the hardware pin mapping exposed to the Python environment via the `machine.Pin` class. Each row maps a physical pin name to its corresponding port, pin number, alternate functions, and channel capabilities (such as ADC or DAC).

When building the port, MicroPython's build scripts parse `pins.csv` to automatically generate C structures defining `pyb_pin_obj_t` instances and associated alternate function mappings.

Sources: [ports/stm32/boards/ARDUINO_PORTENTA_H7/pins.csv](), [ports/stm32/boards/ARDUINO_NICLA_VISION/pins.csv]()

---

## 4. Linker Scripts (`*.ld`)

Linker scripts define the memory map of the target MCU, directing the GNU linker on how to allocate sections (`.text`, `.data`, `.bss`, `.isr_vector`) across internal Flash, internal SRAM, and external memory spaces (such as QSPI or external SDRAM).

For example, the `PYBD_SF2` QSPI linker script (`f722_qspi.ld`) divides memory into internal application flash, external QSPI flash, QSPI ROMFS, and RAM [ports/stm32/boards/PYBD_SF2/f722_qspi.ld:19-26]():

```c
MEMORY
{
    FLASH (rx)      : ORIGIN = 0x08000000, LENGTH = 512K
    FLASH_APP (rx)  : ORIGIN = 0x08008000, LENGTH = 480K    /* sectors 2-7 */
    FLASH_EXT (rx)  : ORIGIN = 0x90000000, LENGTH = 1024K   /* external QSPI */
    FLASH_ROMFS (rx): ORIGIN = 0x90100000, LENGTH = 1024K   /* external QSPI */
    RAM (rwx)       : ORIGIN = 0x20000000, LENGTH = 256K    /* DTCM+SRAM1+SRAM2 */
}
```

Specialised output sections can be targeted to external Flash via the script [ports/stm32/boards/PYBD_SF2/f722_qspi.ld:48-63]():
```ld
SECTIONS
{
    .text_ext :
    {
        . = ALIGN(4);
        *py/asmthumb.o(.text* .rodata*)
        *lib/mbedtls/*(.text* .rodata*)
        . = ALIGN(4);
    } >FLASH_EXT
}
```

```mermaid
graph TD
    sub-id[""f722_qspi.ld Memory Regions""]
    vector["".isr_vector & .text""] -->|"Placed in"| flash_app[""FLASH_APP (0x08008000)""]
    emitters[""asmthumb.o / mbedtls""] -->|"Placed in"| flash_ext[""FLASH_EXT (0x90000000)""]
    romfs[""Filesystem Data""] -->|"Placed in"| flash_romfs[""FLASH_ROMFS (0x90100000)""]
    variables["".data, .bss, .heap, .stack""] -->|"Placed in"| ram[""RAM (0x20000000)""]

    Sources: [ports/stm32/boards/PYBD_SF2/f722_qspi.ld:1-65]()
```

---

## 5. Hardware Abstraction Layer (HAL) Configurations

STM32 boards rely on ST's Hardware Abstraction Layer (HAL). MicroPython provides baseline configuration headers per MCU series (e.g., `stm32h7xx_hal_conf_base.h`) which enable specific HAL modules (ADC, DAC, DMA, GPIO, RCC, SPI, UART) and define timeout and oscillator defaults.

For instance, `stm32h7xx_hal_conf_base.h` explicitly enables required peripheral modules and sets up internal oscillator values [ports/stm32/boards/stm32h7xx_hal_conf_base.h:29-59]():

```c
#define HAL_ADC_MODULE_ENABLED
#define HAL_CORTEX_MODULE_ENABLED
#define HAL_DMA_MODULE_ENABLED
#define HAL_GPIO_MODULE_ENABLED
#define HAL_SPI_MODULE_ENABLED
#define HAL_UART_MODULE_ENABLED

#define CSI_VALUE (4000000)
#define HSI_VALUE (64000000)
```

Board definitions can override or extend these configurations to fine-tune interrupt priorities, ticker configurations, and low-power behavior.

Sources: [ports/stm32/boards/stm32h7xx_hal_conf_base.h:1-113]()

---

