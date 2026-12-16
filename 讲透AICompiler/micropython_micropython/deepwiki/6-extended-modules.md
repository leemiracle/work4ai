<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 6 Extended Modules · fetched 2026-11-17 -->

# Extended Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extmod/extmod.cmake](extmod/extmod.cmake)
- [extmod/extmod.mk](extmod/extmod.mk)
- [extmod/machine_mem.c](extmod/machine_mem.c)
- [extmod/modmachine.c](extmod/modmachine.c)
- [extmod/modmachine.h](extmod/modmachine.h)
- [ports/esp32/main/CMakeLists.txt](ports/esp32/main/CMakeLists.txt)
- [ports/unix/coverage_backup.c](ports/unix/coverage_backup.c)
- [ports/unix/modmachine.c](ports/unix/modmachine.c)
- [tests/extmod/machine1.py](tests/extmod/machine1.py)
- [tests/extmod/machine_mem_backup.py](tests/extmod/machine_mem_backup.py)
- [tests/extmod/machine_mem_backup.py.exp](tests/extmod/machine_mem_backup.py.exp)

</details>



Extended modules in MicroPython provide optional functionality beyond the core language runtime [extmod/extmod.mk:1-76](). Located primarily in the `extmod/` directory, these modules cover hardware control, networking, Bluetooth communication, filesystems, USB device stacks, and utility libraries. They are designed to be modular and configurable, allowing ports to selectively include only what is needed to fit within target memory constraints.

For build integration details, see [Build System](#5), and for core architecture, see [Core Architecture](#2).

## Architecture and Organization

Extended modules bridge the core VM with hardware ports and external libraries. They are enabled via configuration flags in `mpconfigport.h` and wired into the build via makefile fragments (`extmod/extmod.mk`) and CMake components (`extmod/extmod.cmake`).

```mermaid
graph TD
    subgraph "Extended Modules Big Picture"
        Core["MicroPython Core Runtime"]
        ExtMod["extmod/ (Extended Modules Layer)"]
        Net["Network Stack & lwIP"]
        BT["Bluetooth (NimBLE / BTstack)"]
        Periph["Peripheral Drivers (ADC, SPI, I2C, UART)"]
        VFS["Filesystems & Storage (FAT, littlefs, VFS)"]
        USB["USB Device Support (TinyUSB)"]
        Misc["Graphics & Utils (framebuf, uctypes, select)"]
        
        Core --> ExtMod
        ExtMod --> Net
        ExtMod --> BT
        ExtMod --> Periph
        ExtMod --> VFS
        ExtMod --> USB
        ExtMod --> Misc
    end
```

Sources: [extmod/extmod.mk:4-76](), [extmod/extmod.cmake:6-72]()

---

## 6.1 Network Stack

The network stack provides TCP/IP networking, socket abstractions, TLS encryption, and Wi-Fi/Ethernet interface drivers. It centers around lwIP integration and common network drivers (`CYW43`, `NINA-W10`, `WIZNET5K`) managed through the `network` and `socket` modules.

For deep technical details, configuration options, and driver architecture, see [Network Stack](#6.1).

Sources: [extmod/extmod.mk:32-60](), [extmod/extmod.cmake:27-57]()

---

## 6.2 Bluetooth Support

Bluetooth Low Energy (BLE) functionality is implemented via pluggable backends: Apache Mynewt NimBLE (`extmod/nimble/modbluetooth_nimble.c`) and BTstack (`extmod/btstack/modbluetooth_btstack.c`), exposed uniformly through the `bluetooth` module [extmod/extmod.mk:24](), [extmod/extmod.cmake:9-25]().

For implementation details, GATT server/client examples, and event loops, see [Bluetooth Support](#6.2).

Sources: [extmod/extmod.mk:24](), [extmod/extmod.cmake:9-25]()

---

## 6.3 Peripheral Drivers

Hardware peripheral drivers implement standard interfaces for `machine.ADC`, `machine.SPI`, `machine.I2C`, `machine.UART`, `machine.I2S`, `machine.PWM`, and `machine.WDT` [extmod/extmod.mk:5-21](), [extmod/extmod.cmake:10-24](). Shared low-level driver implementations and bus protocols reside in the top-level `drivers/` directory.

For architecture, pin mapping, and transfer protocols, see [Peripheral Drivers](#6.3).

Sources: [extmod/extmod.mk:5-21](), [extmod/extmod.cmake:10-24]()

---

## 6.4 Filesystems and Storage

MicroPython implements a Virtual Filesystem (VFS) layer (`extmod/vfs.c`) that supports backends such as `littlefs` (`extmod/vfs_lfs.c`), FAT (`extmod/vfs_fat.c`), POSIX (`extmod/vfs_posix.c`), and ROMFS (`extmod/vfs_rom.c`) [extmod/extmod.mk:62-72](), [extmod/extmod.cmake:59-69](). Block devices provide raw sector access for storage media.

For mount mechanics, block device protocols, and flash configuration, see [Filesystems and Storage](#6.4).

Sources: [extmod/extmod.mk:62-72](), [extmod/extmod.cmake:59-69]()

---

## 6.5 USB Device Support

USB device capabilities are driven by TinyUSB integration, providing a shared device stack (`extmod/machine_usb_device.c`) supporting CDC (virtual serial), MSC (mass storage), HID, and NCM networking classes [extmod/extmod.mk:20,59](), [extmod/extmod.cmake:23,56]().

For endpoint configurations, descriptor setups, and class handlers, see [USB Device Support](#6.5).

Sources: [extmod/extmod.mk:20,59](), [extmod/extmod.cmake:23,56]()

---

## 6.6 Graphics and Misc Modules

A variety of utility modules provide lightweight features: `framebuf` (`extmod/modframebuf.c`) for framebuffer graphics, `uctypes` (`extmod/moductypes.c`) for structured binary data parsing, `hashlib`, `re`, `select`, and `json` [extmod/extmod.mk:22-53](), [extmod/extmod.cmake:26-51]().

For API usage and helper module internals, see [Graphics and Misc Modules](#6.6).

Sources: [extmod/extmod.mk:22-53](), [extmod/extmod.cmake:26-51]()

---

