<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 1 M1N1 Overview · fetched 2026-11-16 -->

# M1N1 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [3rdparty_licenses/LICENSE.BSD-3.dwc3](3rdparty_licenses/LICENSE.BSD-3.dwc3)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [data/bootlogo_128.bin](data/bootlogo_128.bin)
- [data/bootlogo_256.bin](data/bootlogo_256.bin)
- [data/bootlogo_48.bin](data/bootlogo_48.bin)
- [docker-compose.yml](docker-compose.yml)
- [proxyclient/m1n1/toolchain.py](proxyclient/m1n1/toolchain.py)
- [src/kboot.c](src/kboot.c)
- [src/main.c](src/main.c)
- [src/usb_dwc3_regs.h](src/usb_dwc3_regs.h)
- [tests/python/test_proxyclient/test_m1n1/test_toolchain.py](tests/python/test_proxyclient/test_m1n1/test_toolchain.py)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



m1n1 is a bootloader and hardware experimentation playground for Apple Silicon devices. It serves as the primary entry point for alternative operating systems (like Linux) and provides a powerful remote debugging environment. m1n1 operates primarily at EL2 (Exception Level 2), allowing it to function as a hypervisor to trace and intercept hardware accesses by guest operating systems.

## Purpose and Scope

m1n1 provides two primary modes of operation:
1.  **Bootloader Mode**: It initializes hardware, parses Apple Device Trees (ADT), prepares a Flattened Device Tree (FDT) for the kernel, and boots a payload (e.g., Linux or U-Boot) [src/main.c:121-124](), [src/kboot.c:180-213]().
2.  **Proxy Mode**: It implements a binary protocol over UART or USB, allowing a host computer (via Python scripts) to perform MMIO reads/writes, call functions, manage memory, and control the hypervisor [src/main.c:138-139](), [src/proxy.c:34-41]().

Key architectural features:
-   **EL2 Hypervisor**: Capability to run guest VMs with stage-2 translation tables and MMIO tracing [src/hv.c:68-75]().
-   **Hardware Discovery**: Deep integration with the Apple Device Tree (ADT) [src/adt.c:1-20](), [src/main.c:41-70]().
-   **Extensible Proxy**: A dispatcher-based communication system for remote hardware control [src/proxy.c:34-41]().
-   **Graphics Support**: Initial display setup and a Rust-based GPU management subsystem [src/main.c:163-176](), [Makefile:212-218]().

## System Architecture

m1n1's architecture is organized into distinct layers: boot/initialization, hardware abstraction, communication, virtualization, and peripheral support.

### High-Level Component Organization

```mermaid
graph TB
    subgraph Boot["Boot & Initialization Layer"]
        start["_start (start.S)"]
        main["m1n1_main (main.c)"]
        firmware_init["firmware_init (firmware.c)"]
        heapblock_init["heapblock_init (heapblock.c)"]
    end
    
    subgraph HAL["Hardware Abstraction Layer"]
        adt["ADT System (adt.c)"]
        pmgr["Power Manager (pmgr.c)"]
        aic["Interrupt Controller (aic.c)"]
        drivers["Drivers (uart.c, usb.c, display.c, nvme.c)"]
    end
    
    subgraph Comm["Communication & Control"]
        uartproxy_run["uartproxy_run (uartproxy.c)"]
        proxy_process["proxy_process (proxy.c)"]
        iodev["iodev abstraction (iodev.c)"]
    end
    
    subgraph Virt["Virtualization"]
        hv_init["hv_init (hv.c)"]
        hv_start["hv_start (hv.c)"]
        hv_exc["Guest Exceptions (hv_exc.c)"]
        hv_vm["Stage-2 MMU (hv_vm.c)"]
    end
    
    subgraph Memory["Memory Management"]
        mmu_init["mmu_init (memory.c)"]
        malloc["dlmalloc (dlmalloc/malloc.o)"]
        heapblock["heapblock allocator"]
    end
    
    start --> main
    main --> firmware_init
    main --> heapblock_init
    main --> adt
    main --> pmgr
    main --> aic
    main --> mmu_init
    
    main --> uartproxy_run
    uartproxy_run --> proxy_process
    proxy_process --> iodev
    
    proxy_process --> hv_init
    hv_init --> hv_start
    hv_start --> hv_exc
    hv_exc --> hv_vm
    
    heapblock_init --> heapblock
    heapblock --> malloc
    mmu_init --> Memory
```
Sources: [src/main.c:141-209](), [src/proxy.c:34-210](), [src/hv.c:54-106](), [src/hv_vm.c:117-140](), [Makefile:111-180]()

## Core Subsystems

m1n1's functionality is provided by several major subsystems:

| Subsystem | Primary Functions | Key Files | Entry Points |
|-----------|------------------|-----------|--------------|
| **Boot & Init** | Hardware init, payload detection, stage vectoring | `main.c`, `start.S`, `kboot.c` | `m1n1_main()`, `kboot_boot()` |
| **ADT System** | Apple Device Tree parsing and register translation | `adt.c`, `adt.h` | `adt_init()`, `adt_getprop()` |
| **Memory** | Heapblock, dlmalloc, EL2 MMU page tables | `memory.c`, `heapblock.c` | `mmu_init()`, `heapblock_init()` |
| **Proxy** | UART/USB command dispatcher and protocol | `proxy.c`, `uartproxy.c` | `uartproxy_run()`, `proxy_process()` |
| **Hypervisor** | VM management, MMIO hooks, stage-2 translation | `hv.c`, `hv_vm.c`, `hv_exc.c` | `hv_init()`, `hv_start()` |
| **Peripherals** | Display, USB DWC3, NVMe, PCIe, AIC drivers | `display.c`, `usb.c`, `nvme.c` | `pmgr_init()`, `usb_init()` |
| **GPU (AGX)** | Rust-based Apple GPU management | `rust/src/gpu/` | `AGX::new()` (Rust) |
| **Exceptions** | Vector tables for EL2 and Guest (EL1/EL0) | `exception.c`, `hv_exc.c` | `exception_initialize()` |

Sources: [src/main.c:141-209](), [src/proxy.h:8-178](), [Makefile:111-180](), [src/kboot.c:431-450]()

## Boot Flow

### Entry and Initialization Sequence

The boot process begins at `_start` in assembly, which sets up the initial environment and calls `m1n1_main()`. The main function performs a sequential hardware bring-up before deciding the next execution path.

```mermaid
sequenceDiagram
    participant start as "_start (start.S)"
    participant main as "m1n1_main (main.c)"
    participant init as "Hardware Init"
    participant actions as "run_actions (main.c)"
    participant payload as "payload_run (payload.c)"
    participant proxy as "uartproxy_run (uartproxy.c)"
    
    start->>main: Jump to C Entry
    main->>init: firmware_init()
    main->>init: heapblock_init()
    main->>init: mmu_init()
    main->>init: aic_init()
    main->>init: pmgr_init()
    main->>init: display_init()
    main->>init: sep_init()
    
    main->>actions: run_actions()
    actions->>payload: payload_run()
    
    alt Valid Payload (Kernel/U-Boot)
        payload-->>actions: Success
        actions->>main: Vector to next stage
    else No Payload Found
        payload-->>actions: Failure
        actions->>proxy: uartproxy_run(NULL)
        Note over proxy: Enters Proxy Loop
    end
```
Sources: [src/main.c:141-209](), [src/main.c:71-139](), [src/payload.c:142-160]()

### Operational Modes

1.  **Bootloader Mode**: If `payload_run()` detects concatenated images (Kernel, DTB, Initrd), m1n1 prepares the environment and vectors to the payload [src/main.c:121-124]().
2.  **Proxy Mode**: If no payload is found, `uartproxy_run()` starts the interactive communication loop [src/main.c:138-139]().

## Communication System (Proxy)

The proxy subsystem allows remote control of the hardware via a host-side Python client. The device-side dispatcher `proxy_process` handles various `ProxyOp` opcodes [src/proxy.h:8-178]().

### Proxy Architecture

```mermaid
graph LR
    subgraph Host["Host (Python)"]
        Client["M1N1Proxy (proxy.py)"]
        UI["UartInterface (proxy.py)"]
    end
    
    subgraph Device["Device (C)"]
        UP["uartproxy_run (uartproxy.c)"]
        PP["proxy_process (proxy.c)"]
        IO["iodev_handle_events (iodev.c)"]
    end
    
    Client --> UI
    UI <--> IO
    IO --> UP
    UP --> PP
    PP -->|MMIO| HW["Hardware Registers"]
    PP -->|Virt| HV["Hypervisor Core"]
```
Sources: [src/proxy.c:34-41](), [proxyclient/m1n1/proxy.py:113-163](), [src/uartproxy.h:42-43]()

### Command Categories

| Opcode Range | Category | Example Commands |
|--------------|----------|------------------|
| `0x000-0x0FF` | System | `P_NOP`, `P_REBOOT`, `P_CALL`, `P_GET_CHIPID` |
| `0x100-0x1FF` | MMIO | `P_READ64`, `P_WRITE32`, `P_MASK32` |
| `0x500-0x5FF` | SMP | `P_SMP_START_SECONDARIES`, `P_SMP_CALL` |
| `0x700-0x7FF` | kboot | `P_KBOOT_BOOT`, `P_KBOOT_PREPARE_DT` |
| `0xC00-0xCFF` | Hypervisor | `P_HV_INIT`, `P_HV_MAP`, `P_HV_START` |

Sources: [src/proxy.h:8-178](), [src/proxy.c:42-210]()

## Hypervisor Subsystem

m1n1's hypervisor capability is central to its role as a research tool. It uses stage-2 translation to intercept guest hardware access.

### Virtualization Components

-   **Stage-2 MMU**: `hv_pt_init` sets up translation tables for the guest, typically identity-mapping RAM while trapping specific MMIO ranges [src/hv_vm.c:117-140]().
-   **Exception Handling**: `hv_exc_proxy` routes guest exceptions (Sync, IRQ, FIQ) back to the host proxy if they match registered hooks [src/hv_exc.c:112-140]().
-   **Time Stealing**: The hypervisor can "steal" time during host-side processing to keep guest timers consistent [src/hv_exc.c:79-83]().

```mermaid
graph TD
    subgraph Guest["Guest OS (EL1/0)"]
        GuestCode["Guest Instruction"]
        GuestMMIO["MMIO Access"]
    end
    
    subgraph HVC["Hypervisor Core (EL2)"]
        VTable["_hv_vectors_start (hv_asm.S)"]
        DAbort["hv_handle_dabort (hv_vm.c)"]
        ExcProxy["hv_exc_proxy (hv_exc.c)"]
    end
    
    GuestMMIO -->|Data Abort| VTable
    VTable --> DAbort
    DAbort -->|Trace Event| ExcProxy
    ExcProxy -->|UART| Host["Python Host Tracer"]
```
Sources: [src/hv.c:125-130](), [src/hv_vm.c:86-113](), [src/hv_exc.c:45-93]()

## Memory Management

Memory is managed through a hierarchy of allocators:
1.  **Heapblock**: A simple physical bump allocator used during early boot [src/heapblock.c:1-20]().
2.  **dlmalloc**: A standard heap allocator used for complex structures like page tables [src/main.c:151-152]().
3.  **EL2 MMU**: Provides virtual memory for m1n1 itself, including GXF (Guard Extension Framework) support [src/main.c:154-157]().

Sources: [src/heapblock.c:1-20](), [src/memory.c:1-50](), [src/main.c:151-160]()

## Build and Toolchain

m1n1 utilizes a hybrid C and Rust build system. It supports cross-compilation for `aarch64-unknown-none-softfloat` and provides a Docker-based environment for consistent builds [Makefile:1-12](), [Dockerfile:1-17]().

### Build Targets
- `m1n1.macho`: Mach-O binary for installation via `kmutil` on macOS < 12.1 [README.md:47-52]().
- `m1n1.bin`: Raw binary for installation on macOS >= 12.1 [README.md:54-58]().
- `kmutil`: A script-based installer that embeds the `m1n1.bin` [tools/kmutil.sh:1-48]().

Sources: [Makefile:194-200](), [README.md:3-30](), [proxyclient/m1n1/toolchain.py:99-184]()

## Summary Links to Subsystems

-   **[Build System and Development](2)**: Compiling m1n1 and the Rust/C toolchain.
-   **[Boot and Initialization](3)**: Detailed flow from `_start` to kernel boot.
-   **[Memory Management](4)**: Heapblock, dlmalloc, and MMU details.
-   **[Communication System (Proxy)](5)**: The UART/USB protocol and Python client.
-   **[Exception and Interrupt Handling](6)**: EL2 vectors and guest routing.
-   **[Hypervisor Architecture](7)**: Stage-2 translation and MMIO tracing.
-   **[Graphics (AGX) Subsystem](8)**: Framebuffer and GPU management.
-   **[Peripheral Support](9)**: Drivers for USB, NVMe, and coprocessors.
-   **[Utility Systems and Libraries](10)**: String, math, and helper functions.

Sources: [Makefile:1-180](), [src/main.c:1-209](), [src/proxy.h:1-197]()

---

