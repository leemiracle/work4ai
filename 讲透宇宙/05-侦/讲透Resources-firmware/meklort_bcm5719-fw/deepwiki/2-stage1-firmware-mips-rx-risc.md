<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 2 Stage1 Firmware (MIPS RX RISC) · fetched 2026-11-16 -->

# Stage1 Firmware (MIPS RX RISC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stage1/CMakeLists.txt](stage1/CMakeLists.txt)
- [stage1/crt.s](stage1/crt.s)
- [stage1/init_hw.c](stage1/init_hw.c)
- [stage1/main.c](stage1/main.c)
- [stage1/stage1.h](stage1/stage1.h)

</details>



## Purpose and Scope

The Stage1 firmware executes on the MIPS Receive RISC (RX RISC) processor within the Broadcom BCM5719 Ethernet controller [stage1/main.c:1-7]. As the initial bootcode stage, its primary responsibility is performing early hardware bring-up, initializing the shared memory (`SHM`) interface with the host and APE, loading NVRAM configuration parameters, and responding to PCI Vital Product Data (`VPD`) requests [stage1/main.c:79-135, stage1/init_hw.c:180-183]. 

This is a parent page providing a high-level overview of the MIPS-side execution flow. For in-depth technical details, refer to the child pages:
- [Stage1 Boot and Hardware Initialization](#2.1)
- [VPD Handling and NVM Configuration](#2.2)

---

## High-Level Execution Flow

The Stage1 firmware starts execution via the startup assembly routine defined in `crt.s`, which sets up the stack pointer and branches into the C entry point (`main`) [stage1/crt.s:45-62]. During execution, status codes are periodically written to register fields to aid in debugging and boot progress tracking [stage1/main.c:74-77].

```mermaid
graph TD
    A["__start (crt.s)"] --> B["_main stack setup (crt.s)"]
    B --> C["main() (main.c)"]
    C --> D["early_init_hw() (init_hw.c)"]
    C --> E["init_once() (main.c)"]
    C --> F["find_vpd() (main.c)"]
    C --> G["Main Loop / handle_vpd() (main.c)"]

    sub:Sources["Sources: stage1/crt.s:45-64, stage1/main.c:79-195, stage1/init_hw.c:169-183"]
    style sub:Sources fill:none,stroke:none
```
Sources: `stage1/crt.s:45-64`, `stage1/main.c:79-195`, `stage1/init_hw.c:169-183`

---

## Child Pages Overview

### 2.1 Stage1 Boot and Hardware Initialization
The initialization pipeline handles low-level processor bring-up, BSS zeroing, stack allocation, and device configuration. 
- **Entry Point**: `__start` in `crt.s` initializes the stack pointer `_sp` to `_estack` and jumps to `main` [stage1/crt.s:60-62].
- **BSS Zeroing**: `zero_bss` clears uninitialized data sections between `_fbss` and `_ebss` [stage1/init_hw.c:169-178].
- **Hardware Init**: `early_init_hw` and subsequent hardware configuration steps configure core peripherals and report progress via `reportStatus` [stage1/main.c:74-77, stage1/init_hw.c:180-183].
- **Linker Configuration**: Built using `stage1.ld` and compiled via CMake target helpers [stage1/CMakeLists.txt:49-74].

For full details, see [Stage1 Boot and Hardware Initialization](#2.1).

Sources: `stage1/crt.s:45-64`, `stage1/init_hw.c:169-183`, `stage1/CMakeLists.txt:46-74`, `stage1/stage1.h:64-74`

---

### 2.2 VPD Handling and NVM Configuration
Stage1 is responsible for discovering, validating, and serving Vital Product Data (VPD) and applying NVRAM configurations to device registers.
- **VPD Discovery**: `find_vpd` scans the NVRAM directory structure for extended VPD code entries, validates CRCs, and caches valid pointers [stage1/main.c:137-171].
- **VPD Request Handling**: `handle_vpd` monitors `DEVICE.RxCpuEvent.bits.VPDAttention` and responds to host VPD read requests using the cached data buffer [stage1/main.c:121-135].

For full details, see [VPD Handling and NVM Configuration](#2.2).

Sources: `stage1/main.c:121-171`

---

