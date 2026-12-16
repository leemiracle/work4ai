# Page: M1N1 Overview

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

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/installer.yml](.github/workflows/installer.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitmodules](.gitmodules)
- [3rdparty_licenses/LICENSE.BSD-3.dwc3](3rdparty_licenses/LICENSE.BSD-3.dwc3)
- [3rdparty_licenses/LICENSE.OFL-1.1](3rdparty_licenses/LICENSE.OFL-1.1)
- [CODEOWNERS](CODEOWNERS)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [data/bootlogo_128.bin](data/bootlogo_128.bin)
- [data/bootlogo_256.bin](data/bootlogo_256.bin)
- [data/makelogo.sh](data/makelogo.sh)
- [docker-compose.yml](docker-compose.yml)
- [font/README.md](font/README.md)
- [font/SourceCodePro-Bold.ttf](font/SourceCodePro-Bold.ttf)
- [font/font.bin](font/font.bin)
- [font/font_retina.bin](font/font_retina.bin)
- [font/makefont.sh](font/makefont.sh)
- [proxyclient/m1n1/toolchain.py](proxyclient/m1n1/toolchain.py)
- [pytest.ini](pytest.ini)
- [requirements.ini](requirements.ini)
- [requirements.txt](requirements.txt)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/src/chainload.rs](rust/src/chainload.rs)
- [rust/src/dlmalloc.rs](rust/src/dlmalloc.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [src/kboot.c](src/kboot.c)
- [src/main.c](src/main.c)
- [src/usb_dwc3_regs.h](src/usb_dwc3_regs.h)
- [tests/python/.gitkeep](tests/python/.gitkeep)
- [tests/python/test_proxyclient/test_m1n1/test_toolchain.py](tests/python/test_proxyclient/test_m1n1/test_toolchain.py)
- [tools/kmutil.sh](tools/kmutil.sh)
- [version.sh](version.sh)

</details>



## Purpose and Scope

This document describes the build infrastructure for m1n1, including the cross-compilation toolchain setup, build targets, C and Rust integration, configuration system, and development workflow. The build system is primarily driven by a single top-level `Makefile` that handles cross-platform compilation, multiple architectures, and hybrid C/Rust code generation.

For information about the boot entry point and initialization sequence after m1n1 is built, see [Boot Entry Point and Main Flow]().

---

## Toolchain Configuration

The build system automatically detects the host platform and configures the appropriate cross-compilation toolchain for building ARM64 code.

### Platform Detection and Compiler Selection

```mermaid
flowchart TD
    Start["Build Start"]
    DetectOS{"uname == Darwin?"}
    UseBrew["Set USE_CLANG=1<br/>Detect brew toolchain"]
    FindLLVM["TOOLCHAIN = brew --prefix llvm"]
    CheckLLD{"ld.lld in TOOLCHAIN?"}
    SetLLDDir1["LLDDIR = TOOLCHAIN"]
    SetLLDDir2["LLDDIR = brew --prefix lld"]
    DetectArch{"uname -m == aarch64?"}
    SetArchEmpty["ARCH = (empty)"]
    SetArchCross["ARCH = aarch64-linux-gnu-"]
    CheckClang{"USE_CLANG == 1?"}
    SetClang["CC = clang --target=ARCH<br/>LD = ld.lld<br/>OBJCOPY = llvm-objcopy"]
    SetGCC["CC = ARCH-gcc<br/>LD = ARCH-ld<br/>OBJCOPY = ARCH-objcopy"]
    Done["Toolchain Configured"]
    
    Start --> DetectOS
    DetectOS -->|Yes| UseBrew
    DetectOS -->|No| DetectArch
    UseBrew --> FindLLVM
    FindLLVM --> CheckLLD
    CheckLLD -->|Yes| SetLLDDir1
    CheckLLD -->|No| SetLLDDir2
    SetLLDDir1 --> DetectArch
    SetLLDDir2 --> DetectArch
    DetectArch -->|Yes| SetArchEmpty
    DetectArch -->|No| SetArchCross
    SetArchEmpty --> CheckClang
    SetArchCross --> CheckClang
    CheckClang -->|Yes| SetClang
    CheckClang -->|No| SetGCC
    SetClang --> Done
    SetGCC --> Done
```

**Toolchain Detection:**
- [Makefile:3-14]() - macOS (Darwin) detection using `uname` and Homebrew toolchain discovery via `llvm-config`.
- [Makefile:27-31]() - Architecture detection for native ARM64 vs. cross-compilation.
- [Makefile:33-47]() - Compiler and linker tool selection based on `USE_CLANG` variable.

**Key Variables:**
- `TOOLCHAIN` - Base path for compiler binaries (from Homebrew on macOS) [Makefile:13]().
- `LLDDIR` - Separate path for LLD linker if not co-located with LLVM [Makefile:18]().
- `ARCH` - Target architecture prefix for cross-compilation tools [Makefile:30]().
- `USE_CLANG` - Flag to use Clang/LLVM toolchain vs. GCC [Makefile:33]().

Sources: [Makefile:1-50](), [proxyclient/m1n1/toolchain.py:120-162]()

---

## Compilation Flags

The build system uses carefully configured compiler flags to produce freestanding ARM64 code suitable for bare-metal execution.

### Base Compiler Flags

| Flag Category | Flags | Purpose |
|--------------|-------|---------|
| **Optimization** | `-O2` | Balance code size and performance [Makefile:59](). |
| **Warnings** | `-Wall -Wundef -Werror=strict-prototypes` | Strict error checking [Makefile:59-60](). |
| **Code Generation** | `-fno-common -fno-PIE -ffreestanding -fpic` | Position-independent freestanding code [Makefile:59-62](). |
| **Sections** | `-ffunction-sections -fdata-sections` | Enable dead code elimination [Makefile:62](). |
| **Include Paths** | `-nostdinc -isystem` | Custom include paths, no standard library [Makefile:63](). |
| **ARM Specific** | `-mstrict-align -march=armv8.2-a` | ARMv8.2-A with strict alignment [Makefile:64](). |
| **Stack Protection** | `-fno-stack-protector` | Disable stack canaries (no runtime support) [Makefile:64](). |

**Flag Definitions:**
- [Makefile:59-65]() - `BASE_CFLAGS` used for most compilation units.
- [Makefile:67]() - `CFLAGS` adds `-mgeneral-regs-only` to prevent implicit FP register usage in core code.
- [Makefile:88-90]() - `LDFLAGS` for linking position-independent executable with garbage collection.

### Special Compilation Requirements

```mermaid
graph TB
    Sources["Source Files"]
    StdObjects["Standard Objects<br/>OBJECTS list"]
    FPObjects["FP Objects<br/>FP_OBJECTS list"]
    RustLib["Rust Library"]
    
    StdCompile["Compile with CFLAGS<br/>-mgeneral-regs-only"]
    FPCompile["Compile with BASE_CFLAGS<br/>FP registers allowed"]
    RustCompile["cargo build<br/>aarch64-unknown-none-softfloat"]
    
    StdObjFiles["build/*.o"]
    FPObjFiles["build/kboot_gpu.o<br/>build/math/*.o"]
    RustLibFile["build/librust.a"]
    
    Linker["ld / ld.lld"]
    ElfFile["m1n1.elf / m1n1-raw.elf"]
    
    Sources --> StdObjects
    Sources --> FPObjects
    Sources --> RustLib
    
    StdObjects --> StdCompile
    FPObjects --> FPCompile
    RustLib --> RustCompile
    
    StdCompile --> StdObjFiles
    FPCompile --> FPObjFiles
    RustCompile --> RustLibFile
    
    StdObjFiles --> Linker
    FPObjFiles --> Linker
    RustLibFile --> Linker
    
    Linker --> ElfFile
```

**Floating-Point Code Handling:**
- [Makefile:182-187]() - `FP_OBJECTS` defined for GPU code and math library (expf, powf).
- [Makefile:225-230]() - Special compilation rule using `BASE_CFLAGS` instead of `CFLAGS`.
- **Purpose:** GPU initialization code (`kboot_gpu.o`) and math functions require floating-point registers, while exception handlers and most kernel code must avoid them to prevent register corruption without context switching.

Sources: [Makefile:59-67](), [Makefile:182-230]()

---

## Build Targets and Artifacts

### Build Process Flow

```mermaid
flowchart LR
    subgraph "Source Files"
        CSrc["C Sources<br/>src/*.c"]
        AsmSrc["Assembly<br/>src/*.S"]
        RustSrc["Rust Sources<br/>rust/src/**/*.rs"]
        ExtLib["External Libs<br/>libfdt, minilzlib, etc."]
    end
    
    subgraph "Object Files"
        CObj["build/*.o"]
        AsmObj["build/*_asm.o"]
        RustObj["build/librust.a"]
        ExtObj["build/libfdt/*.o<br/>build/minilzlib/*.o"]
    end
    
    subgraph "Linked Binaries"
        ELF["build/m1n1.elf"]
        RawELF["build/m1n1-raw.elf"]
    end
    
    subgraph "Final Artifacts"
        Macho["build/m1n1.macho<br/>(Mach-O format)"]
        Bin["build/m1n1.bin<br/>(Raw binary)"]
    end
    
    CSrc --> CObj
    AsmSrc --> AsmObj
    RustSrc --> RustObj
    ExtLib --> ExtObj
    
    CObj --> ELF
    AsmObj --> ELF
    RustObj --> ELF
    ExtObj --> ELF
    
    CObj --> RawELF
    AsmObj --> RawELF
    RustObj --> RawELF
    ExtObj --> RawELF
    
    ELF --> Macho
    RawELF --> Bin
```

**Primary Build Targets:**

| Target | Format | Purpose | Generation |
|--------|--------|---------|------------|
| `m1n1.macho` | Mach-O | Loaded by Apple Boot ROM (iBoot) [README.md:27]() | [Makefile:249-251]() |
| `m1n1.bin` | Raw Binary | Alternative chainloading/debugging [README.md:54-58]() | [Makefile:254-266]() |
| `m1n1.elf` | ELF | PIE executable with standard linking | [Makefile:241-243]() |
| `m1n1-raw.elf` | ELF | Raw linked executable for binary conversion | [Makefile:245-247]() |

**Object File Categories:**
- [Makefile:111-180]() - `OBJECTS` list: core m1n1 functionality and embedded 3rd party libs.
- [Makefile:182-187]() - `FP_OBJECTS` list: floating-point code.
- [Makefile:92-102]() - External library objects (minilzlib, tinf, dlmalloc, libfdt).
- [Makefile:104-109]() - DCP (Display Controller Processor) firmware interfaces.

Sources: [Makefile:111-180](), [Makefile:241-266]()

---

## Source File Organization

### Source Directory Structure

```mermaid
graph TB
    Root["m1n1 Repository"]
    
    SrcDir["src/<br/>(C source files)"]
    RustDir["rust/<br/>(Rust crate)"]
    DataDir["data/<br/>(Binary assets)"]
    SysIncDir["sysinc/<br/>(System headers)"]
    ExtLib["External Libraries"]
    
    SrcMain["main.c<br/>startup.c<br/>start.S"]
    SrcCore["Core: adt.c, aic.c, uart.c<br/>exception.c, utils.c"]
    SrcDrivers["Drivers: usb.c, nvme.c<br/>pcie.c, display.c"]
    SrcHV["Hypervisor: hv.c, hv_vm.c<br/>hv_exc.c, hv_asm.S"]
    SrcKboot["Boot: kboot.c, kboot_gpu.c<br/>payload.c"]
    SrcDCP["dcp/: DCP subsystem<br/>dpav_ep.c, system_ep.c"]
    SrcMath["math/: FP math library<br/>expf.c, powf.c"]
    
    RustSrcMain["src/lib.rs"]
    RustGPU["src/gpu/<br/>AGX GPU support"]
    RustHW["src/gpu/hw/<br/>Hardware definitions"]
    
    LibFDT["libfdt/<br/>Device tree library"]
    MiniLZ["minilzlib/<br/>LZMA decompression"]
    Tinf["tinf/<br/>DEFLATE decompression"]
    DLMalloc["dlmalloc/<br/>Memory allocator"]
    
    Root --> SrcDir
    Root --> RustDir
    Root --> DataDir
    Root --> SysIncDir
    Root --> ExtLib
    
    SrcDir --> SrcMain
    SrcDir --> SrcCore
    SrcDir --> SrcDrivers
    SrcDir --> SrcHV
    SrcDir --> SrcKboot
    SrcDir --> SrcDCP
    SrcDir --> SrcMath
    
    RustDir --> RustSrcMain
    RustDir --> RustGPU
    RustDir --> RustHW
    
    ExtLib --> LibFDT
    ExtLib --> MiniLZ
    ExtLib --> Tinf
    ExtLib --> DLMalloc
```

**File Categories by Function:**

| Category | Files | Purpose |
|----------|-------|---------|
| **Entry & Init** | `start.S`, `startup.c`, `main.c` | Boot entry and initialization [Makefile:151,168-169](). |
| **Hardware Abstraction** | `adt.c`, `aic.c`, `pmgr.c`, `dart.c` | Device discovery and management [Makefile:112,114,133,158](). |
| **Communication** | `uart.c`, `uartproxy.c`, `proxy.c`, `usb.c` | Host-device communication [Makefile:159,173-175](). |
| **Exception Handling** | `exception.c`, `exception_asm.S` | Exception vectors and handlers [Makefile:139](). |
| **Hypervisor** | `hv.c`, `hv_vm.c`, `hv_exc.c`, `hv_asm.S` | Virtualization support [Makefile:144](). |
| **Boot** | `kboot.c`, `kboot_gpu.c`, `payload.c` | Kernel/payload booting [Makefile:149,156,183](). |
| **Drivers** | `nvme.c`, `pcie.c`, `display.c`, `usb_dwc3.c` | Peripheral drivers [Makefile:137,155,157,175](). |
| **GPU (Rust)** | `rust/src/gpu/*.rs` | AGX GPU management [Makefile:212](). |

Sources: [Makefile:111-180]()

---

## Rust Integration

The build system integrates Rust code primarily for the AGX GPU subsystem and chainloading support, compiling it to a static library linked with the C binary.

### Rust Build Process

```mermaid
flowchart TB
    RustSources["rust/src/*.rs<br/>rust/src/gpu/*.rs<br/>rust/src/gpu/hw/*.rs"]
    CargoToml["rust/Cargo.toml<br/>rust/Cargo.lock"]
    
    CargoBuild["cargo build<br/>--target aarch64-unknown-none-softfloat<br/>--lib --release"]
    
    CheckBuildStd{"BUILDSTD=1?"}
    AddFlag["Add -Z build-std=alloc,core"]
    
    RustcBootstrap["RUSTC_BOOTSTRAP=1<br/>(Enable unstable features)"]
    
    TargetDir["build/aarch64-unknown-none-softfloat/<br/>release/librust.a"]
    
    CopyLib["Copy to build/librust.a"]
    
    LinkWithC["Link with C objects<br/>in ld step"]
    
    RustSources --> CargoBuild
    CargoToml --> CargoBuild
    CargoBuild --> CheckBuildStd
    CheckBuildStd -->|Yes| AddFlag
    CheckBuildStd -->|No| RustcBootstrap
    AddFlag --> RustcBootstrap
    RustcBootstrap --> TargetDir
    TargetDir --> CopyLib
    CopyLib --> LinkWithC
```

**Rust Compilation Configuration:**
- [Makefile:1]() - `RUSTARCH ?= aarch64-unknown-none-softfloat` defines the target triple.
- [Makefile:75]() - `export RUSTC_BOOTSTRAP=1` enables unstable Rust features in a `no_std` environment.
- [Makefile:77-81]() - Optional `-Z build-std` flag to rebuild `alloc` and `core` from source.
- [Makefile:212-217]() - Cargo invocation with target directory and release mode.
- [rust/src/lib.rs:33-35]() - Implements a global allocator using `DLMalloc` for the Rust environment.

**Rust Features:**
- `chainload` feature: Enables GPT and NVMe support in Rust [rust/src/lib.rs:15-23]().
- GPU support: AGX management is primarily implemented in Rust [rust/src/lib.rs:21]().

Sources: [Makefile:1, 75-81, 212-217](), [rust/src/lib.rs:1-54]()

---

## Configuration System

The build system generates configuration headers that embed build-time information and compile-time feature flags into the binary.

### Configuration Header Generation

**Build Tag Generation:**
- [Makefile:271-275]() - `build-tag` target invokes `version.sh` script.
- [src/main.c:35-37]() - Version string embedded in binary with special marker `##m1n1_ver##` and `BUILD_TAG`.

**Configuration Flags:**
- [Makefile:69-72]() - `CFG` variable accumulates feature flags (e.g., `RELEASE`).
- [Makefile:277-281]() - `build-cfg` target generates `#define` statements in `build/build_cfg.h`.
- [src/main.c:3]() - `build_cfg.h` included for conditional compilation.

Sources: [Makefile:69-72, 271-281](), [src/main.c:3, 35-37]()

---

## CI/CD and Docker Support

### CI/CD Pipelines
m1n1 uses GitHub Actions for automated testing and building.
- **build.yml**: Compiles m1n1 with `CHAINLOADING=1` and uploads artifacts [build.yml:3-43]().
- **installer.yml**: Builds a UEFI-only `boot.bin` by concatenating m1n1, device trees, and U-Boot [installer.yml:3-97]().
- **test.yml**: Runs Python-based tests using `pytest` across Ubuntu and macOS [test.yml:1-67]().
- **main.yml**: Performs format checks for both C (`clang-format`) and Rust (`cargo fmt`) [main.yml:3-45]().

### Docker Support
The repository provides a `Dockerfile` and `docker-compose.yml` to ensure a consistent build environment.
- [Dockerfile:1-12]() - Installs `gcc-aarch64-linux-gnu`, `rustup`, and `aarch64-unknown-none-softfloat` target.
- [README.md:31-41]() - Instructions for building using `podman-compose` or `docker-compose`.

Sources: [.github/workflows/build.yml](), [.github/workflows/installer.yml](), [.github/workflows/test.yml](), [Dockerfile](), [docker-compose.yml]()

---

## Testing Infrastructure

The testing infrastructure includes both host-side Python tests and an assembly JIT for on-device testing.

### Host-side Testing
- [test.yml:30-39]() - Python dependencies (`pytest`, `requirements.txt`) are installed in CI.
- [proxyclient/m1n1/asm.py:11-56]() - `BaseAsm` and `ARMAsm` classes allow for assembling ARM64 snippets on the host, compiling them via the toolchain, and extracting binary data for injection into the target.

### Toolchain Abstraction in Python
- [proxyclient/m1n1/toolchain.py:99-184]() - `Toolchain` class replicates the Makefile's logic for finding compilers (GCC or Clang) on the host system to support the Python client's assembly and compilation features.

Sources: [.github/workflows/test.yml](), [proxyclient/m1n1/asm.py](), [proxyclient/m1n1/toolchain.py]()

---

# Page: Boot and Initialization

# Boot and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [m1n1-raw.ld](m1n1-raw.ld)
- [m1n1.conf.example](m1n1.conf.example)
- [m1n1.ld](m1n1.ld)
- [src/dlmalloc/malloc_config.h](src/dlmalloc/malloc_config.h)
- [src/heapblock.c](src/heapblock.c)
- [src/kboot.c](src/kboot.c)
- [src/libfdt/libfdt_env.h](src/libfdt/libfdt_env.h)
- [src/main.c](src/main.c)
- [src/midr.h](src/midr.h)
- [src/mitigations.c](src/mitigations.c)
- [src/mitigations.h](src/mitigations.h)
- [src/smp.c](src/smp.c)
- [src/smp.h](src/smp.h)
- [src/soc.h](src/soc.h)
- [src/start.S](src/start.S)
- [src/startup.c](src/startup.c)
- [sysinc/assert.h](sysinc/assert.h)
- [sysinc/errno.h](sysinc/errno.h)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



The boot and initialization process in m1n1 encompasses all operations from the initial hardware entry point through system setup and the decision-making logic that determines whether to enter proxy mode or execute a payload.

For detailed information on specific topics, see the following child pages:
- **[Boot Entry Point and Main Flow](#3.1)**: Details on the assembly entry, relocation, and the `m1n1_main()` C entry point.
- **[Apple Device Tree (ADT) System](#3.2)**: Explains how m1n1 parses the hardware description provided by iBoot.
- **[Device Tree Configuration (kboot)](#3.3)**: Documentation on how m1n1 prepares the Flattened Device Tree (FDT) for the Linux kernel.
- **[CPU and Hardware Initialization](#3.4)**: Coverage of CPU-specific "chicken bits," errata, and SMP startup.

## Boot Flow Overview

The boot process follows a sequence from firmware handover to either payload execution or the interactive proxy mode.

```mermaid
sequenceDiagram
    participant Boot as "iBoot/Firmware"
    participant Entry as "Assembly Entry (_start)"
    participant StartupC as "C Startup (_start_c)"
    participant Main as "m1n1_main()"
    participant Init as "Initialization"
    participant Actions as "run_actions()"
    participant Next as "Next Stage"
    
    Boot->>Entry: Entry at EL2/EL3
    Entry->>Entry: apply_rela (Relocation)
    Entry->>StartupC: Branch to C
    StartupC->>StartupC: BSS clear, UART init
    StartupC->>Main: Call m1n1_main
    
    Main->>Init: firmware_init()
    Main->>Init: heapblock_init()
    Main->>Init: mmu_init()
    Main->>Init: aic_init()
    Main->>Init: pmgr_init()
    Main->>Init: display_init()
    
    Main->>Actions: run_actions()
    
    alt Payload Found
        Actions->>Next: payload_run()
        Next->>Next: kboot sequence
        Next->>Next: Vector to kernel
    else No Payload
        Actions->>Actions: uartproxy_run()
        Note over Actions: Interactive Proxy Mode
    end
```
Sources: [src/start.S:65-108](), [src/startup.c:162-216](), [src/main.c:142-213]()

## Initialization Phases

The initialization in `m1n1_main` [src/main.c:142-213]() proceeds through several distinct phases:

### Core Initialization
| Function | Purpose | Details |
|----------|---------|---------|
| `firmware_init()` | Detect firmware | Detects firmware environment [src/main.c:150](). |
| `heapblock_init()`| Boot allocator | Sets up `heap_base` for memory management [src/main.c:152](). |
| `mmu_init()` | Virtual Memory | Sets up page tables and enables the MMU [src/main.c:158](). |
| `aic_init()` | Interrupts | Initializes the Apple Interrupt Controller [src/main.c:159](). |

### Hardware Subsystems
| Function | Purpose | Details |
|----------|---------|---------|
| `wdt_disable()` | Watchdog | Prevents resets during debugging [src/main.c:161](). |
| `pmgr_init()` | Power/Clocks | Initializes power domains and clock control [src/main.c:163](). |
| `display_init()`| Display | Setup DCP and display hardware [src/main.c:168](). |
| `sep_init()` | Secure Enclave | Initialize SEP for random number generation [src/main.c:183](). |

Sources: [src/main.c:142-186]()

## Control Flow Decisions

After initialization, `run_actions()` [src/main.c:72-140]() determines the execution path. This logic bridges the high-level boot strategy to specific code entities.

```mermaid
graph TD
    subgraph "Logic Space"
        START["run_actions()"]
        TIMEOUT{"Early Proxy Timeout?"}
        PAYLOAD_CHECK{"Payload Found?"}
    end

    subgraph "Code Entity Space"
        USB_INIT["usb_init()"]
        USB_VUART["usb_iodev_vuart_setup()"]
        P_RUN["payload_run()"]
        UP_RUN["uartproxy_run()"]
    end

    START --> TIMEOUT
    TIMEOUT -- "Yes" --> USB_INIT
    USB_INIT --> USB_VUART
    USB_VUART --> UP_RUN
    
    TIMEOUT -- "No/Timeout" --> PAYLOAD_CHECK
    PAYLOAD_CHECK -- "Yes" --> P_RUN
    PAYLOAD_CHECK -- "No" --> UP_RUN
```
Sources: [src/main.c:72-140](), [src/payload.c:1-20]()

## SMP and Secondary Cores

m1n1 handles multi-core startup by managing secondary CPUs through a spin table mechanism.

| Entity | Role |
|--------|------|
| `smp_start_secondaries()` | Scans ADT `/cpus` and powers on cores [src/smp.c:230-320](). |
| `spin_table` | Communication structure for secondary core tasks [src/smp.c:30-36](). |
| `smp_secondary_entry()` | Loop where secondary cores wait for `target` function pointers [src/smp.c:60-106](). |
| `secondary_stacks` | Per-CPU stacks allocated during SMP bringup [src/smp.c:45-46](). |

Sources: [src/smp.c:60-106](), [src/smp.c:230-320](), [src/smp.h:9-14]()

## Transition to Next Stage

When a payload (like a Linux kernel) is ready to boot, m1n1 prepares the environment and transfers control via the `next_stage` structure [src/main.c:34]().

1.  **FDT Configuration**: `kboot` modifies the Flattened Device Tree, setting properties like `kaslr-seed` and `rng-seed` using data from SEP or ADT [src/kboot.c:108-178]().
2.  **Subsystem Shutdown**: Peripherals are put into a safe state (e.g., `nvme_shutdown()`, `mmu_shutdown()`) [src/main.c:196-205]().
3.  **Vectoring**: The CPU branches to `next_stage.entry` [src/main.c:209-210]().

```mermaid
graph LR
    subgraph "Transition Logic"
        KBOOT["kboot.c"]
        SHUTDOWN["m1n1_main() shutdown sequence"]
        VECTOR["Vector to next stage"]
    end

    subgraph "Target Entities"
        FDT["libfdt/fdt_setprop"]
        MMU_OFF["mmu_shutdown()"]
        ENTRY["next_stage.entry()"]
    end

    KBOOT --> FDT
    SHUTDOWN --> MMU_OFF
    MMU_OFF --> VECTOR
    VECTOR --> ENTRY
```
Sources: [src/main.c:190-213](), [src/kboot.c:108-178](), [src/kboot.c:180-230]()

## Boot Arguments

The `boot_args` structure [src/startup.c:16]() is passed from iBoot and contains critical physical and virtual memory addresses.

*   **`virt_base` / `phys_base`**: Used to calculate offsets for the ADT and other firmware-provided buffers [src/startup.c:74-75]().
*   **`top_of_kernel_data`**: Defines the start of the m1n1 heap [src/heapblock.c:20-28]().
*   **`video`**: Contains framebuffer base address, stride, width, and height [src/startup.c:78-85]().

Sources: [src/startup.c:66-159](), [src/xnuboot.h:1-32]()

---

# Page: Boot Entry Point and Main Flow

# Boot Entry Point and Main Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [m1n1-raw.ld](m1n1-raw.ld)
- [m1n1.ld](m1n1.ld)
- [proxyclient/tools/linux.py](proxyclient/tools/linux.py)
- [src/chainload.c](src/chainload.c)
- [src/chainload.h](src/chainload.h)
- [src/chainload_asm.S](src/chainload_asm.S)
- [src/dlmalloc/malloc_config.h](src/dlmalloc/malloc_config.h)
- [src/heapblock.c](src/heapblock.c)
- [src/kboot.c](src/kboot.c)
- [src/kboot.h](src/kboot.h)
- [src/kboot_t6020_compat.c](src/kboot_t6020_compat.c)
- [src/libfdt/libfdt_env.h](src/libfdt/libfdt_env.h)
- [src/main.c](src/main.c)
- [src/minilzlib/inputbuf.c](src/minilzlib/inputbuf.c)
- [src/minilzlib/minlzlib.h](src/minilzlib/minlzlib.h)
- [src/minilzlib/minlzma.h](src/minilzlib/minlzma.h)
- [src/minilzlib/xzstream.c](src/minilzlib/xzstream.c)
- [src/payload.c](src/payload.c)
- [src/payload.h](src/payload.h)
- [src/start.S](src/start.S)
- [src/tinf/tinf.h](src/tinf/tinf.h)
- [src/tinf/tinfgzip.c](src/tinf/tinfgzip.c)
- [src/tinf/tinflate.c](src/tinf/tinflate.c)
- [src/tinf/tinfzlib.c](src/tinf/tinfzlib.c)
- [sysinc/assert.h](sysinc/assert.h)
- [sysinc/errno.h](sysinc/errno.h)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



## Purpose and Scope

This page documents the boot entry point and main initialization flow of m1n1, starting from the hardware boot sequence through the `m1n1_main()` entry point, hardware initialization, and the decision logic that determines whether to boot a payload or enter proxy mode. This covers the core flow from initial execution to either transferring control to a next-stage bootloader/kernel or entering interactive debugging mode.

For details on specific subsystems initialized during this flow, see:
- Apple Device Tree (ADT) parsing and hardware discovery: [3.2]()
- Kernel boot configuration (kboot): [3.3]()
- CPU-specific initialization and chicken bits: [3.4]()
- Heap and memory allocation: [4.1]()
- Virtual memory setup: [4.2]()
- Proxy mode operation: [5.1]()

---

## Boot Sequence Overview

The m1n1 firmware follows a multi-stage boot process from the hardware boot ROM to the main execution loop.

### Boot Stages Sequence

```mermaid
sequenceDiagram
    participant ROM as "Boot ROM"
    participant Start as "start.S"
    participant Startup as "startup.c"
    participant Main as "main.c:m1n1_main()"
    participant Actions as "main.c:run_actions()"
    participant Next as "Next Stage"
    
    ROM->>Start: "Entry at EL2/EL3"
    Start->>Start: "Setup initial stack"
    Start->>Start: "Apply relocations (apply_rela)"
    Start->>Startup: "Jump to _start_c"
    Startup->>Main: "Call m1n1_main()"
    Main->>Main: "firmware_init()"
    Main->>Main: "heapblock_init()"
    Main->>Main: "Hardware subsystems init"
    Main->>Main: "display_init() & fb_init()"
    Main->>Actions: "run_actions()"
    
    alt Payload Found
        Actions->>Actions: "payload_run()"
        Actions->>Main: "Return 0"
        Main->>Main: "Cleanup subsystems"
        Main->>Next: "Vector to entry point"
    else No Payload
        Actions->>Actions: "usb_init()"
        Actions->>Actions: "uartproxy_run()"
        Note over Actions: "Interactive debugging mode"
    end
```

**Sources:** [src/main.c:141-209](), [src/start.S:65-118](), [src/startup.c:169]()

---

## Entry Point and Early Initialization

### Assembly Entry Point

The boot process begins in assembly code that sets up the minimal execution environment. The build system creates two main entry points via linker scripts:

| Binary Format | Linker Script | Purpose |
|---------------|---------------|---------|
| `m1n1.macho` | `m1n1.ld` | Standard Mach-O format for iBoot chainloading [m1n1.ld:1-4]() |
| `m1n1.bin` | `m1n1-raw.ld` | Raw binary format for direct loading [m1n1-raw.ld:1-7]() |

### Initial Execution Flow (`start.S`)

1. **Stack Setup**: Sets the stack pointer to `_stack_bot` [src/start.S:73-74]().
2. **Relocation**: Calls `apply_rela` to process dynamic relocations for position-independent execution [src/start.S:84-90]().
3. **EL Transition**: If starting in EL3, it initializes exceptions and drops to EL1 via `el3_eret_to_el1` [src/start.S:109-118]().
4. **C Entry**: Calls `_start_c` (defined in `startup.c`) [src/start.S:106]().

**Sources:** [src/start.S:65-118](), [m1n1.ld:180-186](), [m1n1-raw.ld:75-86]()

---

## m1n1_main() Initialization Sequence

The `m1n1_main()` function orchestrates the complete initialization sequence.

### Initialization Phases

```mermaid
graph TD
    Start["m1n1_main() Entry"]
    
    subgraph "Phase 1: Core Infrastructure"
        Version["Print version info<br/>m1n1_version"]
        EL["Check EL<br/>mrs(CurrentEL)"]
        Firmware["firmware_init()"]
        Heap["heapblock_init()"]
    end
    
    subgraph "Phase 2: Platform Features"
        GXF["gxf_init()"]
        MCC["mcc_init()"]
        MMU["mmu_init()"]
        AIC["aic_init()"]
        WDT["wdt_disable()"]
        PMGR["pmgr_init()"]
    end
    
    subgraph "Phase 3: Display Subsystem"
        Display["display_init()"]
        FB["fb_init()"]
        Logo["fb_display_logo()"]
    end
    
    subgraph "Phase 4: Additional Services"
        CPUFreq["cpufreq_fixup()"]
        SEP["sep_init()"]
    end
    
    Complete["Initialization complete"]
    
    Start --> Version
    Version --> EL
    EL --> Firmware
    Firmware --> Heap
    Heap --> GXF
    GXF --> MCC
    MCC --> MMU
    MMU --> AIC
    AIC --> WDT
    WDT --> PMGR
    PMGR --> Display
    Display --> FB
    FB --> Logo
    Logo --> CPUFreq
    CPUFreq --> SEP
    SEP --> Complete
```

**Sources:** [src/main.c:141-184]()

### Conditional Initialization

| Condition | Code Symbol | Purpose |
|-----------|-------------|---------|
| `!BRINGUP` | `mmu_init()`, `aic_init()`, `pmgr_init()` | Core hardware enablement [src/main.c:153-162]() |
| `supports_gxf()` | `gxf_init()` | Guarded Execution Framework [src/main.c:154-155]() |
| `USE_FB` | `display_init()`, `fb_init()` | Visual output support [src/main.c:163-176]() |
| `!is_mac` | `fb_init(true)` | Clear FB on iDevices for aesthetic reasons [src/main.c:169]() |

---

## Device Information Discovery

m1n1 queries the Apple Device Tree (ADT) to identify the hardware platform before making control flow decisions.

### Device Info Query

```mermaid
graph LR
    ADT["adt (Global Pointer)"]
    Model["model property"]
    Target["target-type property"]
    Chosen["/chosen node"]
    BoardID["board-id"]
    ChipID["chip-id"]
    
    ADT -->|"adt_getprop()"| Model
    ADT -->|"adt_getprop()"| Target
    ADT -->|"adt_path_offset()"| Chosen
    Chosen -->|"ADT_GETPROP()"| BoardID
    Chosen -->|"ADT_GETPROP()"| ChipID
    
    Model -->|"strstr('Mac')"| IsMac["is_mac"]
    BoardID --> BoardIDVar["board_id"]
    ChipID --> ChipIDVar["chip_id"]
```

**Sources:** [src/main.c:40-69]()

The `get_device_info()` function extracts identifiers and sets the `is_mac` global variable, which influences framebuffer behavior [src/main.c:53]().

---

## Action Decision Logic

The `run_actions()` function implements the decision tree determining whether to boot a payload or enter proxy mode.

### Decision Flow

1. **Early Proxy Check**: If `EARLY_PROXY_TIMEOUT` is defined and boot policy `lp-sip0 == 127`, it waits for a USB connection to enter proxy mode immediately [src/main.c:76-116]().
2. **Payload Execution**: Calls `payload_run()`. If a valid payload (Kernel, FDT, etc.) is found, it returns to prepare for the next stage [src/main.c:121-124]().
3. **Proxy Fallback**: If no payload is found, it initializes USB and enters `uartproxy_run()` for interactive debugging [src/main.c:125-138]().

**Sources:** [src/main.c:71-139]()

---

## Payload Handling and Chainloading

The `payload_run()` function searches for embedded or appended payloads.

### Supported Payload Types
| Type | Magic | Action |
|------|-------|--------|
| GZIP | `1f 8b` | `decompress_gz()` [src/payload.c:225]() |
| XZ | `fd 37 7a 58 5a 00` | `decompress_xz()` [src/payload.c:227]() |
| FDT | `d0 0d fe ed` | `load_fdt()` [src/payload.c:231]() |
| Kernel | `ARM\x64` | `load_kernel()` [src/payload.c:235]() |
| Variable | `name=value\n` | `check_var()` [src/payload.c:247]() |

### Memory Management for Payloads
Payloads use the `heapblock` allocator. Kernels are specifically aligned to `KERNEL_ALIGN` (2MB) [src/payload.c:23](). If a kernel is not aligned in-place, it is copied to an aligned address [src/payload.c:141-145]().

**Sources:** [src/payload.c:1-250](), [src/heapblock.c:30-44]()

### Chainloading Logic
m1n1 supports chainloading another instance of itself or another bootloader. The `chainload_image` function prepares the memory layout for the next stage, including variables and adjusted `boot_args` [src/chainload.c:22-113]().

1. **Variable Padding**: Appends m1n1 variables to the image [src/chainload.c:30-31]().
2. **SEPFW Alignment**: Copies the Secure Enclave Processor firmware from the ADT memory map [src/chainload.c:37-52]().
3. **Stub Setup**: Copies a `_chainload_stub` that performs the final transition [src/chainload.c:98-101]().
4. **Next Stage Vector**: Configures `next_stage` with the entry point and arguments [src/chainload.c:104-110]().

**Sources:** [src/chainload.c:22-113](), [src/chainload_asm.S:1-25]()

---

## Next Stage Execution

Once a payload is ready, `m1n1_main()` performs a clean shutdown before vectoring.

### Shutdown and Transition

```mermaid
graph TD
    PayloadReady["Payload ready in next_stage"]
    
    subgraph "Shutdown Sequence"
        NVMe["nvme_shutdown()"]
        Exc["exception_shutdown()"]
        USB["usb_iodev_shutdown()"]
        Disp["display_shutdown()"]
        FB["fb_shutdown()"]
        MMU["mmu_shutdown()"]
    end
    
    subgraph "Vectoring"
        Entry["next_stage.entry(...)"]
    end
    
    PayloadReady --> NVMe --> Exc --> USB --> Disp --> FB --> MMU --> Entry
```

**Sources:** [src/main.c:186-209]()

The `next_stage` structure stores the entry point and up to 5 arguments [src/main.c:33](). The transition is performed by calling the entry pointer directly [src/main.c:205-206]().

---

## Build System and Memory Layout

The memory layout is defined by the linker scripts, ensuring space for the stack and BSS.

| Section | Linker Symbol | Size / Detail |
|---------|---------------|---------------|
| Stack (EL1) | `_stack_bot` | `0x20000` [m1n1.ld:6]() |
| Stack (EL3) | `_stack_bot_el3` | `0x8000` [m1n1.ld:7]() |
| Payload Area | `_payload_start` | Up to `64MB` [m1n1.ld:9]() |
| Heap | `heap_base` | Starts at `top_of_kernel_data` [src/heapblock.c:22-24]() |

**Sources:** [m1n1.ld:1-192](), [src/heapblock.c:20-28]()

---

# Page: Apple Device Tree (ADT) System

# Apple Device Tree (ADT) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [proxyclient/experiments/mmio_sweep.py](proxyclient/experiments/mmio_sweep.py)
- [proxyclient/experiments/pcie_enable_devices.py](proxyclient/experiments/pcie_enable_devices.py)
- [proxyclient/m1n1/adt.py](proxyclient/m1n1/adt.py)
- [proxyclient/tools/dump_pmgr.py](proxyclient/tools/dump_pmgr.py)
- [proxyclient/tools/pmgr_adt2dt.py](proxyclient/tools/pmgr_adt2dt.py)
- [rust/src/adt.rs](rust/src/adt.rs)
- [src/adt.c](src/adt.c)
- [src/adt.h](src/adt.h)
- [src/kboot.c](src/kboot.c)
- [src/main.c](src/main.c)
- [src/vsprintf.c](src/vsprintf.c)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



## Purpose and Scope

The Apple Device Tree (ADT) system provides the primary mechanism for hardware discovery and device configuration on Apple Silicon platforms. The ADT is a proprietary tree-structured data format passed from iBoot to m1n1 at boot time, containing detailed information about the system's hardware topology, register addresses, power management parameters, and device capabilities.

This page covers ADT parsing, navigation, property access, and register address translation in both C and Rust. It also details the Python-side representation used for proxy-based debugging and PMGR (Power Management) integration.

## Overview

The ADT is a binary tree structure stored in a contiguous memory region. Unlike the Flattened Device Tree (FDT) format used by Linux, ADT uses a format native to Apple platforms. The global pointer `adt` references the base of this tree [src/adt.h:8-8](), and the implementation provides both Rust and C APIs for accessing it.

Key characteristics:
- Tree of nodes, each containing named properties [rust/src/adt.rs:20-22]().
- Properties store typed data (strings, integers, arrays) [rust/src/adt.rs:30-31]().
- Nodes represent hardware devices, buses, and configuration blocks.
- Register addresses require translation through parent node `ranges` properties [rust/src/adt.rs:214-241]().
- All data is 4-byte aligned [rust/src/adt.rs:17-17]().

Sources: [rust/src/adt.rs:1-125](), [src/adt.h:1-76]()

## Memory Structure

### ADT Memory Layout

```mermaid
graph TB
    subgraph "ADT Memory Blob"
        Root["Root Node Header<br/>(property_count, child_count)"]
        RootProps["Root Properties<br/>(name=&quot;/&quot;, #address-cells, #size-cells, ...)"]
        Child1["Child Node 1 Header"]
        C1Props["Child 1 Properties<br/>(name, compatible, reg, ...)"]
        GrandChild["Grandchild Node Header"]
        GCProps["Grandchild Properties"]
        Child2["Child Node 2 Header"]
        C2Props["Child 2 Properties"]
    end
    
    Root --> RootProps
    RootProps --> Child1
    Child1 --> C1Props
    C1Props --> GrandChild
    GrandChild --> GCProps
    GCProps --> Child2
    Child2 --> C2Props
```

Each node consists of:
1. **ADTNode header** (8 bytes): `property_count` and `child_count` as u32 fields [rust/src/adt.rs:25-28]().
2. **Properties**: Packed array of `ADTProperty` structures [rust/src/adt.rs:21-22]().
3. **Child nodes**: Recursive node structures following properties [rust/src/adt.rs:21-22]().

Each property consists of:
1. **Name** (32 bytes): Null-terminated C string [rust/src/adt.rs:35-35]().
2. **Size** (4 bytes): Length of value data in bytes [rust/src/adt.rs:36-36]().
3. **Value**: Variable-length byte array, padded to 4-byte alignment [rust/src/adt.rs:37-37]().

Sources: [rust/src/adt.rs:17-38](), [src/adt.h:10-19]()

### Core Data Structures

```mermaid
classDiagram
    class ADTNode {
        +u32 property_count
        +u32 child_count
        +root() ADTNode
        +from_path(path) ADTNode
        +from_path_trace(path, breadcrumbs) ADTNode
        +first_child() ADTNode
        +next_sibling() ADTNode
        +subnode_by_name(name) ADTNode
        +named_prop(name) ADTProperty
        +name() str
        +is_compatible(compatible) bool
    }
    
    class ADTProperty {
        +char[32] name
        +u32 size
        +u8[] value
        +str() str
        +u32() u32
        +u64() u64
        +str_iter() Iterator
        +next_property() ADTProperty
        +set(val) Result
        +copy_raw(ptr) Result
    }
    
    class ADTSegmentRanges {
        +u64 phys
        +u64 iova
        +u64 remap
        +u32 size
        +u32 unk
    }
    
    ADTNode "1" --> "*" ADTProperty : contains
    ADTNode "1" --> "*" ADTNode : children
```

Sources: [rust/src/adt.rs:20-38](), [rust/src/adt.rs:72-79](), [src/adt.h:78-84]()

## Navigation API

### Path-Based Access

The ADT supports hierarchical path-based navigation. Paths use forward slashes as delimiters and support partial name matching with the `@` suffix [rust/src/adt.rs:98-100]().

**Key Functions:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `ADTNode::root()` | Get root node | `Result<&'static ADTNode>` |
| `ADTNode::from_path(path)` | Navigate to node by path | `Result<&'static ADTNode>` |
| `ADTNode::from_path_trace(path, breadcrumbs)` | Navigate with parent tracking | `Result<&'static ADTNode>` |
| `subnode_by_name(name)` | Find direct child by name | `Result<&'static ADTNode>` |
| `first_child()` | Get first child node | `Result<&'static ADTNode>` |
| `next_sibling()` | Get next sibling node | `Result<&'static ADTNode>` |

Sources: [rust/src/adt.rs:251-286](), [src/adt.h:44-45]()

### Node Navigation Pattern

```mermaid
graph LR
    subgraph "Path: /arm-io/uart0"
        Root["/"]
        ArmIO["arm-io"]
        Uart0["uart0"]
    end
    
    Root -->|"from_path_trace"| ArmIO
    ArmIO -->|breadcrumbs[0]| Root
    ArmIO -->|"continue path"| Uart0
    Uart0 -->|breadcrumbs[1]| ArmIO
    
    Uart0 -.->|"named_prop(&quot;reg&quot;)"| RegProp["reg property"]
    Uart0 -.->|"named_prop(&quot;compatible&quot;)"| CompatProp["compatible property"]
```

The `from_path_trace()` function is critical for register address translation as it records the path of parent nodes traversed [src/adt.h:46-46]().

Sources: [src/adt.h:46-46]()

## Register Address Translation

### Address Translation Process

The `get_reg_container()` function translates device register addresses through parent address `ranges` properties [rust/src/adt.rs:132-249](). This is necessary because devices specify addresses in their local address space, which must be translated through bus bridges to obtain physical addresses.

```mermaid
graph TB
    subgraph "Address Translation Flow"
        Device["Device Node<br/>(e.g., uart0)"]
        DevReg["reg property<br/>child_addr, size"]
        Parent1["Parent Node<br/>(e.g., arm-io)"]
        Ranges1["ranges property<br/>child_addr, parent_addr, size"]
        Parent2["Parent Node<br/>(e.g., soc)"]
        Ranges2["ranges property"]
        Root["Root Node"]
        
        Device -->|"1. Read reg"| DevReg
        DevReg -->|"addr = 0x35400000<br/>size = 0x4000"| Parent1
        Parent1 -->|"2. Apply ranges"| Ranges1
        Ranges1 -->|"translate addr"| Parent2
        Parent2 -->|"3. Apply ranges"| Ranges2
        Ranges2 -->|"final physical addr"| Root
    end
```

Sources: [rust/src/adt.rs:132-245](), [src/adt.h:61-61]()

### Translation Algorithm

The `get_reg_container()` implementation:
1. **Determine field widths**: Read `#address-cells` and `#size-cells` from the parent node [rust/src/adt.rs:164-167]().
2. **Extract register container**: Read the `reg` property at index `i` [rust/src/adt.rs:172-182]().
3. **Walk up the tree**: Iterate through parent nodes stored in the `nodes` array (breadcrumbs) [rust/src/adt.rs:203-246]().
4. **Apply ranges**: For each parent, search its `ranges` property for a match where `addr >= child_addr` and `(addr + size) <= (child_addr + child_size)` [rust/src/adt.rs:229-241]().
5. **Update address**: `addr = addr - child_addr + parent_addr` [rust/src/adt.rs:238-238]().

Sources: [rust/src/adt.rs:132-249]()

## Python ADT Client

The Python client provides a high-level interface for inspecting the ADT via the proxy protocol. It uses the `construct` library to parse the ADT structure [proxyclient/m1n1/adt.py:10-21]().

### ADT Parsing in Python

The Python side defines specific structures for complex Apple properties, particularly for the Power Manager (PMGR):

| Structure | ADT Property | Purpose |
|-----------|--------------|---------|
| `PMGRDevices` | `devices` | Power state indices, flags, and parent IDs [proxyclient/m1n1/adt.py:84-112]() |
| `PMGRPSRegs` | `ps-regs` | Power state register offsets and masks [proxyclient/m1n1/adt.py:53-57]() |
| `PMGRClocks` | `clocks` | Clock management definitions [proxyclient/m1n1/adt.py:114-121]() |
| `DAPFT8110` | `dapf` | Device Address Filter parameters [proxyclient/m1n1/adt.py:217-228]() |

Sources: [proxyclient/m1n1/adt.py:10-257]()

### PMGR Integration

The ADT is the source of truth for the PMGR driver. Tools like `dump_pmgr.py` use the ADT to map device IDs to register addresses and power domains:

```mermaid
graph TD
    subgraph "Python PMGR Mapping"
        ADT_PMGR["ADT: /arm-io/pmgr"]
        Devices["devices property"]
        PSRegs["ps-regs property"]
        
        ADT_PMGR --> Devices
        ADT_PMGR --> PSRegs
        
        Devices -->|"pmgr_dev_get_addr"| PS_Addr["PS Register Address"]
        PSRegs -->|"lookup psidx"| PS_Addr
    end
```

Sources: [proxyclient/tools/dump_pmgr.py:12-25](), [proxyclient/tools/pmgr_adt2dt.py:39-50]()

## Integration with Boot Systems

### kboot and FDT Generation
The `kboot` subsystem uses the ADT to populate the Flattened Device Tree (FDT) passed to the Linux kernel. It specifically pulls entropy from the ADT `random-seed` property to initialize the kernel's KASLR and RNG seeds [src/kboot.c:129-178](). It also checks for notch occlusion information in the `/product` node [src/kboot.c:74-87]().

### Hardware Initialization
`m1n1_main` uses the ADT early in the boot process via `get_device_info()` to identify the device model, target-type, board-id, and chip-id [src/main.c:41-70](). This information is crucial for selecting the correct "chicken bits" (CPU errata workarounds) and initializing power management [src/main.c:150-163]().

Sources: [src/kboot.c:129-178](), [src/main.c:41-70](), [src/main.c:150-163]()

---

# Page: Device Tree Configuration (kboot)

# Device Tree Configuration (kboot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [proxyclient/tools/linux.py](proxyclient/tools/linux.py)
- [src/firmware.c](src/firmware.c)
- [src/firmware.h](src/firmware.h)
- [src/isp.c](src/isp.c)
- [src/isp.h](src/isp.h)
- [src/kboot.c](src/kboot.c)
- [src/kboot.h](src/kboot.h)
- [src/kboot_atc.c](src/kboot_atc.c)
- [src/kboot_atc.h](src/kboot_atc.h)
- [src/kboot_gpu.c](src/kboot_gpu.c)
- [src/kboot_t6020_compat.c](src/kboot_t6020_compat.c)
- [src/main.c](src/main.c)
- [src/payload.c](src/payload.c)
- [src/payload.h](src/payload.h)
- [src/tunables.c](src/tunables.c)
- [src/tunables.h](src/tunables.h)
- [src/tunables_static.c](src/tunables_static.c)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



## Purpose and Scope

This page documents kboot's role in configuring the Flattened Device Tree (FDT) for the Linux kernel. Kboot reads hardware information from the Apple Device Tree (ADT), performs hardware-specific calculations, and modifies the FDT to accurately describe the system configuration to the kernel.

For information about the initial boot flow and entry into kboot, see [Boot Entry Point and Main Flow](3.1). For details about ADT parsing and navigation, see [Apple Device Tree (ADT) System](3.2). For GPU-specific details beyond device tree configuration, see [Graphics (AGX) Subsystem](8).

## Overview

Kboot acts as a translation and configuration layer between Apple's hardware description format (ADT) and the Linux-standard Flattened Device Tree (FDT). It modifies an input device tree blob by:

1. Reading hardware configuration from the ADT [src/kboot.c:2440-2592]()
2. Performing platform-specific calculations (e.g., GPU power states, CPU topology) [src/kboot_gpu.c:493-787]()
3. Updating FDT properties to reflect actual hardware capabilities [src/kboot.c:1-2592]()
4. Reserving memory regions for firmware, framebuffer, and other special uses [src/kboot.c:320-422]()

The configured FDT is then passed to the kernel via the boot protocol.

### Kboot System Data Flow

```mermaid
graph TB
    ADT["Apple Device Tree (ADT)<br/>Hardware Description"]
    InputDT["Input Device Tree Blob<br/>Template FDT"]
    KBoot["kboot_boot()<br/>FDT Configuration"]
    OutputDT["Configured FDT<br/>Kernel-ready"]
    Kernel["Linux Kernel<br/>Boot Entry"]
    
    ADT -->|"Read hardware info"| KBoot
    InputDT -->|"Modify in place"| KBoot
    KBoot -->|"Updated FDT"| OutputDT
    OutputDT --> Kernel
    
    subgraph "Configuration Steps"
        Memory["dt_set_memory()<br/>Memory Layout"]
        CPUs["dt_set_cpus()<br/>CPU Topology"]
        Chosen["dt_set_chosen()<br/>Boot Parameters"]
        GPU["dt_set_gpu()<br/>GPU Configuration"]
        Peripherals["Peripheral Config<br/>WiFi, BT, Serial"]
    end
    
    KBoot --> Memory
    KBoot --> CPUs
    KBoot --> Chosen
    KBoot --> GPU
    KBoot --> Peripherals
```

**Sources:** [src/kboot.c:1-2592](), [src/kboot_gpu.c:493-787](), [src/kboot.c:2440-2592]()

## Core Data Structures

### Global State

The kboot system maintains several global variables for device tree configuration:

| Variable | Type | Purpose |
|----------|------|---------|
| `dt` | `void *` | Pointer to the device tree blob being modified [src/kboot.c:43]() |
| `dt_bufsize` | `int` | Size of allocated device tree buffer [src/kboot.c:44]() |
| `initrd_start` | `void *` | Pointer to initial ramdisk in memory [src/kboot.c:45]() |
| `initrd_size` | `size_t` | Size of initial ramdisk [src/kboot.c:46]() |
| `chosen_params` | `char *[MAX_CHOSEN_PARAMS][2]` | Key-value pairs for `/chosen` node [src/kboot.c:47]() |
| `uboot_config` | `char *[MAX_UBOOT_CONFIGS][2]` | Config for U-Boot when chainloading [src/kboot.c:48]() |

**Sources:** [src/kboot.c:42-49]()

### Memory Layout Logic

```mermaid
graph LR
    subgraph "Memory Layout Configuration"
        ADT_DRAM["ADT /chosen<br/>dram-base<br/>dram-size"]
        BootArgs["cur_boot_args<br/>phys_base<br/>mem_size"]
        ResvMem["FDT /reserved-memory<br/>Excluded Regions"]
        FDT_Mem["FDT /memory<br/>reg property"]
    end
    
    ADT_DRAM -->|"Total DRAM"| FDT_Mem
    BootArgs -->|"Usable range"| FDT_Mem
    ResvMem -->|"Additional regions"| FDT_Mem
```

**Sources:** [src/kboot.c:320-422]()

## Device Tree Modification Workflow

### Main Configuration Flow

The device tree configuration follows a specific order to ensure dependencies are resolved correctly:

```mermaid
sequenceDiagram
    participant KB as kboot_boot()
    participant DT as Device Tree
    participant ADT as Apple DT
    participant HW as Hardware
    
    KB->>DT: fdt_open_into(expand buffer)
    KB->>DT: dt_set_chosen()
    Note over KB,DT: Boot parameters, firmware versions
    KB->>ADT: Read dram-base, dram-size
    KB->>DT: dt_set_memory()
    Note over KB,DT: Configure memory regions
    KB->>HW: smp_is_alive() for each CPU
    KB->>DT: dt_set_cpus()
    Note over KB,DT: Prune dead CPUs, set release addresses
    KB->>ADT: Read MAC addresses, calibration
    KB->>DT: dt_set_mac_addresses()
    KB->>DT: dt_set_wifi(), dt_set_bluetooth()
    KB->>HW: Power on GPU, read fuses
    KB->>DT: dt_set_gpu()
    Note over KB,DT: GPU OPPs, power, memory regions
    KB->>DT: fdt_pack(finalize)
```

**Sources:** [src/kboot.c:2440-2592]()

## Memory Configuration

### Memory Region Setup

The `dt_set_memory()` function configures the `/memory` node with usable RAM regions:

1. **Base Configuration**: Reads DRAM base and size from ADT `/chosen` node [src/kboot.c:328-330]().
2. **Usable Range**: Uses `cur_boot_args.phys_base` and `mem_size` to define kernel-accessible memory [src/kboot.c:343-344]().
3. **Reserved Memory Integration**: Scans `/reserved-memory` nodes for regions without `no-map` property and includes them in the memory map [src/kboot.c:355-400]().

**Sources:** [src/kboot.c:320-422]()

### Framebuffer Configuration

The `dt_set_fb()` function configures the framebuffer for the kernel console, including notch handling for devices with display cutouts via `get_notchless_fb()` [src/kboot.c:69-106]():

| Property | Source | Description |
|----------|--------|-------------|
| `reg` | `cur_boot_args.video.base` + notch offset | Physical address and size [src/kboot.c:197]() |
| `width` | `cur_boot_args.video.width` | Horizontal resolution [src/kboot.c:208]() |
| `height` | Adjusted for notch | Vertical resolution (may be reduced) [src/kboot.c:211]() |
| `stride` | `cur_boot_args.video.stride` | Bytes per scanline [src/kboot.c:214]() |
| `format` | Based on `video.depth` | Pixel format (x8r8g8b8, x2r10g10b10, r5g6b5) [src/kboot.c:217-230]() |

**Sources:** [src/kboot.c:69-106](), [src/kboot.c:180-252]()

## CPU Topology Configuration

### CPU Pruning and Configuration

The `dt_set_cpus()` function performs several critical tasks:

1. **CPU Liveness Check**: Removes CPU nodes for cores that failed to come online using `smp_is_alive()` [src/kboot.c:535-545]().
2. **MPIDR Validation**: Verifies CPU identifiers match between DT and hardware [src/kboot.c:562-570]().
3. **Release Address Setup**: Configures `cpu-release-addr` for spin-table startup [src/kboot.c:577-585]().
4. **AIC Affinity Pruning**: Updates interrupt controller affinity lists via `dt_prune_aic_affinities()` [src/kboot.c:646-678]().
5. **CPU Map Cleanup**: Removes entries for pruned CPUs from topology map [src/kboot.c:680-721]().

**Sources:** [src/kboot.c:511-722]()

## Peripheral Configuration

### Device Calibration and Configuration

Kboot configures various peripherals by copying calibration data and configuration from ADT to FDT:

| Device | Function | ADT Properties | FDT Properties |
|--------|----------|----------------|----------------|
| **WiFi** | `dt_set_wifi()` | `wifi-antenna-sku-info`, `wifi-calibration-msf` | `apple,antenna-sku`, `brcm,cal-blob` [src/kboot.c:835-858]() |
| **Bluetooth** | `dt_set_bluetooth()` | `bluetooth-taurus-calibration-bf` | `brcm,taurus-bf-cal-blob` [src/kboot.c:860-888]() |
| **Touchbar** | `dt_set_multitouch()` | `multi-touch-calibration` | `apple,z2-cal-blob` [src/kboot.c:912-925]() |
| **Keyboard** | `dt_set_ipd()` | `kblang-calibration` | `apple,keyboard-layout-id` [src/kboot.c:938-962]() |
| **NVRAM** | `dt_set_nvram()` | SPI NOR partition info | `reg`, `status` [src/kboot.c:785-833]() |

**Sources:** [src/kboot.c:748-962]()

### MAC Address Configuration

The `dt_set_mac_addresses()` function maps ADT properties to FDT aliases to ensure networking hardware is correctly initialized with persistent addresses [src/kboot.c:724-783]().

**Sources:** [src/kboot.c:724-783]()

## GPU Configuration

### GPU Power and Performance States

The GPU configuration is handled in `src/kboot_gpu.c`. The `dt_set_gpu()` function performs:

1. **Power State Calculation**: Computes max power for each performance state [src/kboot_gpu.c:493-550]().
2. **Leakage Calibration**: Reads chip-specific fuses via `load_fuses()` and calculates leakage coefficients [src/kboot_gpu.c:120-140]().
3. **Operating Point Setup**: Configures voltage and frequency pairs [src/kboot_gpu.c:640-725]().
4. **Memory Region Setup**: Allocates and configures UAT (GPU MMU) regions [src/kboot_gpu.c:400-434]().
5. **Firmware Version**: Sets GPU firmware version compatibility information [src/kboot_gpu.c:760-785]().

**Sources:** [src/kboot_gpu.c:493-787]()

### GPU Memory Regions

Three reserved memory regions are configured for the GPU:

| Region | ADT Property | FDT Path | Purpose |
|--------|-------------|----------|---------|
| UAT Handoff | `gfx-handoff-base` | `/reserved-memory/uat-handoff` | Firmware handoff data [src/kboot_gpu.c:415]() |
| UAT Pagetables | `gfx-shared-region-base` | `/reserved-memory/uat-pagetables` | GPU page tables [src/kboot_gpu.c:421]() |
| UAT TTBs | `gpu-region-base` | `/reserved-memory/uat-ttbs` | Translation table base [src/kboot_gpu.c:427]() |

**Sources:** [src/kboot_gpu.c:400-434](), [src/kboot_gpu.c:727-785]()

### Chip-Specific Power Calculations

Different SoCs use different power calculation models. `calc_power_t8103` handles M1 [src/kboot_gpu.c:144-189](), while `calc_power_t600x` handles M1 Pro/Max/Ultra and M2 [src/kboot_gpu.c:191-398]().

**Sources:** [src/kboot_gpu.c:142-398]()

## Firmware Version Configuration

### Version Detection and Configuration

Kboot records multiple firmware version identifiers in the FDT `/chosen` node. This is handled by `firmware_init()` [src/firmware.c:231-311]() and `firmware_set_fdt()` [src/firmware.c:215-229]().

```mermaid
graph LR
    ADT_FW["ADT /chosen<br/>firmware-version<br/>system-firmware-version"]
    Detect["firmware_init()<br/>detect_firmware()"]
    Structs["os_firmware<br/>system_firmware<br/>fw_version_info"]
    
    ADT_FW --> Detect
    Detect --> Structs
    
    subgraph "FDT Properties"
        IBoot1["asahi,iboot1-version<br/>(Mac only)"]
        SysFW["asahi,system-fw-version<br/>(Mac only)"]
        IBoot2["asahi,iboot2-version"]
        OSFW["asahi,os-fw-version"]
        M1N1["asahi,m1n1-stage2-version"]
    end
    
    Structs --> IBoot1
    Structs --> SysFW
    Structs --> IBoot2
    Structs --> OSFW
    Structs --> M1N1
```

**Sources:** [src/kboot.c:293-317](), [src/firmware.c:22-201](), [src/firmware.c:231-311]()

## Boot Parameter Configuration

### /chosen Node Setup

The `dt_set_chosen()` function configures boot-critical parameters:

1. **Custom Parameters**: User-specified key-value pairs from `chosen_params` array [src/kboot.c:265-273]().
2. **Initial Ramdisk**: `linux,initrd-start` and `linux,initrd-end` properties [src/kboot.c:275-285]().
3. **Random Seed**: KASLR seed and RNG entropy from SEP using `sep_get_random()` [src/kboot.c:108-127]() or ADT `random-seed` [src/kboot.c:129-178]().

**Sources:** [src/kboot.c:254-318](), [src/kboot.c:106-176]()

## Special Hardware Support

### ISP (Image Signal Processor) Configuration

The ISP subsystem requires heap memory allocation. `isp_init()` determines heap size based on chip ID and firmware version [src/isp.c:108-151](), then allocates via `top_of_memory_alloc()` [src/isp.c:161]().

**Sources:** [src/isp.c:48-173]()

### USB4 and ATC Tunables

Kboot configures USB4/Thunderbolt tunables by mapping ADT property names to FDT properties. This is defined in `atc_tunables` [src/kboot_atc.c:70-101]() and `atc_tunables_t8122` [src/kboot_atc.c:103-143]().

**Sources:** [src/kboot_atc.c:70-143](), [src/kboot.c:1073-1091]()

## Key Functions Reference

| Function | File | Purpose |
|----------|------|---------|
| `kboot_boot()` | `src/kboot.c` | Main entry point for device tree configuration and kernel boot [src/kboot.c:2440]() |
| `dt_set_chosen()` | `src/kboot.c` | Configure `/chosen` node with boot parameters [src/kboot.c:254]() |
| `dt_set_memory()` | `src/kboot.c` | Configure memory regions based on ADT and boot args [src/kboot.c:320]() |
| `dt_set_cpus()` | `src/kboot.c` | Prune CPUs and configure topology for Linux [src/kboot.c:511]() |
| `dt_set_gpu()` | `src/kboot_gpu.c` | Configure GPU operating points and reserved memory [src/kboot_gpu.c:493]() |
| `dt_set_fb()` | `src/kboot.c` | Configure framebuffer for kernel console including notch hiding [src/kboot.c:180]() |
| `kboot_prepare_dt()` | `src/kboot.c` | Top-level function to run all FDT fixups [src/kboot.c:2317]() |

**Sources:** [src/kboot.c:1-2592](), [src/kboot_gpu.c:1-787]()

---

# Page: CPU and Hardware Initialization

# CPU and Hardware Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m1n1.conf.example](m1n1.conf.example)
- [src/chickens.c](src/chickens.c)
- [src/chickens.h](src/chickens.h)
- [src/chickens_avalanche.c](src/chickens_avalanche.c)
- [src/chickens_blizzard.c](src/chickens_blizzard.c)
- [src/chickens_cyclone_typhoon.c](src/chickens_cyclone_typhoon.c)
- [src/chickens_everest.c](src/chickens_everest.c)
- [src/chickens_firestorm.c](src/chickens_firestorm.c)
- [src/chickens_hurricane_zephyr.c](src/chickens_hurricane_zephyr.c)
- [src/chickens_icestorm.c](src/chickens_icestorm.c)
- [src/chickens_monsoon_mistral.c](src/chickens_monsoon_mistral.c)
- [src/chickens_sawtooth.c](src/chickens_sawtooth.c)
- [src/chickens_twister.c](src/chickens_twister.c)
- [src/cpu_regs.h](src/cpu_regs.h)
- [src/exception.c](src/exception.c)
- [src/exception.h](src/exception.h)
- [src/exception_asm.S](src/exception_asm.S)
- [src/hv_asm.S](src/hv_asm.S)
- [src/midr.h](src/midr.h)
- [src/mitigations.c](src/mitigations.c)
- [src/mitigations.h](src/mitigations.h)
- [src/smp.c](src/smp.c)
- [src/smp.h](src/smp.h)
- [src/soc.h](src/soc.h)
- [src/startup.c](src/startup.c)

</details>



This page documents how m1n1 initializes and configures Apple Silicon's CPU cores and hardware components. It covers the process of detecting CPU types, applying CPU-specific configurations (known as "chickens"), and initializing the symmetric multi-processing (SMP) system. For information about exception handling, see [Exception and Interrupt Handling](#6).

## Overview of CPU Initialization Process

The m1n1 bootloader performs CPU initialization in several stages:

1. Initial boot entry and stack setup.
2. CPU type detection and platform identification via MIDR.
3. CPU-specific register configuration ("chickens") and errata workarounds.
4. Secondary CPU core initialization and SMP management.

The initialization process ensures that CPUs are properly configured to handle the various hardware quirks and optimizations specific to each Apple Silicon chip variant, from the A7 (Cyclone) to the M4 series.

```mermaid
graph TD
    subgraph "CPU Boot Flow"
    A["_start (start.S)"] --> B["_start_c (startup.c)"]
    B --> C["init_cpu (chickens.c)"]
    C --> D["init_cpu_features (chickens.c)"]
    D --> E["smp_start_secondaries (smp.c)"]
    end

    subgraph "Hardware Config"
    C --> F["HID Register Config"]
    C --> G["CPU Errata Workarounds"]
    end

    subgraph "SMP Setup"
    E --> H["spin_table Init"]
    E --> I["RVBAR Programming"]
    E --> J["smp_secondary_entry (smp.c)"]
    end
```
Sources: [src/startup.c:162-216](), [src/chickens.c:173-234](), [src/smp.c:230-381]()

## CPU Detection and Identification

The `init_cpu` function is responsible for detecting the CPU part and revision. It reads the `MIDR_EL1` register and matches it against the `midr_parts` array to determine the CPU architecture and feature set. [src/chickens.c:173-194]()

```mermaid
flowchart LR
    MIDR["MIDR_EL1 Register"] --> PARSE["FIELD_GET(MIDR_PART)"]
    PARSE --> MATCH["midr_parts[] Lookup"]
    MATCH --> INFO["midr_part_info (chickens.c)"]
    INFO --> FEAT["cpu_features pointer (chickens.c)"]
    INFO --> INIT_FUNC["init_xxx_core() call"]
```

The system categorizes CPUs into families with specific `midr_part_features`. For example:
*   **features_m1**: Includes `mmu_sprr`, `amx`, `fast_ipi`, and `uncore_version = UNCORE_V2`. [src/chickens.c:69-80]()
*   **features_m3**: Adds `actlr_el2` and `counter_redirect`. [src/chickens.c:96-109]()
*   **features_m4**: Includes `fast_ipi` and `actlr_el2`. [src/chickens.c:112-116]()

| Part ID | Architecture | Generation | Init Function |
| :--- | :--- | :--- | :--- |
| 0x23 | Firestorm | M1 (P-core) | `init_t8103_firestorm` |
| 0x22 | Icestorm | M1 (E-core) | `init_m1_icestorm` |
| 0x33 | Avalanche | M2 (P-core) | `init_t8112_avalanche` |
| 0x32 | Blizzard | M2 (E-core) | `init_t8112_blizzard` |
| 0x43 | Everest | M3 (P-core) | `init_t8122_everest` |
| 0x42 | Sawtooth | M3 (E-core) | `init_t8122_sawtooth` |

Sources: [src/chickens.c:124-160](), [src/chickens.c:173-194](), [src/midr.h:7-51]()

## CPU-Specific Configurations ("Chickens")

"Chickens" are implementation-defined bits (HIDs) that control microarchitectural features. These are often used to disable buggy features or tune performance.

### HID Register Management
Registers are defined in `src/cpu_regs.h`. P-cores use `HID` registers while E-cores use `EHID` variants.

*   **HID0/EHID0**: Controls cache fusion, prefetch limits, and fetch width. [src/cpu_regs.h:24-35]()
*   **HID1/EHID1**: Controls branch prediction, speculation, and trap settings (e.g., `HID1_TRAP_SMC`). [src/cpu_regs.h:36-150]()
*   **HID4/EHID4**: Critical for memory operations; often used to disable `DC MVA` or `SW L2` ops. [src/chickens.c:196-202]()

### Errata and Generation-Specific Initialization
Core-specific functions apply granular tunables. For example, the M3 Everest core initialization (`init_common_everest`) configures speculation disables and specific timing delays:
*   Sets `HID18_GEXIT_EL_SPECULATION_DISABLE` and `HID18_GENTER_SPECULATION_DISABLE`. [src/chickens_everest.c:13-14]()
*   Configures complex group offsets in `SYS_IMP_APL_HID26`. [src/chickens_everest.c:47-51]()
*   Avalanche (M2) cores similarly configure `HID13` cycles to work around temperature sensor issues during power gating. [src/chickens_avalanche.c:17-28]()

Sources: [src/chickens.c:173-234](), [src/cpu_regs.h:24-150](), [src/chickens_everest.c:7-26](), [src/chickens_avalanche.c:6-33]()

## SMP Initialization

M1n1 initializes secondary cores using the Apple Power Management Controller (PMGR) and a spin table mechanism.

### Spin Table Implementation
Each CPU core has a `spin_table` entry in memory. Secondary cores loop in `smp_secondary_entry` waiting for the `target` field to be non-zero. [src/smp.c:50-52](), [src/smp.c:60-106]()

```c
struct spin_table {
    u64 mpidr;
    u64 flag;
    u64 target;
    u64 args[4];
    u64 retval;
};
```
Sources: [src/smp.c:30-36]()

### CPU Startup Sequence
The boot CPU iterates through the ADT `/cpus` node and starts each secondary core via `smp_start_cpu`. [src/smp.c:114-180](), [src/smp.c:230-381]()

1.  **Identify Node**: Locate CPU in ADT and extract `reg` (die/cluster/core). [src/smp.c:251-265]()
2.  **Allocate Stack**: Each core gets a `SECONDARY_STACK_SIZE` (64KB) stack. [src/smp.c:138-146]()
3.  **Set RVBAR**: Write the entry point (`_vectors_start`) to the implementation-defined reset vector register. [src/smp.c:152-155]()
4.  **PMGR Wakeup**: Write to PMGR registers (e.g., `cpu_start_base + 0x8`) to power on the core. [src/smp.c:161-164]()
5.  **Handshake**: Wait for the core to set `spin_table[index].flag`. [src/smp.c:166-171]()

Sources: [src/smp.c:114-180](), [src/smp.h:9-15]()

## Exception and Low-Level Utilities

m1n1 provides a suite of assembly and C helpers for hardware interaction and low-level system state management.

### Exception Vector Initialization
The `exception_initialize` function sets the Vector Base Address Register (`VBAR_EL1` or `VBAR_EL3`) to point to m1n1's exception vectors. [src/exception.c:126-131]()
It also clears FIQ sources and enables SError, IRQ, and FIQ for the boot CPU. [src/exception.c:133-158]()

### Low-Level Call Mechanisms
*   **EL0/EL1 Calls**: `el0_call` and `el1_call` allow executing functions at lower exception levels for testing or isolation, managing `SPSR` and `ELR` transitions. [src/exception_asm.S:99-220]()
*   **Deep WFI**: `deep_wfi` (called in the SMP loop) puts the core into a low-power state until an interrupt or event occurs. [src/smp.c:85]()

Sources: [src/exception.c:126-178](), [src/exception_asm.S:15-97](), [src/smp.c:80-96]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m1n1-raw.ld](m1n1-raw.ld)
- [m1n1.ld](m1n1.ld)
- [src/arm_cpu_regs.h](src/arm_cpu_regs.h)
- [src/dart.c](src/dart.c)
- [src/dart.h](src/dart.h)
- [src/dlmalloc/malloc_config.h](src/dlmalloc/malloc_config.h)
- [src/fb.c](src/fb.c)
- [src/fb.h](src/fb.h)
- [src/heapblock.c](src/heapblock.c)
- [src/iova.c](src/iova.c)
- [src/iova.h](src/iova.h)
- [src/libfdt/libfdt_env.h](src/libfdt/libfdt_env.h)
- [src/memory.c](src/memory.c)
- [src/memory.h](src/memory.h)
- [src/start.S](src/start.S)
- [sysinc/assert.h](sysinc/assert.h)
- [sysinc/errno.h](sysinc/errno.h)

</details>



## Purpose and Scope

This page provides an overview of memory management in m1n1, covering both physical and virtual memory subsystems. Memory management in m1n1 serves multiple purposes: supporting the bootloader's own execution, managing memory for guest operating systems in hypervisor mode, and handling hardware-specific memory mappings such as the display framebuffer and peripheral IOMMUs (DART).

For detailed information on specific subsystems:
- Physical memory allocation and the heap system: see [Physical Memory and Heap Allocation](#4.1)
- CPU virtual memory and MMU configuration: see [Virtual Memory (MMU)](#4.2)
- GPU memory and address translation: see [GPU Memory and Address Translation (UAT)](#8.3)
- Hypervisor stage-2 translation: see [Hypervisor Core (C Implementation)](#7.1)

## Memory Architecture Overview

m1n1 manages multiple memory layers. It starts in a flat physical address space and transitions to a managed virtual memory environment. The system integrates standard heap allocation via `dlmalloc` with low-level page table management for the CPU and peripheral devices.

### Memory Management Entity Mapping

The following diagram bridges the high-level memory concepts to the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Core Allocators"
        HB["heapblock_alloc()<br/>src/heapblock.c"]
        DLM["dlmalloc / sbrk()<br/>src/dlmalloc/malloc_config.h"]
        IOVA["iova_alloc()<br/>src/iova.c"]
    end
    
    subgraph "Translation Systems"
        MMU["mmu_init()<br/>src/memory.c"]
        FB["mmu_map_framebuffer()<br/>src/memory.c"]
        DART["dart_init()<br/>src/dart.c"]
    end
    
    subgraph "Data Structures"
        PTE["Page Table Entries<br/>PTE_BLOCK, PTE_TABLE<br/>src/memory.h"]
        FBT["fb_t<br/>src/fb.h"]
        DDEV["dart_dev_t<br/>src/dart.h"]
    end

    DLM -- "uses" --> HB
    MMU -- "configures" --> PTE
    FB -- "updates" --> FBT
    DART -- "manages" --> DDEV
    DDEV -- "uses" --> IOVA
```

**Sources:** [src/memory.c:71-77](), [src/heapblock.c:30-35](), [src/dlmalloc/malloc_config.h:31-37](), [src/memory.h:21-25](), [src/fb.h:10-18](), [src/dart.c:196-213](), [src/iova.c:138-140]()

## Physical Memory and Heap

Physical memory is established during boot using parameters from the Apple Device Tree (ADT) and boot arguments. m1n1 implements a multi-tier allocation strategy:

1.  **Heapblock Allocator**: A simple, non-freeing allocator that serves as the backend for `dlmalloc` [src/heapblock.c:9-16](). It starts at the `top_of_kernel_data` provided by the previous boot stage [src/heapblock.c:22-25]().
2.  **dlmalloc Integration**: The standard `malloc()` and `free()` functions are provided by `dlmalloc`, which calls `sbrk()` to request more memory from the `heapblock` allocator [src/dlmalloc/malloc_config.h:31-37]().
3.  **IOVA Domain**: For peripherals, m1n1 manages an Input/Output Virtual Address space using an `iova_domain` which tracks free blocks for DART mappings [src/iova.c:14-18](), [src/iova.c:138-169]().

For details, see [Physical Memory and Heap Allocation](#4.1).

**Sources:** [src/heapblock.c:1-45](), [src/dlmalloc/malloc_config.h:1-38](), [src/iova.c:8-18]()

## Virtual Memory (MMU)

The m1n1 MMU implementation handles the configuration of the ARMv8-A translation regime. It supports both 4KB and 16KB page granules depending on the SoC generation [src/memory.c:61-82]().

### Address Space Layout
m1n1 uses a simplified page table structure where a giant L1 table covers the entire virtual space, with L2 and L3 tables created on demand [src/memory.c:91-121]().

```mermaid
graph LR
    subgraph "CPU Translation (EL1/EL2)"
        VA["Virtual Address"]
        L1["L1 Table<br/>Concatenated"]
        L2["L2 Table<br/>Blocks/Tables"]
        L3["L3 Table<br/>Pages"]
        PA["Physical Address"]
    end

    subgraph "DART Translation (IOMMU)"
        IOVA["IO Virtual Address"]
        DL1["DART L1"]
        DL2["DART L2"]
        DPA["Physical Address"]
    end

    VA --> L1
    L1 --> L2
    L2 --> L3
    L3 --> PA
    IOVA --> DL1
    DL1 --> DL2
    DL2 --> DPA
```

### Memory Attributes and Permissions
Memory regions are mapped with specific attributes defined in the Memory Attribute Indirection Register (MAIR), including `NORMAL`, `DEVICE_nGnRnE`, and `DEVICE_nGnRE` [src/memory.h:46-51](). Permissions are managed via `PTE` flags such as `PTE_AP_RO` (Read-Only) and `PTE_PXN` (Privileged Execute Never) [src/memory.h:28-31]().

For details, see [Virtual Memory (MMU)](#4.2).

**Sources:** [src/memory.c:169-183](), [src/memory.h:21-51](), [src/dart.c:121-122]()

## Framebuffer Management

The framebuffer is a specialized memory region used for the system console and boot logo. It is represented by the `fb_t` structure [src/fb.h:10-18]().

| Field | Description |
|-------|-------------|
| `ptr` | Pointer to the software-side shadow framebuffer |
| `hwptr` | Pointer to the actual hardware-mapped framebuffer |
| `stride` | Stride in pixels |
| `size` | Total size in bytes |

The function `mmu_map_framebuffer()` is used to ensure the display region is correctly mapped in the CPU's page tables with appropriate caching attributes [src/memory.c:1580-1588](). Framebuffer updates often involve copying from the shadow buffer to hardware memory using `memcpy128` for performance [src/fb.c:78-81]().

**Sources:** [src/fb.h:10-18](), [src/fb.c:78-81](), [src/memory.c:1580-1588]()

## DART (IOMMU) Management

Peripherals on Apple Silicon use the DART (Device Address Resolution Table) IOMMU. m1n1 provides a driver to manage these mappings, allowing devices to access system memory through an IOVA space [src/dart.c:196-213]().

- `dart_init`: Initializes a DART instance for a specific device [src/dart.c:196]().
- `dart_map`: Maps a physical buffer into the device's IOVA space [src/dart.c:230]().
- `dart_tlb_invalidate`: Ensures hardware TLBs are synchronized after page table updates [src/dart.c:124-146]().

**Sources:** [src/dart.c:1-213](), [src/dart.h:13-33]()

## Cache Maintenance

m1n1 provides a set of cache maintenance primitives to ensure coherency between the CPU, memory, and peripherals. These are implemented as range-based operations using ARM instructions like `dc civac` (Clean and Invalidate Data Cache by VA to PoC) [src/memory.c:19-43]().

- `ic_ivau_range`: Instruction cache invalidate to PoU.
- `dc_civac_range`: Data cache clean and invalidate to PoC.
- `dc_zva_range`: Zero a range of memory using cache blocks.

**Sources:** [src/memory.c:19-43](), [src/memory.h:59-64]()

---

# Page: Physical Memory and Heap Allocation

# Physical Memory and Heap Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m1n1-raw.ld](m1n1-raw.ld)
- [m1n1.ld](m1n1.ld)
- [proxyclient/experiments/ane.py](proxyclient/experiments/ane.py)
- [proxyclient/m1n1/fw/ane.py](proxyclient/m1n1/fw/ane.py)
- [proxyclient/m1n1/hw/aes.py](proxyclient/m1n1/hw/aes.py)
- [proxyclient/m1n1/hw/ane.py](proxyclient/m1n1/hw/ane.py)
- [src/dlmalloc/malloc.c](src/dlmalloc/malloc.c)
- [src/dlmalloc/malloc_config.h](src/dlmalloc/malloc_config.h)
- [src/heapblock.c](src/heapblock.c)
- [src/libfdt/libfdt.h](src/libfdt/libfdt.h)
- [src/libfdt/libfdt_env.h](src/libfdt/libfdt_env.h)
- [src/mcc.c](src/mcc.c)
- [src/mcc.h](src/mcc.h)
- [src/start.S](src/start.S)
- [src/types.h](src/types.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [src/utils_asm.S](src/utils_asm.S)
- [sysinc/assert.h](sysinc/assert.h)
- [sysinc/errno.h](sysinc/errno.h)

</details>



## Purpose and Scope

This document describes m1n1's physical memory management and allocation systems. It covers the **heapblock** allocator, which provides the foundation for all dynamic memory in the firmware, its integration with **dlmalloc**, the management of the system-level cache via the **Memory Controller (MCC)**, and the logic for top-of-memory allocations.

These systems provide the memory infrastructure required for early boot, device tree parsing, MMU page table generation, and hypervisor operation.

Sources: [src/heapblock.c:9-16](), [src/mcc.c:10-129]()

## Memory Management Architecture

m1n1 uses a layered approach to memory. At the lowest level, it manages raw physical DRAM. The `heapblock` allocator provides a simple bump-pointer mechanism, which is then utilized by `dlmalloc` to provide standard `malloc()`/`free()` semantics.

### Memory Entity Mapping
The following diagram bridges the natural language concepts of memory regions to the specific code entities and variables that manage them.

```mermaid
graph TD
    subgraph "Code Entities (src/heapblock.c, src/utils.c)"
        HB_BASE["heap_base (static void*)"]
        BA_TOP["cur_boot_args.top_of_kernel_data"]
        BA_MEM["cur_boot_args.mem_size"]
        BA_PHYS["cur_boot_args.phys_base"]
    end

    subgraph "Memory Regions"
        KERNEL["m1n1 Code/Data/BSS"]
        HEAP["Heapblock / dlmalloc Region"]
        TOP_ALLOC["Top-of-Memory Allocations"]
        RAM_END["End of Physical RAM"]
    end

    BA_TOP -- "Points to" --> HEAP
    HB_BASE -- "Tracks current" --> HEAP
    BA_MEM -- "Reduced by" --> TOP_ALLOC
    BA_PHYS -- "Start of" --> KERNEL
    RAM_END -- "Calculated as" --> RAM_CALC["phys_base + mem_size"]
```

Sources: [src/heapblock.c:18-28](), [src/utils.c:181-188](), [src/utils.c:206-223]()

## Heapblock Allocator

The heapblock allocator is a **non-freeing bump allocator**. It is used as the backend for `dlmalloc` and for large, permanent allocations like uncompressing kernel payloads.

### Key Features
*   **Alignment Support**: Guarantees power-of-two alignment, essential for MMU page tables and hardware descriptors.
*   **Zero-Byte Allocation**: Calling `heapblock_alloc(0)` returns a pointer to the current heap head. This is used as a buffer for unknown-length data (like decompression); a subsequent call with a size then reserves that space [src/heapblock.c:12-15]().
*   **Initialization**: It starts at `top_of_kernel_data`, which is the first byte after the m1n1 BSS and stack [src/heapblock.c:22-24]().

### Implementation Details
| Function | File:Line | Description |
| :--- | :--- | :--- |
| `heapblock_init()` | [src/heapblock.c:20-28]() | Sets `heap_base` to the end of the kernel data and aligns it. |
| `heapblock_alloc()` | [src/heapblock.c:30-33]() | Wrapper for aligned allocation with a default 64-byte alignment. |
| `heapblock_alloc_aligned()` | [src/heapblock.c:35-44]() | Calculates the next aligned address, updates `heap_base`, and returns the block. |

Sources: [src/heapblock.c:1-45]()

## dlmalloc Integration

m1n1 integrates the `dlmalloc` library to provide standard `malloc()` and `free()` functionality. Since `heapblock` cannot free memory, `dlmalloc` manages its own internal pools but requests new raw memory from `heapblock` via the `sbrk` hook.

```mermaid
sequenceDiagram
    participant App as "Subsystem (e.g. ADT)"
    participant DL as "dlmalloc (malloc/free)"
    participant HB as "heapblock_alloc"
    
    App->>DL: malloc(size)
    alt Has free internal chunk
        DL-->>App: Return pointer
    else Needs more system memory
        DL->>HB: sbrk(increment)
        HB-->>DL: Return new physical block
        DL-->>App: Return pointer
    end
```

### Configuration
The integration is defined in `src/dlmalloc/malloc_config.h`:
*   **MORECORE**: Mapped to `sbrk`, which calls `heapblock_alloc` [src/dlmalloc/malloc_config.h:31-37]().
*   **MORECORE_CONTIGUOUS**: Set to 1, as `heapblock` guarantees contiguous returns [src/dlmalloc/malloc_config.h:13]().
*   **MALLOC_ALIGNMENT**: Set to 16 bytes [src/dlmalloc/malloc_config.h:14]().

Sources: [src/dlmalloc/malloc.c:1-135](), [src/dlmalloc/malloc_config.h:1-38]()

## Physical Memory Management

### Top-of-Memory Allocation
Certain structures, such as framebuffers or specialized hardware buffers, are allocated from the **top** of available RAM rather than the heap. This is handled by `top_of_memory_alloc`.

*   **Guard Pages**: The first call to this function inserts a 16KB guard page at the top of memory to catch overflows [src/utils.c:208-216]().
*   **Mechanism**: It decrements `cur_boot_args.mem_size` and returns the new base address [src/utils.c:209-210]().

### Memory Controller (MCC) and System Cache
m1n1 manages the Apple Silicon Memory Controller (MCC) to enable system-level caches and protect "carveout" regions (TrustZone/TZ regions).

#### MCC Initialization and Cache
The `mcc_enable_cache()` function iterates through all MCC instances and planes to enable the system cache. It polls `PLANE_CACHE_STATUS` until the cache ways are fully initialized [src/mcc.c:150-177]().

#### Carveout Handling
m1n1 identifies hardware-reserved regions (TrustZone) by reading MCC registers:
1.  It reads the `start`, `end`, and `enable` registers for each TZ region [src/mcc.c:192-196]().
2.  If enabled, it calculates the physical range and calls `mmu_rm_mapping()` to ensure these regions are unmapped from the CPU's page tables, preventing accidental access to secure memory [src/mcc.c:205-212]().

Sources: [src/utils.c:206-223](), [src/mcc.c:108-216]()

## Memory Layout and Linker Script

The physical layout of the m1n1 binary itself is defined in the linker scripts (`m1n1.ld` and `m1n1-raw.ld`).

### Linker Sections
| Section | Description | Alignment |
| :--- | :--- | :--- |
| `.init` | Entry point and early vectors | 16KB (0x4000) |
| `.text` | Executable code | 16KB (0x4000) |
| `.rodata` | Read-only constants | 16KB (0x4000) |
| `.data` | Initialized global variables | 16KB (0x4000) |
| `.bss` | Uninitialized data (zeroed at boot) | 16KB (0x4000) |
| `.stack` | CPU stacks (EL1 and EL3) | 16KB (0x4000) |

The stack sizes are defined as `0x20000` (128KB) for EL1 and `0x8000` (32KB) for EL3 [m1n1.ld:6-7]().

Sources: [m1n1.ld:22-193](), [m1n1-raw.ld:17-89]()

## Utility Functions

m1n1 provides low-level utilities for memory operations, often implemented in assembly for performance and specific width requirements.

*   **Width-Specific Copy/Set**: `memcpy128`, `memcpy64`, `memset64`, etc., allow precise control over memory access width [src/utils_asm.S:7-109]().
*   **SIMD State**: `get_simd_state` and `put_simd_state` save/restore the 128-bit `q0-q31` registers [src/utils_asm.S:111-151]().
*   **Heap Check**: `is_heap(void *addr)` determines if a pointer resides within the dynamic allocation region [src/utils.c:181-188]().
*   **Alignment Helpers**: Macros `ALIGN_UP(x, a)` and `ALIGN_DOWN(x, a)` are used throughout the codebase to ensure memory constraints are met [src/utils.h:22-23]().

Sources: [src/utils_asm.S:1-175](), [src/utils.c:181-188](), [src/utils.h:22-101]()

---

# Page: Virtual Memory (MMU)

# Virtual Memory (MMU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/hv/README.md](proxyclient/hv/README.md)
- [proxyclient/hv/trace_all.py](proxyclient/hv/trace_all.py)
- [proxyclient/hv/trace_dart.py](proxyclient/hv/trace_dart.py)
- [proxyclient/m1n1/hw/dart.py](proxyclient/m1n1/hw/dart.py)
- [proxyclient/m1n1/hw/dart8020.py](proxyclient/m1n1/hw/dart8020.py)
- [proxyclient/m1n1/trace/__init__.py](proxyclient/m1n1/trace/__init__.py)
- [proxyclient/m1n1/trace/dart.py](proxyclient/m1n1/trace/dart.py)
- [proxyclient/m1n1/utils.py](proxyclient/m1n1/utils.py)
- [src/arm_cpu_regs.h](src/arm_cpu_regs.h)
- [src/dapf.c](src/dapf.c)
- [src/dapf.h](src/dapf.h)
- [src/dart.c](src/dart.c)
- [src/dart.h](src/dart.h)
- [src/fb.c](src/fb.c)
- [src/fb.h](src/fb.h)
- [src/iova.c](src/iova.c)
- [src/iova.h](src/iova.h)
- [src/memory.c](src/memory.c)
- [src/memory.h](src/memory.h)
- [src/sart.c](src/sart.c)
- [src/sart.h](src/sart.h)

</details>



This page documents m1n1's Memory Management Unit (MMU) configuration and virtual memory management. It covers both the primary EL1 MMU used by m1n1 itself and the stage 2 translation system used by the hypervisor at EL2. For physical memory allocation and heap management, see [Physical Memory and Heap Allocation](4.1).

## Overview

m1n1 implements multiple memory management layers:
1.  **EL1 MMU**: Configured during early boot to provide a virtual address space for m1n1, enabling caching and memory protection (SPRR/GXF).
2.  **Stage 2 Translation (EL2)**: Virtualizes guest physical addresses, allowing the hypervisor to intercept MMIO and protect itself.
3.  **DART (IOMMU)**: Manages address translation for peripheral devices (DMA).
4.  **SART**: A specialized address filter for certain Apple coprocessors (e.g., NVMe, DCP).

Sources: [src/memory.c:71-105](), [src/dart.c:196-230](), [src/sart.c:154-221]()

## EL1 MMU Configuration

The EL1 MMU is initialized via `mmu_init()` [src/memory.c:486-565](). It uses 16KB pages on modern Apple Silicon and 4KB on older variants.

### Address Translation Hierarchy
m1n1 treats the L1 page table as a concatenated table to simplify the virtual address layout [src/memory.c:91-105]().

| Level | 16KB Granule Bits | 4KB Granule Bits |
|-------|-------------------|------------------|
| L0    | 1 bit             | 9 bits           |
| L1    | 11 bits           | 9 bits           |
| L2    | 11 bits           | 9 bits           |
| L3    | 11 bits           | 9 bits           |
| Offset| 14 bits           | 12 bits          |

Sources: [src/memory.c:61-82]()

### Memory Attributes (MAIR)
m1n1 defines several memory types in the `MAIR_EL1` register [src/memory.c:168-193]():
- **Normal**: Inner/Outer Write-Back Non-transient (`MAIR_IDX_NORMAL`) [src/memory.h:46]()
- **Normal NC**: Non-cacheable (`MAIR_IDX_NORMAL_NC`) [src/memory.h:47]()
- **Device nGnRnE**: Strongest ordering (`MAIR_IDX_DEVICE_nGnRnE`) [src/memory.h:48]()
- **Device nGnRE**: Common for MMIO (`MAIR_IDX_DEVICE_nGnRE`) [src/memory.h:49]()

### Permission Management (SPRR)
On supported hardware, m1n1 utilizes **SPRR** (System Permission Restriction Register) to manage access permissions [src/memory.c:127-166](). Permissions are defined as a 4-bit index `[AP1][AP0][PXN][UXN]`.
- `SPRR_DEFAULT_PERM_EL1` configures standard kernel-level permissions [src/memory.c:156-160]().
- `SPRR_DEFAULT_PERM_EL0` configures user-level permissions [src/memory.c:162-166]().

## Stage 2 Translation (Hypervisor)

The hypervisor implements stage 2 translation to control guest physical address space (IPA to PA).

### Page Table Entry Types
m1n1 uses bit 0 (`PTE_VALID`) to distinguish between hardware and software-defined entries.

```mermaid
graph LR
    subgraph "Hardware Entries (PTE_VALID=1)"
        HW_Block["PTE_BLOCK (0)"]
        HW_Page["PTE_PAGE (1)"]
    end
    
    subgraph "Memory Hierarchy"
        L1["L1 Table"]
        L2["L2 Table/Block"]
        L3["L3 Page"]
    end
    
    PTE["PTE [63:0]"]
    PTE -->|"Bit 0 == 1"| HW_Block
    PTE -->|"Bit 1 == 0"| HW_Block
    PTE -->|"Bit 1 == 1"| HW_Page
```
**Diagram: PTE Interpretation**

Sources: [src/memory.h:21-34](), [src/memory.c:85-90]()

## Framebuffer Memory Mapping

The framebuffer is mapped specifically to ensure it is cacheable for m1n1's internal drawing but visible to the display hardware. m1n1 maintains a pointer to the "real" hardware framebuffer (`hwptr`) and a working buffer (`ptr`) [src/fb.h:10-18]().

```c
void mmu_map_framebuffer(u64 addr, size_t size) {
    mmu_add_mapping(addr, addr, size, MAIR_IDX_NORMAL_NC, PERM_RW);
}
```
Sources: [src/memory.c:577-581](), [src/fb.c:78-81]()

The `fb_update()` function performs a `memcpy128` from the shadow framebuffer to the hardware-mapped pointer [src/fb.c:78-81]().

## DART (IOMMU) for Peripherals

The **DART** (Device Address Resolution Table) is Apple's IOMMU. It translates IO Virtual Addresses (IOVA) used by peripherals to physical RAM addresses.

### DART Architecture Mapping

```mermaid
graph TD
    subgraph "C Subsystem (src/dart.c)"
        Init["dart_init()"]
        Map["dart_map()"]
        T8020_Inv["dart_t8020_tlb_invalidate()"]
        T8110_Inv["dart_t8110_tlb_invalidate()"]
    end

    subgraph "Python Subsystem (proxyclient/m1n1/hw/dart.py)"
        PyDART["class DART"]
        PyMap["iomap()"]
        PyTrans["iotranslate()"]
    end

    subgraph "Hardware Parameters (src/dart.c)"
        Param8020["dart_t8020 (M1)"]
        Param8110["dart_t8110 (M2)"]
    end

    PyDART -->|Proxy RPC| Init
    PyMap -->|Proxy RPC| Map
    Init --> Param8020
    Init --> Param8110
    Param8020 --> T8020_Inv
    Param8110 --> T8110_Inv
```
**Diagram: DART Code Entity Mapping**

Sources: [src/dart.c:148-215](), [proxyclient/m1n1/hw/dart.py:14-37]()

### Key DART Parameters
Different SoC generations use different DART configurations [src/dart.c:148-194]():
- **T8020 (M1)**: 32 streams, 4 TTBRs per stream, 16KB pages. Uses `DART_T8020_TCR_OFF` (0x100) [src/dart.c:148-162]().
- **T8110 (M2)**: 256 streams, 1 TTBR per stream. Uses `DART_T8110_TCR_OFF` (0x1000) [src/dart.c:180-194]().

### SART (Shared Address Resolution Table)
SART is a simpler address filter used by coprocessors. It manages a fixed number of entries (typically 16) that define allowed physical address ranges and sizes [src/sart.c:19-55](). m1n1 supports SART versions 0, 2, and 3 [src/sart.c:186-206]().

Sources: [src/sart.c:9-55](), [src/sart.c:154-221]()

## Address Translation Utilities

m1n1 provides utilities to resolve addresses across these layers:

| Function | Layer | Purpose |
|----------|-------|---------|
| `mmu_add_mapping()` | EL1 | Adds a virtual-to-physical mapping for m1n1 [src/memory.c:567](). |
| `dart_translate()`| DART | Resolves an IOVA to a physical address [src/dart.c:514-536](). |
| `dart.iotranslate()` | Python | Translates a range of IOVAs for host-side debugging [proxyclient/m1n1/hw/dart.py:79-80](). |

Sources: [src/memory.c:567-575](), [src/dart.c:514-536](), [proxyclient/m1n1/hw/dart.py:79-80]()

## Cache Operations

Memory management includes controlling the visibility of data in caches. m1n1 provides range-based cache operations via the `CACHE_RANGE_OP` macro [src/memory.c:19-36]():
- `dc_civac_range()`: Clean and invalidate data cache by VA to PoC [src/memory.c:43]().
- `ic_ivau_range()`: Invalidate instruction cache by VA to PoU [src/memory.c:38]().

On some cores (e.g., Cyclone), m1n1 applies workarounds for cache maintenance by toggling `HID4_DISABLE_DC_MVA` (System Register `SYS_IMP_APL_HID4`) around the cache operations [src/memory.c:22-35]().

Sources: [src/memory.c:19-44](), [src/arm_cpu_regs.h:5-8]()

---

# Page: Communication System (Proxy)

# Communication System (Proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/hv_vuart.c](src/hv_vuart.c)
- [src/iodev.c](src/iodev.c)
- [src/iodev.h](src/iodev.h)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/uartproxy.c](src/uartproxy.c)
- [src/uartproxy.h](src/uartproxy.h)
- [src/usb.c](src/usb.c)
- [src/usb.h](src/usb.h)
- [src/usb_dwc3.c](src/usb_dwc3.c)
- [src/usb_dwc3.h](src/usb_dwc3.h)
- [src/usb_types.h](src/usb_types.h)

</details>



The Proxy system provides the primary communication interface between a host computer and an Apple Silicon device running m1n1. This remote procedure call (RPC) mechanism enables memory access, code execution, hardware control, and system debugging from an external machine over UART or USB.

The Proxy system consists of:
- A binary protocol transported over serial/USB connections [src/uartproxy.c:54-59]()
- A C-based server implementation (`proxy_process()`) running on the device [src/proxy.c:34-35]()
- A Python client library (`UartInterface` and `M1N1Proxy`) running on the host [proxyclient/m1n1/proxy.py:113]()

This page provides an overview of the system architecture. For detailed protocol specifications and server implementation, see page [Proxy Protocol and Core Implementation](#5.1). For Python client usage and high-level utilities, see page [Python Client Tools (ProxyUtils)](#5.2).

## System Architecture

The Proxy system operates as a three-layer architecture connecting the host Python environment to device hardware:

**Communication Flow Diagram**
```mermaid
graph TB
    subgraph "Host Computer [proxyclient/m1n1/]"
        Scripts["Python Scripts<br/>Debugging/Testing"]
        ProxyUtils["ProxyUtils.py<br/>High-level API"]
        M1N1Proxy["proxy.py:M1N1Proxy<br/>RPC Interface"]
        UartInterface["proxy.py:UartInterface<br/>Transport Layer"]
    end
    
    subgraph "Physical Connection"
        Serial["Serial Port<br/>/dev/ttyACM0, /dev/cu.usbmodem"]
        USB["USB Virtual UART<br/>DWC3 Controller"]
    end
    
    subgraph "Device [src/]"
        UART["uart.c<br/>Physical UART Driver"]
        UartProxy["uartproxy.c:uartproxy_run()<br/>Main Loop"]
        ProxyProcess["proxy.c:proxy_process()<br/>Opcode Dispatcher"]
        Hardware["Hardware Subsystems<br/>MMIO, CPU, Memory"]
    end
    
    Scripts --> ProxyUtils
    ProxyUtils --> M1N1Proxy
    M1N1Proxy --> UartInterface
    UartInterface --> Serial
    UartInterface --> USB
    Serial --> UART
    USB --> UART
    UART --> UartProxy
    UartProxy --> ProxyProcess
    ProxyProcess --> Hardware
```

Sources: [proxyclient/m1n1/proxy.py:113-426](), [src/proxy.c:34-620](), [src/uartproxy.c:125-220]()

## Core Capabilities

The Proxy system provides the following categories of operations defined in `ProxyOp` [src/proxy.h:8-178]():

| Category | Opcode Range | Key Operations | Purpose |
|----------|--------------|----------------|---------|
| System Control | 0x000-0x0FF | `P_CALL`, `P_EXIT`, `P_REBOOT` | Basic control and execution |
| Register Access | 0x100-0x1FF | `P_READ*/WRITE*` (8/16/32/64-bit) | Direct hardware register access |
| Memory Operations | 0x200-0x2FF | `P_MEMCPY*`, `P_MEMSET*` | Bulk memory transfer |
| Cache/MMU | 0x300-0x3FF | `P_IC_*`, `P_DC_*`, `P_MMU_*` | Cache control and address translation |
| Decompression | 0x400-0x4FF | `P_XZDEC`, `P_GZDEC` | Compressed data handling |
| SMP Control | 0x500-0x5FF | `P_SMP_START_SECONDARIES`, `P_SMP_CALL` | Multi-core CPU management |
| Memory Management | 0x600-0x6FF | `P_MALLOC`, `P_FREE`, `P_HEAPBLOCK_ALLOC` | Dynamic allocation on device |
| Kernel Boot | 0x700-0x7FF | `P_KBOOT_BOOT`, `P_KBOOT_PREPARE_DT` | Linux/macOS kernel loading |
| Hypervisor | 0xC00-0xCFF | `P_HV_INIT`, `P_HV_START`, `P_HV_MAP` | Guest VM management |
| Framebuffer | 0xD00-0xDFF | `P_FB_INIT`, `P_FB_BLIT`, `P_FB_CLEAR` | Graphics output |

Sources: [src/proxy.h:8-177](), [src/proxy.c:41-615]()

## Request-Response Protocol

The Proxy protocol follows a synchronous request-response model:

**Protocol Structure**
```mermaid
sequenceDiagram
    participant Host as "Host (Python)"
    participant UART as "UartInterface"
    participant Device as "Device (C)"
    participant Handler as "proxy_process()"
    
    Host->>UART: Call proxy method (e.g., read32())
    UART->>UART: Build ProxyRequest packet
    UART->>Device: Send REQ_PROXY command
    Device->>Handler: Dispatch to proxy_process()
    Handler->>Handler: Execute operation
    Handler->>Device: Build ProxyReply
    Device->>UART: Send reply with status
    UART->>UART: Validate checksum
    UART->>Host: Return result or raise exception
```

Each proxy operation consists of:
1. **ProxyRequest** structure with opcode and up to 6 arguments [src/proxy.h:183-186]()
2. Command dispatch in `proxy_process()` switch statement [src/proxy.c:41]()
3. **ProxyReply** structure with status and return value [src/proxy.h:188-192]()

For detailed protocol specifications, see page [Proxy Protocol and Core Implementation](#5.1).

Sources: [proxyclient/m1n1/proxy.py:369-378](), [src/proxy.c:34-620](), [src/proxy.h:182-191]()

## Transport Mechanisms

The Proxy system supports multiple physical transport mechanisms abstracted via `iodev` [src/iodev.c:26-32]():

**Transport Options**
```mermaid
graph LR
    subgraph "Host Side"
        PyInterface["UartInterface<br/>proxyclient/m1n1/proxy.py"]
    end
    
    subgraph "Physical Layer"
        UART["Hardware UART<br/>/dev/ttyACM0"]
        VUART["USB Virtual UART<br/>usb_dwc3.c"]
    end
    
    subgraph "Device Side"
        UARTDrv["uart.c<br/>Physical UART Driver"]
        IODev["iodev.c<br/>I/O Device Abstraction"]
        UARTProxy["uartproxy.c<br/>uartproxy_run()"]
    end
    
    PyInterface -->|"Serial Protocol"| UART
    PyInterface -->|"USB Protocol"| VUART
    UART --> UARTDrv
    VUART --> IODev
    UARTDrv --> UARTProxy
    IODev --> UARTProxy
```

The system automatically handles:
- Baud rate negotiation via `P_SET_BAUD` command [src/proxy.c:60-70]()
- Device discovery via `REQ_BOOT` startup notifications [src/uartproxy.c:136-141]()
- TTY passthrough for console output [proxyclient/m1n1/proxy.py:224-251]()
- Feature negotiation such as disabling data checksums [src/uartproxy.c:204-213]()
- USB DWC3 controller initialization for high-speed proxy communication [src/usb_dwc3.c:172]()

Sources: [proxyclient/m1n1/proxy.py:134-167](), [src/proxy.c:60-70](), [src/iodev.c:26-32](), [src/usb_dwc3.c:96-136]()

## Exception Handling

The Proxy system includes sophisticated exception handling to safely access potentially invalid hardware:

**Exception Guard Mechanism**
```mermaid
graph TB
    ProxyReq["proxy_process()<br/>Receives Request"]
    SaveGuard["Save exc_guard state"]
    SetGuard["Set operation-specific<br/>guard mode"]
    Execute["Execute operation<br/>(may fault)"]
    Restore["Restore exc_guard"]
    Reply["Send reply"]
    
    ProxyReq --> SaveGuard
    SaveGuard --> SetGuard
    SetGuard --> Execute
    Execute --> Restore
    Restore --> Reply
    
    Execute -.->|"Hardware Fault"| ExcHandler["Exception Handler<br/>exception.c"]
    ExcHandler -.->|"GUARD_MARK"| MarkFault["Increment exc_count<br/>Continue"]
    ExcHandler -.->|"GUARD_RETURN"| ReturnEarly["Return to caller<br/>early"]
    ExcHandler -.->|"GUARD_SKIP"| SkipOp["Skip operation<br/>Continue"]
    
    MarkFault -.-> Restore
    ReturnEarly -.-> Restore
    SkipOp -.-> Restore
```

The guard modes allow safe probing of hardware:
- `GUARD_SKIP`: Silently skip faulting operations (e.g., in `P_WRITE64`) [src/proxy.c:128-129]()
- `GUARD_MARK`: Count exceptions but continue (e.g., in `P_READ64`) [src/proxy.c:145-146]()
- `GUARD_RETURN`: Early return on exception [src/uartproxy.c:225-227]()

Sources: [src/proxy.c:36-38](), [src/proxy.c:75-82](), [src/proxy.c:127-227](), [proxyclient/m1n1/proxy.py:462-467]()

## Command Dispatch Architecture

The device-side implementation uses a centralized dispatcher:

**proxy_process() Dispatch Flow**
```mermaid
graph TD
    Entry["proxy_process(request, reply)"]
    SaveGuard["Save current exc_guard"]
    InitReply["Initialize reply structure"]
    Switch["Switch on request->opcode"]
    
    Entry --> SaveGuard
    SaveGuard --> InitReply
    InitReply --> Switch
    
    Switch -->|"0x000-0x0FF"| System["System Operations<br/>P_CALL, P_EXIT, etc."]
    Switch -->|"0x100-0x1FF"| Register["Register Access<br/>P_READ*, P_WRITE*"]
    Switch -->|"0x200-0x2FF"| Memory["Memory Operations<br/>P_MEMCPY*, P_MEMSET*"]
    Switch -->|"0x300-0x3FF"| Cache["Cache/MMU Control<br/>P_IC_*, P_DC_*, P_MMU_*"]
    Switch -->|"0x500-0x5FF"| SMP["SMP Control<br/>P_SMP_*"]
    Switch -->|"0xC00-0xCFF"| HV["Hypervisor<br/>P_HV_*"]
    Switch -->|"Other"| More["Device Control<br/>Display, DART, etc."]
    
    System --> RestoreGuard["Restore exc_guard"]
    Register --> RestoreGuard
    Memory --> RestoreGuard
    Cache --> RestoreGuard
    SMP --> RestoreGuard
    HV --> RestoreGuard
    More --> RestoreGuard
    
    RestoreGuard --> Return["Return status"]
```

Each case in the switch statement sets appropriate `exc_guard` modes, calls subsystem functions, and stores results in the reply structure.

Sources: [src/proxy.c:34-620]()

## Integration with Other Subsystems

The Proxy system integrates with many other m1n1 subsystems to provide host-side control:

```mermaid
flowchart TB
    Proxy["Proxy System\nRPC Interface"]
    
    Proxy --> HV["Hypervisor\nhv.c"]
    Proxy --> MMU["Memory Management\nmemory.c"]
    Proxy --> SMP["CPU Management\nsmp.c"]
    Proxy --> FB["Framebuffer\nfb.c"]
    Proxy --> DISP["Display Control\ndisplay.c"]
    Proxy --> DART["DART\ndart.c"]
    Proxy --> KBOOT["Kernel Boot\nkboot.c"]
    Proxy --> PMGR["Power Management\npmgr.c"]
    Proxy --> USB["USB Subsystem\nusb.c"]
```

The system provides the foundational communication layer that enables higher-level functionality such as the hypervisor tracing system [src/hv_exc.c:45-73](), kernel booting, and hardware debugging features.

Sources: [src/proxy.c:3-29](), [src/proxy.h:8-176](), [src/hv_exc.c:73]()

---

# Page: Proxy Protocol and Core Implementation

# Proxy Protocol and Core Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [src/dockchannel_uart.c](src/dockchannel_uart.c)
- [src/dockchannel_uart.h](src/dockchannel_uart.h)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/hv_vuart.c](src/hv_vuart.c)
- [src/iodev.c](src/iodev.c)
- [src/iodev.h](src/iodev.h)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/uart.c](src/uart.c)
- [src/uart.h](src/uart.h)
- [src/uart_regs.h](src/uart_regs.h)
- [src/uartproxy.c](src/uartproxy.c)
- [src/uartproxy.h](src/uartproxy.h)
- [src/usb.c](src/usb.c)
- [src/usb.h](src/usb.h)
- [src/usb_dwc3.c](src/usb_dwc3.c)
- [src/usb_dwc3.h](src/usb_dwc3.h)
- [src/usb_types.h](src/usb_types.h)

</details>



## Purpose and Scope

This document describes the proxy protocol and its core implementation in m1n1. The proxy system provides a UART/USB-based command interface that enables a host computer to remotely control and debug Apple Silicon hardware. This protocol serves as the foundation for memory access, function calls, hardware control, and hypervisor operations.

For information about the Python client tools, see [Python Client Tools (ProxyUtils)](). For hypervisor integration, see [Hypervisor Architecture]().

---

## Protocol Architecture

The proxy system consists of three layers: the UART/USB transport layer, the protocol message layer, and the command dispatch layer. The host computer runs Python client code that sends commands over a serial connection, while the m1n1 firmware processes these commands via the `proxy_process` dispatcher [src/proxy.c:34]().

### System Architecture

```mermaid
graph TB
    subgraph "Host System"
        PyScript["Python Scripts"]
        M1N1Proxy["M1N1Proxy<br/>proxyclient/m1n1/proxy.py"]
        UartIface["UartInterface<br/>proxyclient/m1n1/proxy.py"]
        Serial["Serial Device<br/>/dev/m1n1 or USB"]
    end
    
    subgraph "m1n1 Firmware"
        UartProxy["uartproxy_run<br/>src/uartproxy.c"]
        ProxyProcess["proxy_process<br/>src/proxy.c"]
        
        subgraph "Subsystems"
            Memory["Memory Access<br/>read/write ops"]
            System["System Control<br/>call, reboot, el*_call"]
            Hardware["Hardware<br/>PMGR, DART, Display"]
            Boot["Boot<br/>kboot operations"]
            HV["Hypervisor<br/>hv_* operations"]
            SMP["SMP<br/>CPU control"]
        end
    end
    
    PyScript --> M1N1Proxy
    M1N1Proxy --> UartIface
    UartIface --> Serial
    Serial --> UartProxy
    UartProxy --> ProxyProcess
    
    ProxyProcess --> Memory
    ProxyProcess --> System
    ProxyProcess --> Hardware
    ProxyProcess --> Boot
    ProxyProcess --> HV
    ProxyProcess --> SMP
```

**Sources:** [src/proxy.c:34-215](), [proxyclient/m1n1/proxy.py:113-176](), [src/uartproxy.c:125-220]()

---

## Message Format and Protocol Layer

### Request and Reply Structures

The proxy protocol uses fixed-size messages. All communication is encapsulated in checksummed packets.

**Request Structure (`ProxyRequest`):**
- Opcode: 64-bit operation identifier.
- Arguments: 6 × 64-bit parameters.
- Total: 56 bytes of data.

**Reply Structure (`ProxyReply`):**
- Opcode: 64-bit (echoed from request).
- Status: 64-bit signed status code.
- Return value: 64-bit result.
- Total: 24 bytes of data.

```mermaid
graph LR
    subgraph "ProxyRequest (56 bytes)"
        Opcode["opcode<br/>8 bytes"]
        Arg0["args[0]<br/>8 bytes"]
        Arg1["args[1]<br/>8 bytes"]
        Arg2["args[2]<br/>8 bytes"]
        Arg3["args[3]<br/>8 bytes"]
        Arg4["args[4]<br/>8 bytes"]
        Arg5["args[5]<br/>8 bytes"]
    end
    
    subgraph "ProxyReply (24 bytes)"
        ROpcode["opcode<br/>8 bytes"]
        Status["status<br/>8 bytes"]
        Retval["retval<br/>8 bytes"]
    end
    
    Opcode --> ROpcode
```

**Sources:** [src/proxy.h:183-192](), [proxyclient/m1n1/proxy.py:98-102](), [src/uartproxy.h:12-45]()

### UART Protocol Layer

The `UartInterface` class in Python and `uartproxy.c` in C implement the low-level protocol:

| Message Type | Opcode | Purpose |
|--------------|--------|---------|
| `REQ_NOP` | `0x00AA55FF` | No operation / feature negotiation [src/uartproxy.c:54]() |
| `REQ_PROXY` | `0x01AA55FF` | Standard proxy command [src/uartproxy.c:55]() |
| `REQ_MEMREAD` | `0x02AA55FF` | Bulk memory read [src/uartproxy.c:56]() |
| `REQ_MEMWRITE` | `0x03AA55FF` | Bulk memory write [src/uartproxy.c:57]() |
| `REQ_BOOT` | `0x04AA55FF` | Boot notification [src/uartproxy.c:58]() |
| `REQ_EVENT` | `0x05AA55FF` | Asynchronous event [src/uartproxy.c:59]() |

**Status Codes:**
- `ST_OK = 0` [src/uartproxy.c:61]()
- `ST_BADCMD = -1` [src/uartproxy.c:62]()
- `ST_CSUMERR = -4` [src/uartproxy.c:65]()

**Sources:** [src/uartproxy.c:54-65](), [proxyclient/m1n1/proxy.py:114-129]()

---

## Command Categories and Opcode Organization

Commands are organized into blocks by functionality.

| Range | Category | Description |
|-------|----------|-------------|
| 0x000 | System | Basic operations, function calls, chip ID [src/proxy.h:9-28]() |
| 0x100 | Register | Register/memory read/write/mask ops [src/proxy.h:30-53]() |
| 0x200 | Memory | Bulk memory (memcpy, memset) [src/proxy.h:55-62]() |
| 0x300 | Cache/MMU | Cache maintenance, MMU initialization [src/proxy.h:64-79]() |
| 0x500 | SMP | Multi-core CPU control and sync [src/proxy.h:84-94]() |
| 0x900 | IODEV | I/O device management and VUART [src/proxy.h:113-119]() |
| 0xc00 | Hypervisor| HV control, stage-2 mapping, tracing [src/proxy.h:130-146]() |
| 0xd00 | FB | Framebuffer and logo management [src/proxy.h:148-156]() |

**Sources:** [src/proxy.h:8-178]()

---

## Core Dispatcher Implementation

The `proxy_process` function routes incoming requests to handlers. It runs within m1n1 at EL2.

### Dispatcher Flow

```mermaid
graph TB
    Start["proxy_process entry"]
    SaveGuard["Save exc_guard state"]
    InitReply["Initialize reply<br/>status = S_OK<br/>retval = 0"]
    Switch["Switch on<br/>request.opcode"]
    
    Start --> SaveGuard
    SaveGuard --> InitReply
    InitReply --> Switch
    
    Switch --> System["System Commands<br/>P_CALL, P_REBOOT"]
    Switch --> Register["Register Ops<br/>P_WRITE64, P_READ32"]
    Switch --> HV["Hypervisor<br/>P_HV_INIT, P_HV_MAP"]
    
    System --> Barrier["DSB SY + ISB"]
    Register --> Barrier
    HV --> Barrier
    
    Barrier --> Restore["Restore exc_guard"]
    Restore --> Return["Return 0 or exit code"]
```

**Sources:** [src/proxy.c:34-41](), [src/proxy.c:616-620]()

### Exception Guard Management

The dispatcher manages `exc_guard` to protect against faults during memory access [src/proxy.c:36](). 

- `P_READ64` sets `exc_guard = GUARD_MARK` before the operation [src/proxy.c:145]().
- `P_WRITE64` sets `exc_guard = GUARD_SKIP` before the operation [src/proxy.c:128]().
- After the operation, the original guard state is restored [src/proxy.c:620]().

---

## I/O Device (iodev) Abstraction

m1n1 uses an `iodev` abstraction to provide a unified interface for different communication channels.

```mermaid
classDiagram
    class iodev {
        +iodev_ops *ops
        +spinlock_t lock
        +iodev_usage_t usage
        +void *opaque
    }
    class iodev_ops {
        +can_read()
        +can_write()
        +read()
        +write()
        +handle_events()
    }
    iodev --> iodev_ops
```

**Key Functions:**
- `iodev_register_device`: Adds a device to the global `iodevs` array [src/iodev.c:39-44]().
- `iodev_console_write`: Multiplexes output to all devices marked with `USAGE_CONSOLE` [src/iodev.c:166-259]().
- `iodev_handle_events`: Polls a specific device for events [src/iodev.c:261-278]().

**Sources:** [src/iodev.h:28-44](), [src/iodev.c:26-32]()

---

## USB DWC3 Controller and Virtual UART

The USB subsystem provides a high-speed alternative to physical UART using the DesignWare USB3 (DWC3) controller.

### USB Initialization and Data Flow

1. **PHY Bringup:** `usb_phy_bringup` enables power and configures the ATC PHY [src/usb.c:126-154]().
2. **Controller Init:** `usb_dwc3_init` configures endpoints, ring buffers, and descriptors [src/usb_dwc3.c:1255-1335]().
3. **CDC ACM:** The controller implements a Communication Device Class (CDC) interface [src/usb_dwc3.c:167-182]().

### Virtual UART (VUART)

The VUART allows the hypervisor to present a serial console to the guest while tunneling the data over the proxy protocol.

- `hv_map_vuart`: Sets up a virtual UART at a specific guest address and attaches it to an `iodev` [src/hv.h:73]().
- `hv_vuart_poll`: Forwards data between the virtual UART and the physical `iodev` [src/hv.h:72]().

**Sources:** [src/usb.c:126-173](), [src/usb_dwc3.c:96-136](), [src/hv.h:71-75]()

---

## Hypervisor Integration

The proxy protocol is used to handle guest exceptions that require host intervention.

### Guest Exception Proxying

When a guest triggers an exception that the hypervisor cannot handle locally, it calls `hv_exc_proxy` [src/hv_exc.c:112-140]().

1. **Rendezvous:** All CPUs are brought into the HV to ensure time consistency [src/hv_exc.c:56-57]().
2. **Notification:** A `REQ_BOOT` message containing `ExcInfo` and reason `EXCEPTION` is sent to the host [src/hv_exc.c:66-73]().
3. **Host Control:** The host uses standard proxy commands to inspect guest state and then returns `EXC_RET_HANDLED` to resume [src/hv_exc.c:76-83]().

**Sources:** [src/hv_exc.c:45-93](), [src/hv_exc.c:112-140](), [proxyclient/m1n1/proxy.py:83-97]()

---

# Page: Python Client Tools (ProxyUtils)

# Python Client Tools (ProxyUtils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/apple_regs.json](proxyclient/m1n1/apple_regs.json)
- [proxyclient/m1n1/arm_regs.json](proxyclient/m1n1/arm_regs.json)
- [proxyclient/m1n1/asm.py](proxyclient/m1n1/asm.py)
- [proxyclient/m1n1/constructutils.py](proxyclient/m1n1/constructutils.py)
- [proxyclient/m1n1/find_regs.py](proxyclient/m1n1/find_regs.py)
- [proxyclient/m1n1/fw/agx/handoff.py](proxyclient/m1n1/fw/agx/handoff.py)
- [proxyclient/m1n1/hostutils.py](proxyclient/m1n1/hostutils.py)
- [proxyclient/m1n1/hw/uat.py](proxyclient/m1n1/hw/uat.py)
- [proxyclient/m1n1/ishell.py](proxyclient/m1n1/ishell.py)
- [proxyclient/m1n1/ishell_ext.py](proxyclient/m1n1/ishell_ext.py)
- [proxyclient/m1n1/loadobjs.py](proxyclient/m1n1/loadobjs.py)
- [proxyclient/m1n1/proxyutils.py](proxyclient/m1n1/proxyutils.py)
- [proxyclient/m1n1/shell.py](proxyclient/m1n1/shell.py)
- [proxyclient/m1n1/sysreg.py](proxyclient/m1n1/sysreg.py)
- [proxyclient/m1n1/trace/agx.py](proxyclient/m1n1/trace/agx.py)
- [proxyclient/tools/ishell.py](proxyclient/tools/ishell.py)
- [proxyclient/tools/picocom-sec.sh](proxyclient/tools/picocom-sec.sh)
- [tests/python/test_proxyclient/test_m1n1/conftest.py](tests/python/test_proxyclient/test_m1n1/conftest.py)
- [tools/README.md](tools/README.md)
- [tools/reg2json.py](tools/reg2json.py)

</details>



## Purpose and Scope

This page documents the Python client tools that provide host-side control of the m1n1 firmware running on Apple Silicon hardware. The Python client implements three primary layers: `UartInterface` for serial communication, `M1N1Proxy` for proxy command execution, and `ProxyUtils` for high-level debugging and system manipulation utilities.

For information about the device-side proxy protocol implementation and command dispatcher, see [Proxy Protocol and Core Implementation](#5.1). For hypervisor-specific Python utilities, see [Python Hypervisor and Tracing Framework](#7.2).

## Architecture Overview

The Python client tools form a three-layer architecture that progressively abstracts the underlying serial communication protocol:

```mermaid
graph TB
    subgraph "Host_Python_Environment"
        [Scripts] -- "Uses" --> [PU]
        [PU] -- "Uses" --> [Proxy]
        [Proxy] -- "Uses" --> [UART]
    end
    
    subgraph "Serial_Connection"
        [Serial_Dev]
    end
    
    subgraph "m1n1_Device"
        [UARTProxy] -- "Calls" --> [ProxyProc]
    end
    
    [Scripts] -- "User Scripts" --> [PU]
    [PU] -- "ProxyUtils" --> [Proxy]
    [Proxy] -- "M1N1Proxy" --> [UART]
    [UART] -- "UartInterface" <-->|"Binary protocol"| [Serial_Dev]
    [Serial_Dev] <-->|"Commands & Replies"| [UARTProxy]
    [UARTProxy] -- "uartproxy_run()" --> [ProxyProc]
    [ProxyProc] -- "proxy_process()" --> [Subsystems]
    
    [PU] -.provides.-> [Heap]
    [PU] -.provides.-> [LazyADT]
    [PU] -.provides.-> [RegMon]
```

**Sources:** [proxyclient/m1n1/proxy.py:1-1703](), [proxyclient/m1n1/proxyutils.py:1-574]()

## UART Communication Layer

### UartInterface Class

The `UartInterface` class implements the low-level serial protocol for communication with m1n1. It handles command framing, checksumming, and event processing.

| Component | Purpose |
|-----------|---------|
| Command structure | 56-byte fixed format with opcode, payload, and checksum [proxyclient/m1n1/proxy.py:98-111]() |
| Reply structure | 36-byte fixed format with status, return value, and checksum [proxyclient/m1n1/proxy.py:113-121]() |
| Event mechanism | 8-byte header plus variable data for asynchronous events [proxyclient/m1n1/proxy.py:123-133]() |
| Boot handling | Special processing for device boot/reboot sequences [proxyclient/m1n1/proxy.py:255-275]() |

```mermaid
graph LR
    subgraph "Command_Flow"
        [CMD] -- "cmd()" --> [REQ]
        [REQ] --> [UART_DEV]
        [UART_DEV] --> [RESP]
        [RESP] -- "reply()" --> [REPLY]
    end
    
    subgraph "Protocol_Entities"
        [REQ] -- "ProxyRequest" --> [56_bytes]
        [RESP] -- "ProxyReply" --> [36_bytes]
        [EVT] -- "Event" --> [Variable_Size]
    end
    
    [UART_DEV] -.async.-> [EVT]
    [EVT] --> [HANDLER]
```

**Sources:** [proxyclient/m1n1/proxy.py:113-426]()

### Memory Transfer Operations

The `UartInterface` provides optimized memory read/write operations with optional checksum verification:

| Method | Purpose | Features |
|--------|---------|----------|
| `writemem()` | Write memory block | Progress indication, chunked transfer, optional checksums [proxyclient/m1n1/proxy.py:380-406]() |
| `readmem()` | Read memory block | Checksum verification, sentinel validation [proxyclient/m1n1/proxy.py:408-428]() |
| `readstruct()` | Read structured data | Uses construct library for parsing [proxyclient/m1n1/proxy.py:440-442]() |

**Sources:** [proxyclient/m1n1/proxy.py:380-442]()

## Proxy Command Interface

### M1N1Proxy Class

The `M1N1Proxy` class provides a typed Python interface to all proxy commands supported by the m1n1 firmware. Each proxy command is exposed as a method with appropriate parameter validation.

**Command Categories:**

| Opcode Range | Category | Examples |
|--------------|----------|----------|
| 0x000-0x0ff | System control | `call()`, `reboot()`, `el1_call()` [proxyclient/m1n1/proxy.py:475-520]() |
| 0x100-0x1ff | Register access | `read32()`, `write64()`, `mask32()` [proxyclient/m1n1/proxy.py:776-887]() |
| 0x200-0x2ff | Memory operations | `memcpy64()`, `memset32()` [proxyclient/m1n1/proxy.py:889-950]() |
| 0x300-0x3ff | Cache/MMU operations | `dc_cvac()`, `ic_ivau()`, `mmu_init()` [proxyclient/m1n1/proxy.py:952-1020]() |
| 0x500-0x5ff | SMP operations | `smp_start_secondaries()`, `smp_call()` [proxyclient/m1n1/proxy.py:1050-1100]() |
| 0x600-0x6ff | Memory allocation | `malloc()`, `memalign()`, `free()` [proxyclient/m1n1/proxy.py:1102-1140]() |

**Sources:** [proxyclient/m1n1/proxy.py:475-1180]()

### Automatic String and Buffer Handling

The `request()` method automatically handles string and buffer arguments by allocating heap memory and performing the necessary transfers [proxyclient/m1n1/proxy.py:677-698]().

```mermaid
graph TB
    [CALL] -- "Method call" --> [CHECK]
    [CHECK] -- "str" --> [STR]
    [CHECK] -- "bytes" --> [BYTES]
    [CHECK] -- "int" --> [INT]
    
    [STR] -- "Encode UTF-8" --> [ALLOC]
    [BYTES] -- "Raw" --> [ALLOC]
    
    [ALLOC] -- "heapblock_alloc()" --> [WRITE]
    [WRITE] -- "writemem()" --> [SEND]
    [SEND] -- "Send pointer" --> [EXEC]
    [EXEC] -- "proxyreq()" --> [FREE]
```

**Sources:** [proxyclient/m1n1/proxy.py:677-698]()

## High-Level Utilities

### ProxyUtils Class

The `ProxyUtils` class builds on `M1N1Proxy` to provide high-level debugging and system manipulation utilities. It manages heap memory, provides code execution facilities, and offers convenient system register access [proxyclient/m1n1/proxyutils.py:41-130]().

**Memory Management:**
`ProxyUtils` provides a Python-managed heap that coexists with m1n1's heap by allocating 128MB above the m1n1 heap base [proxyclient/m1n1/proxyutils.py:56-75](). It utilizes the `Heap` class from `m1n1.malloc` [proxyclient/m1n1/proxyutils.py:11]().

**Code Execution and JIT:**
The `exec()` method allows executing instructions or assembly strings across different exception levels (`el0`, `el1`, `el2`, `gl1`, `gl2`) [proxyclient/m1n1/proxyutils.py:186-233](). It uses `ARMAsm` for JIT compilation of assembly strings [proxyclient/m1n1/proxyutils.py:6]().

### Assembly JIT (ARMAsm)

The `ARMAsm` class provides a wrapper around the cross-compilation toolchain to assemble AArch64 code snippets on the fly [proxyclient/m1n1/asm.py:77-86]().

| Step | Implementation |
|------|----------------|
| Header/Footer | Wraps source in `.text` and `.pool` sections [proxyclient/m1n1/asm.py:78-85]() |
| Sysreg Support | Replaces register names with encoded equivalents using `sysreg_fwd` [proxyclient/m1n1/asm.py:26-27]() |
| Compilation | Calls `CC`, `LD`, and `OBJCOPY` to produce binary data [proxyclient/m1n1/asm.py:40-42]() |
| Symbol Lookup | Parses `NM` output to populate Python object attributes with addresses [proxyclient/m1n1/asm.py:43-53]() |

**Sources:** [proxyclient/m1n1/asm.py:11-86](), [proxyclient/m1n1/sysreg.py:1-62]()

### Register Monitoring (RegMonitor)

The `RegMonitor` class tracks changes in MMIO register ranges by periodic polling [proxyclient/m1n1/proxyutils.py:446-505]().

- `add(start, size, name)`: Registers a memory range to monitor [proxyclient/m1n1/proxyutils.py:456-461]().
- `poll()`: Reads current values and compares them against the previous state using `chexdiff32()` [proxyclient/m1n1/proxyutils.py:470-505]().

**Sources:** [proxyclient/m1n1/proxyutils.py:446-505](), [proxyclient/m1n1/utils.py:56-106]()

### LinkedProgram Utility

The `LinkedProgram` class facilitates loading compiled C objects into m1n1 memory and calling their functions from Python [proxyclient/m1n1/loadobjs.py:28-180]().

- `load_obj()`: Links an object file against m1n1 symbols and uploads it [proxyclient/m1n1/loadobjs.py:83-113]().
- `load_inline_c()`: Compiles a string of C code and loads it [proxyclient/m1n1/loadobjs.py:157-166]().
- `_wrap_call_to()`: Automatically wraps ELF symbols into Python-callable functions that handle argument copying to the target heap [proxyclient/m1n1/loadobjs.py:145-149]().

**Sources:** [proxyclient/m1n1/loadobjs.py:28-180]()

## Interactive Shell Environment

m1n1 provides a rich interactive shell based on `code.InteractiveConsole` with history and tab completion [proxyclient/m1n1/shell.py:15-61]().

| Feature | Implementation |
|---------|----------------|
| Display Hook | Automatically formats integers as hex and calls callable objects [proxyclient/m1n1/shell.py:135-142]() |
| Namespace | Injects `p` (proxy), `u` (utils), `sysreg`, and `iface` into the local scope [proxyclient/m1n1/shell.py:150-174]() |
| Command Help | Dynamically generates help documentation from function signatures and docstrings [proxyclient/m1n1/shell.py:80-128]() |
| Polling | Executes `mon.poll()` and SIMD state updates between shell commands [proxyclient/m1n1/shell.py:49-58]() |

**Sources:** [proxyclient/m1n1/shell.py:1-215]()

## Host Utilities and Tracing

### Register Maps and Construct Integration

m1n1 uses the `construct` library to define hardware registers and firmware structures. The `ConstructClassBase` provides a reloadable wrapper for these definitions [proxyclient/m1n1/constructutils.py:189-217]().

```mermaid
graph TB
    subgraph "Tracing_Logic"
        [Tracer] -- "uses" --> [RegMap]
        [RegMap] -- "decodes" --> [ConstructClass]
    end
    
    [Tracer] -- "evt_rw()" --> [RegCache]
    [RegCache] -- "update()" --> [Cache_Dict]
    
    [RegMap] -- "lookup_addr()" --> [Field_Info]
    [Field_Info] -- "parse()" --> [Human_Readable]
```

**Sources:** [proxyclient/m1n1/constructutils.py:189-217]()

### UAT (Unified Address Translation) Tools

For debugging hardware that uses ARMv8 page tables (like the AGX GPU), m1n1 provides `UatStream` and `UatAccessor` [proxyclient/m1n1/hw/uat.py:136-242]().

- `UatAccessor`: Translates virtual addresses via `iotranslate` and performs proxy memory operations [proxyclient/m1n1/hw/uat.py:136-168]().
- `UatStream`: Implements a file-like interface over GPU virtual memory, handling non-contiguous physical pages transparently [proxyclient/m1n1/hw/uat.py:169-242]().

**Sources:** [proxyclient/m1n1/hw/uat.py:1-242]()

### AGX Tracer Integration

The `ChannelTracer` utilizes `ProxyUtils.RegMonitor` logic to poll GPU firmware rings and decode messages using the `construct` framework [proxyclient/m1n1/trace/agx.py:78-204](). It uses `UatStream` to read message data from GPU memory [proxyclient/m1n1/trace/agx.py:172-173]().

**Sources:** [proxyclient/m1n1/trace/agx.py:14-204](), [proxyclient/m1n1/hw/uat.py:169-242]()

---

# Page: Exception and Interrupt Handling

# Exception and Interrupt Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aic.c](src/aic.c)
- [src/aic.h](src/aic.h)
- [src/aic_regs.h](src/aic_regs.h)
- [src/chickens.c](src/chickens.c)
- [src/cpu_regs.h](src/cpu_regs.h)
- [src/exception.c](src/exception.c)
- [src/exception.h](src/exception.h)
- [src/exception_asm.S](src/exception_asm.S)
- [src/gxf.c](src/gxf.c)
- [src/gxf.h](src/gxf.h)
- [src/gxf_asm.S](src/gxf_asm.S)
- [src/hv_aic.c](src/hv_aic.c)
- [src/hv_asm.S](src/hv_asm.S)
- [src/hv_wdt.c](src/hv_wdt.c)
- [src/wdt.c](src/wdt.c)
- [src/wdt.h](src/wdt.h)
- [tools/gen_reg_include.py](tools/gen_reg_include.py)

</details>



This document describes the exception and interrupt handling mechanisms in m1n1. It covers how CPU exceptions, hardware interrupts, and system errors are captured, processed, and recovered from in the normal m1n1 bootloader context. For information about hypervisor-specific exception handling, see the Hypervisor Core documentation.

## Overview

m1n1's exception handling system provides a framework for managing various types of CPU exceptions and hardware interrupts on Apple Silicon. It includes mechanisms for:

- Setting up exception vectors at different privilege levels (EL0, EL1, EL2, EL3).
- Processing synchronous exceptions, IRQs, FIQs, and system errors (SError).
- Exception recovery through configurable guard mechanisms (`exc_guard`).
- Support for Apple-specific Guarded Execution (GXF) and Guard Levels (GL1/GL2).
- Management of the Apple Interrupt Controller (AIC) and Watchdog (WDT).

```mermaid
flowchart TD
    subgraph "Exception Types"
        SYNC["Synchronous Exception"]
        IRQ["Interrupt Request (IRQ)"]
        FIQ["Fast Interrupt Request (FIQ)"]
        SERR["System Error (SError)"]
    end

    subgraph "Handler Functions (src/exception.c)"
        exc_sync["exc_sync()"]
        exc_irq["exc_irq()"]
        exc_fiq["exc_fiq()"]
        exc_serr["exc_serr()"]
    end

    subgraph "Exception Controls"
        GUARD["exc_guard (enum exc_guard_t)"]
        VBAR["VBAR_ELx Registers"]
        HCR["HCR_EL2 Register"]
    end

    SYNC --> exc_sync
    IRQ --> exc_irq
    FIQ --> exc_fiq
    SERR --> exc_serr

    exc_init["exception_initialize()"] --> VBAR
    exc_init --> HCR
    
    exc_sync --> GUARD
    exc_serr --> GUARD
```

Sources: [src/exception.c:21-23](), [src/exception.c:126-178](), [src/exception.h:15-22]()

## Exception Architecture

The exception handling system utilizes a layered approach with assembly-level entry points that preserve state before calling C-language handlers.

```mermaid
flowchart TD
    subgraph "Exception Vector Table (src/exception_asm.S)"
        VT["_vectors_start"] --> SP0_SYNC["_v_sp0_sync"]
        VT --> SP0_IRQ["_v_sp0_irq"]
        VT --> SP0_FIQ["_v_sp0_fiq"]
        VT --> SP0_SERR["_v_sp0_serr"]
    end

    subgraph "Assembly Logic"
        SP0_SYNC --> EXC_ENTRY["_exc_entry (Save Regs)"]
        SP0_IRQ --> EXC_ENTRY
        SP0_FIQ --> EXC_ENTRY
        SP0_SERR --> EXC_ENTRY
    end

    subgraph "C Handlers (src/exception.c)"
        EXC_ENTRY --> C_SYNC["exc_sync(ctx)"]
        EXC_ENTRY --> C_IRQ["exc_irq(ctx)"]
        EXC_ENTRY --> C_FIQ["exc_fiq(ctx)"]
        EXC_ENTRY --> C_SERR["exc_serr(ctx)"]
    end

    subgraph "Return Path"
        C_SYNC --> EXC_RETURN["_exc_return (Restore Regs)"]
        C_IRQ --> EXC_RETURN
        C_FIQ --> EXC_RETURN
        C_SERR --> EXC_RETURN
        EXC_RETURN --> ERET["eret"]
    end
```

Sources: [src/exception_asm.S:13-97](), [src/exception.h:24-38]()

## Initialization and Setup

The system is initialized via `exception_initialize()`, which configures the Vector Base Address Register (`VBAR_ELx`) based on the current exception level [src/exception.c:126-132]().

### Key Initialization Steps:
1. **Vector Setup**: Sets `VBAR_EL3` or `VBAR_EL1` to point to `_vectors_start` [src/exception.c:128-131]().
2. **FIQ Suppression**: Clears timer control registers (`CNTP_CTL_EL0`, `CNTV_CTL_EL0`) and IPI pending bits [src/exception.c:134-143](). On chips with `fast_ipi` support, it also clears `SYS_IMP_APL_PMCR0` and the IPI status register `SYS_IMP_APL_IPI_SR_EL1` [src/exception.c:140-143]().
3. **Interrupt Masking**: Enables SError, IRQ, and FIQ on the boot CPU by clearing `DAIF` bits [src/exception.c:157-158](). Secondary CPUs have IRQ/FIQ disabled initially [src/exception.c:160]().
4. **Hypervisor Config**: If in EL2, it sets up `HCR_EL2` with API/APK (Pointer Authentication), `E2H` (Enhanced EL2), `TGE` (Trap General Exceptions), and forwarding for IRQ/FIQ/SError (`AMO`, `IMO`, `FMO`) [src/exception.c:162-177]().

Sources: [src/exception.c:126-178](), [src/chickens.c:66-76]()

## Exception Levels and Transitions

m1n1 can transition between exception levels for specific tasks using "call" thunks defined in assembly.

- **`el0_call`**: Transitions to EL0 to execute a function using `el0_stack`. It captures PSTATE, sets `SPSR_EL1`, and configures `ELR_EL1` to a thunk before executing `eret` [src/exception_asm.S:99-138]().
- **`el1_call`**: Transitions to EL1. If currently in EL2, it may temporarily disable `HCR_EL2.TGE` to allow EL1 execution and sets `SPSR_EL1` to EL1h mode [src/exception_asm.S:158-198]().
- **`el3_call`**: Triggers an `smc 42` to enter EL3 [src/exception_asm.S:260-264]().

### Guarded Execution (GXF)
On supported Apple Silicon chips (starting with M1), m1n1 handles **Guarded Levels (GL1/GL2)**. This is a proprietary extension where the CPU runs in a "guarded" state with restricted permissions, often used in conjunction with SPRR (Permission Restriction Registers).

- **`gxf_init`**: Allocates 16KB stacks for GL1/GL2 for each CPU and initializes the GXF context [src/gxf.c:19-29]().
- **`gl1_call` / `gl2_call`**: Wrappers that enable GXF and SPRR configurations before calling `gxf_enter` [src/gxf.c:72-117]().
- **`gxf_enter`**: Uses the `genter` instruction to enter guarded mode [src/gxf_asm.S:34-36]().
- **`in_gl12`**: Checks `SYS_IMP_APL_GXF_STATUS_EL1` bit `GXF_STATUS_GUARDED` to determine if the CPU is currently in a guarded state [src/gxf.c:42-48]().

Sources: [src/gxf.c:1-117](), [src/gxf_asm.S:1-94](), [src/exception.c:105-124](), [src/cpu_regs.h:12-20]()

## Interrupt and Error Handling

### Apple Interrupt Controller (AIC)
The AIC manages hardware interrupts and Inter-Processor Interrupts (IPI). m1n1 supports AIC versions 1, 2, and 3, handling the architectural differences via a `struct aic` abstraction [src/aic.c:12-45]().

- **`aic_init`**: Locates the AIC node in the Apple Device Tree (ADT) at `/arm-io/aic`, identifies the version (compatible strings `aic,1`, `aic,2`, or `aic,3`), and maps the base register address [src/aic.c:149-190]().
- **`aic_ack`**: Reads the `event` register (e.g., `AIC_EVENT` 0x2004) to identify the pending interrupt. The value encodes the Die ID, Event Type (HW or IPI), and the IRQ Number [src/aic.c:209-212](), [src/aic_regs.h:46-48]().
- **`aic_set_sw`**: Manually triggers software interrupts by writing to `sw_set` or `sw_clr` registers [src/aic.c:192-202]().
- **Hypervisor Integration**: The hypervisor can trace AIC events by hooking the `event` register access using `hv_map_hook` [src/hv_aic.c:89-92]().

### Watchdog (WDT)
m1n1 manages the Apple Watchdog to prevent unexpected resets during boot or to force a reboot.

- **`wdt_disable`**: Locates `/arm-io/wdt` in the ADT. It disables the primary watchdog by writing 0 to `WDT_CTL`. If the `wdt-version` is 2 or 3, it also disables the secondary watchdog [src/wdt.c:14-49]().
- **`wdt_reboot`**: Forces a system reset by setting `WDT_ALARM` to a non-zero value, resetting `WDT_COUNT` to 0, and writing 4 to `WDT_CTL` [src/wdt.c:51-59]().

Sources: [src/aic.c:1-213](), [src/aic_regs.h:1-59](), [src/wdt.c:1-60](), [src/hv_aic.c:27-55]()

## Recovery and Diagnostics

### Exception Guard Mechanism
The `exc_guard` variable (of type `enum exc_guard_t`) allows m1n1 to survive exceptions during sensitive operations (like probing memory or registers).

- **`GUARD_SKIP`**: Increments the Exception Link Register (`ELR`) by 4 to skip the faulting instruction [src/exception.c:323-326]().
- **`GUARD_MARK`**: Sets the target register `x0` to the sentinel value `0xdeadbeefdeadbeef` and skips the instruction [src/exception.c:327-333]().
- **`GUARD_RETURN`**: Forces an immediate return from the function where the exception occurred by setting `ELR` to the value in `x30` (link register) [src/exception.c:334-338]().

### Diagnostics
When an unhandled exception occurs, `print_regs()` provides a detailed dump for debugging:

- **Registers**: Full dump of `x0` through `x30` [src/exception.c:200-207]().
- **System State**: MPIDR (CPU ID), PC (ELR), SP, and SPSR (Saved Program Status Register) [src/exception.c:196-218]().
- **Syndrome**: ESR (Exception Syndrome Register) decoded using the `ec_table` which maps hex codes to human-readable strings like "data abort", "instruction abort", or "SError" [src/exception.c:45-87](), [src/exception.c:224-225]().
- **Faults**: FAR (Fault Address Register) indicating the address that triggered a memory fault [src/exception.c:222]().
- **Apple-specific status**: L2 Cache error status (`SYS_IMP_APL_L2C_ERR_STS`), address, and info registers are printed to help diagnose hardware-level memory errors [src/exception.c:227-230]().

Sources: [src/exception.c:185-233](), [src/exception.h:15-22](), [src/exception.c:317-345]()

---

# Page: Hypervisor Architecture

# Hypervisor Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/hv/__init__.py](proxyclient/m1n1/hv/__init__.py)
- [proxyclient/m1n1/hv/types.py](proxyclient/m1n1/hv/types.py)
- [proxyclient/m1n1/hv/virtio.py](proxyclient/m1n1/hv/virtio.py)
- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [proxyclient/m1n1/tgtypes.py](proxyclient/m1n1/tgtypes.py)
- [proxyclient/tools/chainload.py](proxyclient/tools/chainload.py)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/uartproxy.h](src/uartproxy.h)

</details>



## Purpose and Scope

This document describes m1n1's hypervisor architecture, which enables running a guest operating system (macOS or Linux) under EL2 supervision. The hypervisor provides Stage-2 memory translation, MMIO tracing, exception interception, and debugging capabilities. For details about the boot sequence that leads to hypervisor initialization, see [Boot Entry Point and Main Flow](#3.1). For information about the Python client tools that control the hypervisor, see [Python Hypervisor and Tracing Framework](#7.2).

## Architecture Overview

m1n1's hypervisor is split between a C implementation running at EL2 on the device and a Python framework running on the host. The C code handles low-level virtualization (exception handling, page tables, guest entry/exit), while Python provides high-level control, tracing, and analysis.

```mermaid
graph TB
    subgraph "Host System (Python)"
        HV_Py["HV Class<br/>proxyclient/m1n1/hv/__init__.py"]
        Tracer["Tracer Framework<br/>proxyclient/m1n1/hv/types.py"]
    end
    
    subgraph "Device - EL2 Hypervisor (C)"
        hv_init["hv_init()<br/>src/hv.c"]
        hv_start["hv_start()<br/>src/hv.c"]
        hv_exc["hv_exc_proxy()<br/>src/hv_exc.c"]
        hv_pt["hv_pt_init()<br/>src/hv_vm.c"]
        hv_enter["hv_enter_guest()<br/>src/hv.c"]
    end
    
    subgraph "Guest VM - EL1"
        Guest["Guest OS<br/>macOS/Linux"]
    end
    
    HV_Py -->|"P_HV_* ProxyOps"| hv_init
    HV_Py -->|"P_HV_START"| hv_start
    
    hv_init --> hv_pt
    hv_start --> hv_enter
    hv_enter --> Guest
    Guest -->|"Exception"| hv_exc
    hv_exc -->|"uartproxy_run()"| HV_Py
    
    hv_pt --> Guest
```

**Sources:** [src/hv.c:56-108](), [src/hv_exc.c:112-140](), [src/hv_vm.c:117-140](), [proxyclient/m1n1/hv/__init__.py:21-116]()

## Core Hypervisor Components

### Initialization and Entry

The hypervisor initialization sequence configures EL2 system registers and prepares the virtualization environment.

| Function | Location | Purpose |
|----------|----------|---------|
| `hv_init()` | [src/hv.c:56-108]() | Initialize HCR_EL2, VTCR_EL2, and timers |
| `hv_pt_init()` | [src/hv_vm.c:117-140]() | Create Stage-2 page tables for guest isolation |
| `hv_start()` | [src/hv.c:115-192]() | Launch guest on primary CPU |
| `hv_start_secondary()` | [src/hv.c:238-255]() | Launch guest on secondary CPUs |

**HCR_EL2 Configuration:**
The hypervisor sets up `HCR_EL2` with flags such as `HCR_VM` (Stage 2 enable), `HCR_RW` (64-bit guest), and `HCR_E2H` (Virtualization Host Extensions) [src/hv.c:71-77]().

**Sources:** [src/hv.c:56-192](), [src/hv_vm.c:117-140]()

### Exception Handling

The hypervisor intercepts guest exceptions at EL2. Fast-path traps (like certain MSRs) are handled in C, while others are forwarded to the Python host via the proxy.

```mermaid
graph TB
    Guest["Guest OS"]
    Trap["EL2 Exception Vector"]
    C_Handler["hv_exc_proxy()<br/>src/hv_exc.c"]
    Proxy["uartproxy_run()<br/>src/hv_exc.c:73"]
    Host["Python HV Handler"]

    Guest --> Trap
    Trap --> C_Handler
    C_Handler --> Proxy
    Proxy --> Host
```

**Sources:** [src/hv_exc.c:45-93](), [src/hv_exc.c:112-140](), [src/uartproxy.h:10-28]()

### System Register Trapping

The hypervisor traps and emulates specific system registers to virtualize hardware or provide debugging info. This is primarily handled in `hv_handle_msr_unlocked()` [src/hv_exc.c:200-332]() and `hv_handle_msr()` [src/hv_exc.c:334-383](). It uses a `MSR_REDIRECTS` map in Python to track EL1 to EL12 register mappings [proxyclient/m1n1/hv/__init__.py:41-72]().

**Sources:** [src/hv_exc.c:200-383](), [proxyclient/m1n1/hv/__init__.py:41-72]()

## Stage-2 Memory Translation

The hypervisor implements a multi-level page table structure for Stage-2 (IPA → PA) translation with 16KB pages [src/hv_vm.c:86-113]().

### Page Table Structure

| Level | Granularity | Details |
|-------|-------------|---------|
| L1 | 64GB+ | Optional level for >36-bit PA [src/hv_vm.c:110-112]() |
| L2 | 32MB | Block mappings [src/hv_vm.c:93-95]() |
| L3 | 16KB | Standard page mappings [src/hv_vm.c:89-91]() |
| L4 | 4-byte | Software-only sub-page granularity for MMIO hooks [src/hv_vm.c:97-103]() |

**Sources:** [src/hv_vm.c:86-113](), [src/hv_vm.c:142-162]()

### Memory Mapping Functions

- `hv_map_hw()`: Maps Guest IPA directly to Physical PA [src/hv_vm.c:375-378]().
- `hv_map_sw()`: Creates software-managed mappings [src/hv_vm.c:380-383]().
- `hv_map_hook()`: Installs a C callback for memory access [src/hv_vm.c:385-388]().

**Sources:** [src/hv_vm.c:306-388]()

## CPU Management and Synchronization

The hypervisor uses a "Big Hypervisor Lock" (`bhl`) to synchronize access between multiple guest CPUs [src/hv.c:18]().

| Feature | Description |
|---------|-------------|
| **Rendezvous** | `hv_rendezvous()` ensures all CPUs exit to HV before proceeding [src/hv.c:264-285](). |
| **CPU Switching** | `hv_switch_cpu()` allows the host to target specific cores [src/hv.c:287-297](). |
| **Time Stealing** | `stolen_time` tracks time spent in HV to hide it from guest timers [src/hv_exc.c:36-83](). |

**Sources:** [src/hv.c:18-35](), [src/hv.c:264-297](), [src/hv_exc.c:36-83]()

## Python Hypervisor Framework

The Python `HV` class provides the high-level interface for managing the guest VM and tracing MMIO.

### Key Capabilities

- **Memory Management**: Methods like `map_hw()`, `map_sw()`, and `map_hook()` wrap the proxy commands [proxyclient/m1n1/hv/__init__.py:155-199]().
- **Tracing**: The `Tracer` framework allows monitoring MMIO via software hooks and defined `TraceMode` levels (e.g., `SYNC`, `ASYNC`, `UNBUF`) [proxyclient/m1n1/hv/types.py:50-62]().
- **GDB Integration**: Includes a GDB server for remote debugging of the guest [proxyclient/m1n1/hv/__init__.py:14]().

**Sources:** [proxyclient/m1n1/hv/__init__.py:1-116](), [proxyclient/m1n1/hv/types.py:1-62]()

## Sub-Pages and Details

For deeper technical implementation details, see the following child pages:

- [Hypervisor Core (C Implementation)](#7.1) — Detailed breakdown of `hv_init`, `hv_pt_init`, and exception vectors.
- [Python Hypervisor and Tracing Framework](#7.2) — Detailed breakdown of the `HV` class and MMIO tracing scripts.

**Sources:** [src/hv.c](), [proxyclient/m1n1/hv/__init__.py]()

---

# Page: Hypervisor Core (C Implementation)

# Hypervisor Core (C Implementation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [src/aic.c](src/aic.c)
- [src/aic.h](src/aic.h)
- [src/aic_regs.h](src/aic_regs.h)
- [src/dcp/parser.c](src/dcp/parser.c)
- [src/dcp/parser.h](src/dcp/parser.h)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_aic.c](src/hv_aic.c)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_virtio.c](src/hv_virtio.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/hv_wdt.c](src/hv_wdt.c)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/ringbuffer.c](src/ringbuffer.c)
- [src/ringbuffer.h](src/ringbuffer.h)
- [src/uartproxy.h](src/uartproxy.h)

</details>



This document details the C-side implementation of the m1n1 hypervisor, covering initialization, guest entry/exit mechanisms, stage-2 page table management, address translation, and exception handling. The hypervisor runs at EL2 and uses ARM's virtualization extensions to trap and emulate guest operations.

The C implementation works in conjunction with the Python-side hypervisor framework (see page 7.2) to provide full system virtualization with debugging and tracing capabilities. The hypervisor uses stage-2 translation to intercept memory accesses and provides hooks for MMIO emulation and monitoring.

Sources: [src/hv.c:1-396](), [src/hv.h:1-124](), [src/hv_exc.c:1-596](), [src/hv_vm.c:1-1293]()

## Hypervisor Initialization

The hypervisor is initialized through `hv_init` [src/hv.c:56-108]() before starting the guest. Initialization configures the virtualization hardware, sets up page tables, and prepares the system for guest execution.

### Initialization Sequence

```mermaid
flowchart TD
    A["hv_init()"] --> B["pcie_shutdown()"]
    B --> C["Wake/quiesce display"]
    C --> D["smp_start_secondaries()"]
    D --> E["smp_set_wfe_mode(true)"]
    E --> F["hv_wdt_init()"]
    F --> G["hv_pt_init()"]
    
    G --> H["Configure HCR_EL2"]
    H --> I["Set VBAR_EL12 = 0"]
    I --> J["Compute hv_tick_interval"]
    J --> K["Check for ECV support"]
    K --> L["Configure CNTHCTL_EL2"]
    L --> M["Reset WFI mode"]
    M --> N["Flush TLBs"]
```

Sources: [src/hv.c:56-108](), [src/hv_vm.c:117-140]()

### HCR_EL2 Configuration

The Hypervisor Configuration Register is set to enable key virtualization features:

| Flag | Purpose |
|------|---------|
| `HCR_API` | Allow PAuth instructions in guest |
| `HCR_APK` | Allow PAuth key register access |
| `HCR_TEA` | Trap external aborts to EL2 |
| `HCR_E2H` | Enable VHE (Virtualization Host Extensions) |
| `HCR_RW` | Guest runs in AArch64 mode |
| `HCR_AMO` | Trap SError exceptions |
| `HCR_VM` | Enable stage 2 translation |

Sources: [src/hv.c:71-77]()

### Timer Configuration and ECV Support

The hypervisor detects and configures Enhanced Counter Virtualization (ECV) if available via `ID_AA64MMFR0_EL1` [src/hv.c:85-86]():

```mermaid
flowchart TD
    A["Check ID_AA64MMFR0_EL1"] --> B{"ECV supported?"}
    B -->|"Yes"| C["Enable EL1NVVCT, EL1NVPCT"]
    C --> D["Enable EL1TVT, EL1PCTEN"]
    D --> E["Set slow tick rate"]
    
    B -->|"No"| F["Enable EL1PTEN, EL1PCTEN"]
    F --> G["Use normal tick rate"]
    
    E --> H["Compute hv_tick_interval"]
    G --> H
```

Sources: [src/hv.c:85-98]()

## Guest Entry and Exit

The hypervisor provides mechanisms to enter and exit guest execution on each CPU. The primary CPU uses `hv_start` [src/hv.c:115-192]() while secondary CPUs use `hv_start_secondary` [src/hv.c:236-253]().

### Primary CPU Entry

```mermaid
sequenceDiagram
    participant Host as "Host Code"
    participant HV as "hv_start()"
    participant ASM as "hv_enter_guest"
    participant Guest as "Guest Entry Point"
    
    Host->>HV: hv_start(entry, regs)
    HV->>HV: Initialize state
    HV->>HV: Set VBAR_EL1
    HV->>HV: Configure GXF if enabled
    HV->>HV: Save secondary info
    HV->>HV: Arm tick timer
    HV->>ASM: hv_enter_guest(x0-x3, entry)
    ASM->>Guest: ERET to guest
    
    Note over Guest: Guest executes...
    
    Guest->>ASM: Exception occurs
    ASM->>HV: Return from hv_enter_guest
    HV->>HV: Stop watchdog
    HV->>HV: Wait for secondaries
```

Sources: [src/hv.c:115-192]()

### Secondary CPU Initialization and Entry

Secondary CPUs are initialized with a snapshot of the primary CPU's hypervisor state stored in `hv_secondary_info` [src/hv.c:54]():

```mermaid
flowchart TD
    A["hv_start_secondary(cpu, entry, regs)"] --> B["mmu_init_secondary(cpu)"]
    B --> C["smp_call4(cpu, hv_init_secondary)"]
    
    subgraph "On Target CPU"
        D["hv_init_secondary()"] --> E["gxf_init()"]
        E --> F["Set VBAR_EL1"]
        F --> G["Copy HCR_EL2"]
        G --> H["Copy VTCR_EL2, VTTBR_EL2"]
        H --> I["Copy other system regs"]
        I --> J["Configure GXF if enabled"]
        J --> K["hv_arm_tick(true)"]
    end
    
    C --> D
    K --> L["smp_wait(cpu)"]
    L --> M["Mark CPU as started"]
    M --> N["smp_call4(cpu, hv_enter_secondary)"]
    
    subgraph "Guest Entry"
        O["hv_enter_secondary()"] --> P["hv_enter_guest()"]
    end
    
    N --> O
```

Sources: [src/hv.c:194-230](), [src/hv.c:236-253]()

### Guest Exit Mechanism

Guest exit can be triggered explicitly by setting `hv_should_exit` [src/hv.c:32]():

```mermaid
flowchart TD
    A["hv_exit_cpu(cpu)"] --> B["Set hv_should_exit[cpu] = true"]
    
    C["hv_maybe_exit()"] --> D{"Check hv_should_exit[smp_id()]"}
    D -->|"True"| E["hv_exit_guest()"]
    E --> F["Does not return"]
    
    D -->|"False"| G["Return"]
```

Sources: [src/hv.c:255-262](), [src/hv.c:377-382]()

## Stage-2 Page Table System

The hypervisor uses stage-2 translation to control guest physical memory access. The page table system supports 16KB pages with a variable guest physical address space (up to 44-bit) [src/hv_vm.c:84-113]().

### Page Table Structure

```mermaid
graph TD
    subgraph "Stage-2 Translation"
        A["Guest IPA<br/>[43:0 or larger]"] --> B["L1 Table<br/>(if PA > 36 bits)"]
        B --> C["L2 Table<br/>(2048 entries)"]
        C --> D["L3 Table<br/>(2048 entries)"]
        D --> E["L4 Table<br/>(4096 entries)<br/>Software only"]
        E --> F["Physical Address"]
    end
    
    G["32MB L2 blocks"] -.->|"Optional"| C
    H["16KB L3 pages"] -.->|"Normal HW mapping"| D
    I["4-byte granules"] -.->|"MMIO hooks"| E
```

Sources: [src/hv_vm.c:86-113]()

### Page Table Initialization

The `hv_pt_init` [src/hv_vm.c:117-140]() function determines the PA range and allocates the top-level table `hv_Ltop`.

```mermaid
flowchart TD
    A["hv_pt_init()"] --> B["Read ID_AA64MMFR0_EL1"]
    B --> C["Determine PA range"]
    C --> D["Calculate vaddr_bits"]
    D --> E["Allocate hv_Ltop"]
    E --> F["Configure VTCR_EL2"]
    
    subgraph "VTCR_EL2 Fields"
        G["VTCR_PS: PA size"]
        H["VTCR_TG0: 16KB pages"]
        I["VTCR_SH0: Inner Shareable"]
        J["VTCR_ORGN0/VTCR_IRGN0: Cacheable"]
        K["VTCR_SL0: Start level"]
        L["VTCR_T0SZ: Translation region"]
    end
    
    F --> M["Set VTTBR_EL2 to hv_Ltop"]
```

Sources: [src/hv_vm.c:117-140]()

### Mapping Functions

The hypervisor provides primitives for different mapping types:

| Function | Purpose | PTE Type |
|----------|---------|----------|
| `hv_map_hw` | Map guest IPA to host PA | Hardware page (`PTE_VALID`) |
| `hv_map_sw` | Map with software tracking | Software descriptor (`!PTE_VALID`) |
| `hv_map_hook` | Install MMIO hook function | Hook descriptor (`SPTE_HOOK`) |
| `hv_unmap` | Remove mapping | Invalid |

Sources: [src/hv_vm.c:375-378](), [src/hv_vm.c:380-383](), [src/hv_vm.c:385-388](), [src/hv_vm.c:370-373]()

### PTE Types and Software Descriptors

The hypervisor uses the `PTE_VALID` bit [src/hv_vm.c:32]() to distinguish hardware and software descriptors. Software PTEs use `SPTE_TYPE` [src/hv_vm.c:61]() to define behavior.

```mermaid
classDiagram
    class HardwarePTE {
        +PTE_VALID = 1
        +PTE_TYPE: Block or Page
        +Address bits
        +Access, Shareability, Memory attributes
    }
    
    class SoftwarePTE {
        +PTE_VALID = 0
        +SPTE_TYPE: Hook type
        +SPTE_TRACE_READ
        +SPTE_TRACE_WRITE
        +SPTE_TRACE_UNBUF
        +Target address or hook pointer
    }
    
    class SPTETypes {
        <<enumeration>>
        SPTE_MAP
        SPTE_HOOK
        SPTE_PROXY_HOOK_R
        SPTE_PROXY_HOOK_W
        SPTE_PROXY_HOOK_RW
    }
    
    SoftwarePTE --> SPTETypes
```

Sources: [src/hv_vm.c:23-36](), [src/hv_vm.c:58-66](), [src/hv_vm.c:68-82]()

## Address Translation

The hypervisor provides `hv_translate` [src/hv_vm.c:390-435]() to perform address translation using hardware AT instructions (e.g., `S12E1R`).

### Page Table Walk

The `hv_pt_walk` [src/hv_vm.c:437-496]() function manually walks the stage-2 tables, allowing inspection of both hardware and software PTEs.

```mermaid
flowchart TD
    A["hv_pt_walk(addr)"] --> B{"vaddr_bits > 36?"}
    B -->|"Yes"| C["Walk L1 table"]
    B -->|"No"| D["Start at L2 (hv_Ltop)"]
    
    C --> E["Get L1 descriptor"]
    E --> F{"L1_IS_TABLE?"}
    F -->|"No"| G["Return L1 entry"]
    F -->|"Yes"| D
    
    D --> H["Get L2 descriptor"]
    H --> I{"L2_IS_TABLE?"}
    I -->|"No"| J["Compute block address"]
    I -->|"Yes"| K["hv_pt_get_l3"]
    
    K --> L["Get L3 descriptor"]
    L --> M{"L3_IS_TABLE?"}
    M -->|"No"| N["Compute page address"]
    M -->|"Yes"| O["Get L4 descriptor"]
    
    J --> P["Return entry"]
    N --> P
    O --> P
```

Sources: [src/hv_vm.c:437-496]()

## Exception Handling Flow

The hypervisor's exception handling mechanism intercepts CPU exceptions via the vector table at `_hv_vectors_start` [src/hv.c:23]().

```mermaid
sequenceDiagram
    participant Guest as "Guest OS"
    participant Vectors as "HV Vector Table"
    participant Handler as "hv_exc_sync/irq/fiq/serr"
    participant Proxy as "uartproxy_run"
    
    Guest->>Vectors: Exception occurs
    Note over Vectors: Save context via _hv_entry
    Vectors->>Handler: Dispatch
    
    alt Synchronous Exception
        Handler->>Handler: hv_handle_msr or hv_handle_dabort
        alt Handled
            Handler->>Guest: Return via _hv_return
        else Unhandled
            Handler->>Proxy: hv_exc_proxy()
            Proxy->>Handler: Result
            Handler->>Guest: Return
        end
    else IRQ/FIQ/SError
        Handler->>Proxy: hv_exc_proxy()
        Proxy->>Handler: Result
        Handler->>Guest: Return
    end
```

Sources: [src/hv_exc.c:434-594](), [src/hv_exc.c:112-140]()

### Exception Entry and Exit

On entry, `hv_exc_entry` [src/hv_exc.c:401-414]() takes the Big Hypervisor Lock (`bhl`), records timing, and disables PMU counters. On exit, `hv_exc_exit` [src/hv_exc.c:417-432]() updates FIQ status via `hv_update_fiq`, releases `bhl`, and re-arms timers.

Sources: [src/hv_exc.c:401-432](), [src/hv_exc.c:154-182]()

## AIC Virtualization and IRQ Tracing

The hypervisor virtualizes the Apple Interrupt Controller (AIC) by hooking its MMIO registers, specifically the event register.

### IRQ Tracing Mechanism

`hv_trace_irq` [src/hv_aic.c:57-95]() allows the host to request tracing for specific hardware IRQs. It installs a hook `trace_aic_event` [src/hv_aic.c:27-55]() on the AIC base address.

```mermaid
flowchart TD
    A["Guest reads AIC_EVENT"] --> B["trace_aic_event() hook"]
    B --> C["hv_pa_rw() performs real read"]
    C --> D{"Is it a HW IRQ?"}
    D -->|"Yes"| E{"Is IRQ in trace_hw_num?"}
    E -->|"Yes"| F["emit_irqtrace()"]
    F --> G["uartproxy_send_event(EVT_IRQTRACE)"]
    D -->|"No"| H["Return to guest"]
    E -->|"No"| H
```

Sources: [src/hv_aic.c:27-95](), [src/hv_aic.c:12]()

## Virtual Peripherals

The hypervisor provides virtualized hardware to the guest:
* **Virtual UART (vUART)**: Configured via `hv_map_vuart` [src/hv.h:73](), allowing guest console access through the hypervisor.
* **VirtIO**: Supported via `hv_map_virtio` [src/hv.h:75](), enabling standard VirtIO device emulation.

## Watchdog and Panic Handling

The hypervisor implements a watchdog to detect guest hangs. `hv_wdt_init` [src/hv.c:66]() and `hv_wdt_start` [src/hv.h:88]() initialize the system. If the guest fails to pet the watchdog, the hypervisor can trigger a panic via `hv_panic` [src/hv.h:93]().

Sources: [src/hv.c:66](), [src/hv.h:83-98]()

## Summary Table: Hypervisor C Entities

| Code Entity | File | Description |
|-------------|------|-------------|
| `hv_init` | [src/hv.c:56]() | Main hypervisor initialization |
| `hv_pt_init` | [src/hv_vm.c:117]() | Stage-2 page table setup |
| `hv_exc_proxy` | [src/hv_exc.c:112]() | Forwards exceptions to Python host |
| `hv_handle_msr` | [src/hv_exc.c:200]() | Emulates system register accesses |
| `hv_handle_dabort` | [src/hv_vm.c:1205]() | Handles stage-2 data aborts (MMIO) |
| `hv_update_fiq` | [src/hv_exc.c:154]() | Updates guest virtual FIQ status |
| `hv_trace_irq` | [src/hv_aic.c:57]() | Configures AIC IRQ tracing |

Sources: [src/hv.c](), [src/hv_vm.c](), [src/hv_exc.c](), [src/hv_aic.c]()

---

# Page: Python Hypervisor and Tracing Framework

# Python Hypervisor and Tracing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/experiments/pmp_init.py](proxyclient/experiments/pmp_init.py)
- [proxyclient/hv/README.md](proxyclient/hv/README.md)
- [proxyclient/hv/trace_all.py](proxyclient/hv/trace_all.py)
- [proxyclient/hv/trace_atc.py](proxyclient/hv/trace_atc.py)
- [proxyclient/hv/trace_dart.py](proxyclient/hv/trace_dart.py)
- [proxyclient/hv/trace_gpio.py](proxyclient/hv/trace_gpio.py)
- [proxyclient/hv/trace_mesa.py](proxyclient/hv/trace_mesa.py)
- [proxyclient/hv/trace_pmgr.py](proxyclient/hv/trace_pmgr.py)
- [proxyclient/hv/trace_pmp.py](proxyclient/hv/trace_pmp.py)
- [proxyclient/hv/trace_spmi.py](proxyclient/hv/trace_spmi.py)
- [proxyclient/hv/trace_wlan.py](proxyclient/hv/trace_wlan.py)
- [proxyclient/m1n1/hv/__init__.py](proxyclient/m1n1/hv/__init__.py)
- [proxyclient/m1n1/hv/gdbserver/__init__.py](proxyclient/m1n1/hv/gdbserver/__init__.py)
- [proxyclient/m1n1/hv/gdbserver/features/aarch64-core.xml](proxyclient/m1n1/hv/gdbserver/features/aarch64-core.xml)
- [proxyclient/m1n1/hv/gdbserver/features/aarch64-fpu.xml](proxyclient/m1n1/hv/gdbserver/features/aarch64-fpu.xml)
- [proxyclient/m1n1/hv/gdbserver/features/target.xml](proxyclient/m1n1/hv/gdbserver/features/target.xml)
- [proxyclient/m1n1/hv/types.py](proxyclient/m1n1/hv/types.py)
- [proxyclient/m1n1/hv/virtio.py](proxyclient/m1n1/hv/virtio.py)
- [proxyclient/m1n1/hw/atc.py](proxyclient/m1n1/hw/atc.py)
- [proxyclient/m1n1/hw/dart.py](proxyclient/m1n1/hw/dart.py)
- [proxyclient/m1n1/hw/dart8020.py](proxyclient/m1n1/hw/dart8020.py)
- [proxyclient/m1n1/hw/dwc3.py](proxyclient/m1n1/hw/dwc3.py)
- [proxyclient/m1n1/hw/pmu.py](proxyclient/m1n1/hw/pmu.py)
- [proxyclient/m1n1/hw/spmi.py](proxyclient/m1n1/hw/spmi.py)
- [proxyclient/m1n1/tgtypes.py](proxyclient/m1n1/tgtypes.py)
- [proxyclient/m1n1/trace/__init__.py](proxyclient/m1n1/trace/__init__.py)
- [proxyclient/m1n1/trace/dart.py](proxyclient/m1n1/trace/dart.py)
- [proxyclient/m1n1/trace/gpio.py](proxyclient/m1n1/trace/gpio.py)
- [proxyclient/m1n1/trace/pcie.py](proxyclient/m1n1/trace/pcie.py)
- [proxyclient/m1n1/trace/spmi.py](proxyclient/m1n1/trace/spmi.py)
- [proxyclient/m1n1/utils.py](proxyclient/m1n1/utils.py)
- [proxyclient/tools/chainload.py](proxyclient/tools/chainload.py)
- [proxyclient/tools/pmp_assist.py](proxyclient/tools/pmp_assist.py)
- [proxyclient/tools/reboot.py](proxyclient/tools/reboot.py)
- [proxyclient/tools/reset_panic_counter.py](proxyclient/tools/reset_panic_counter.py)
- [proxyclient/tools/run_guest.py](proxyclient/tools/run_guest.py)
- [proxyclient/tools/run_guest_kernel.sh](proxyclient/tools/run_guest_kernel.sh)

</details>



## Purpose and Scope

This document describes the Python-side hypervisor control and tracing infrastructure in m1n1. The Python hypervisor framework provides high-level control over the C-based hypervisor core, enabling developers to monitor, trace, and intercept guest VM operations from a Python environment. This includes MMIO tracing, register monitoring, symbolic register access, and event-driven callbacks.

For information about the C-side hypervisor implementation (exception handling, stage-2 translation, guest entry/exit), see [Hypervisor Core (C Implementation)](7.1). For the underlying communication protocol, see [Proxy Protocol and Core Implementation](5.1).

## Architecture Overview

The Python hypervisor and tracing framework operates as a split architecture: the C code in m1n1 handles low-level hypervisor operations (exception handling, MMU control), while Python code provides high-level control, analysis, and tracing capabilities.

### Communication Flow

```mermaid
graph TB
    subgraph "Host Python Environment"
        HVClass["HV Class<br/>hv/__init__.py"]
        Tracer["Tracer Base Class<br/>trace/__init__.py"]
        RegMap["RegMap System<br/>utils.py"]
        ProxyUtils["ProxyUtils<br/>proxyutils.py"]
    end
    
    subgraph "m1n1 Firmware (Device)"
        ProxyDisp["proxy_process()<br/>Command Dispatcher"]
        HVCore["hv_init()<br/>hv_start()<br/>HV Core C"]
        ExcHandler["hv_exc_sync()<br/>hv_handle_dabort()"]
        Stage2["Stage 2 MMU<br/>hv_pt_*"]
    end
    
    subgraph "Guest VM"
        GuestOS["Guest OS<br/>macOS/Linux"]
        GuestMMIO["MMIO Access"]
    end
    
    HVClass -->|"P_HV_INIT<br/>P_HV_START<br/>P_HV_MAP"| ProxyDisp
    ProxyUtils -->|"Memory Ops<br/>Register Access"| ProxyDisp
    ProxyDisp --> HVCore
    HVCore --> Stage2
    HVCore --> ExcHandler
    
    GuestOS --> GuestMMIO
    GuestMMIO --> ExcHandler
    ExcHandler -->|"Event Stream"| ProxyDisp
    ProxyDisp -->|"Callback Events"| Tracer
    
    Tracer --> RegMap
    RegMap --> ProxyUtils
```

Sources: [proxyclient/m1n1/hv/__init__.py:77-116](), [proxyclient/m1n1/trace/__init__.py:53-71]()

### Component Layers

| Layer | Components | Purpose |
|-------|------------|---------|
| **Control** | `HV` class | Hypervisor initialization, guest lifecycle management, tracer registration. |
| **Tracing** | `Tracer`, `ADTDevTracer`, `PrintTracer` | Event-driven MMIO monitoring and interception. |
| **Register Access** | `RegMap`, `RegAccessor`, `Register` | Symbolic register definitions and type-safe access. |
| **Caching** | `RegCache` | Register value caching for asynchronous contexts. |
| **Utilities** | `ProxyUtils`, `RegMonitor` | Memory operations, register diffing, execution helpers. |
| **GDB Integration** | `GDBServer` | Remote debugging interface for the guest kernel. |

Sources: [proxyclient/m1n1/trace/__init__.py:8-177](), [proxyclient/m1n1/hv/__init__.py:14-18](), [proxyclient/m1n1/utils.py:1-207]()

## Core Components

### HV Class: Hypervisor Control

The `HV` class in `proxyclient/m1n1/hv/__init__.py` provides the primary interface for controlling the hypervisor from Python. It manages guest VM lifecycle, tracer registration, and event dispatch.

**Key Responsibilities:**
- Initialize hypervisor via proxy commands [proxyclient/m1n1/hv/__init__.py:77-116]().
- Configure stage-2 page tables for guest memory mapping via `hv_map` [proxyclient/m1n1/hv/__init__.py:152-199]().
- Manage hardware breakpoints (`_bps`) and watchpoints (`_wps`) [proxyclient/m1n1/hv/__init__.py:86-89]().
- Support VirtIO device attachment (e.g., `Virtio9PTransport`) for guest I/O [proxyclient/m1n1/hv/__init__.py:116](), [proxyclient/tools/run_guest.py:38]().
- Handle MSR (System Register) redirects between guest (EL1) and hypervisor (EL2) contexts [proxyclient/m1n1/hv/__init__.py:41-72]().

**Trace Modes:**
The framework supports different modes of operation defined in `TraceMode` (e.g., `SYNC`, `ASYNC`, `HOOK`). `ASYNC` is the default for many tracers to minimize guest performance impact [proxyclient/m1n1/trace/__init__.py:54]().

Sources: [proxyclient/m1n1/hv/__init__.py:21-116](), [proxyclient/m1n1/trace/__init__.py:54-55]()

### Tracer Framework

The `Tracer` base class provides an extensible framework for monitoring and intercepting guest memory accesses. Tracers receive callbacks when the guest performs MMIO operations in monitored regions.

#### Tracer Class Hierarchy

```mermaid
classDiagram
    class Tracer {
        +hv: HV
        +ident: str
        +regmaps: dict
        +state: TracerState
        +_cache: RegCache
        +trace(start, size, mode)
        +trace_regmap(start, size, cls)
        +hook_r(addr, width)
        +hook_w(addr, val, width)
        +evt_rw(evt, regmap, prefix)
        +start()
        +stop()
    }
    
    class ADTDevTracer {
        +REGMAPS: list
        +NAMES: list
        +dev: ADTNode
        +start()
    }
    
    class PrintTracer {
        +device_addr_tbl: AddrLookup
        +log_file: file
        +event_mmio(evt, name, start)
    }
    
    class DARTTracer {
        +page_map: ScalarRangeMap
        +dart: DART
    }
    
    Tracer <|-- ADTDevTracer
    Tracer <|-- PrintTracer
    ADTDevTracer <|-- DARTTracer
    Tracer --> RegCache
```

Sources: [proxyclient/m1n1/trace/__init__.py:53-177](), [proxyclient/m1n1/trace/dart.py:10-36]()

#### Tracer Event Flow

Handlers implement methods matching the pattern `r_{REGNAME}` or `w_{REGNAME}`. When an MMIO event occurs, `evt_rw` lookups the register in the provided `regmap` and dispatches to the corresponding handler [proxyclient/m1n1/trace/__init__.py:82-116](). For example, `DARTTracer` implements `w_STREAM_COMMAND` to intercept DART cache invalidations [proxyclient/m1n1/trace/dart.py:57-60]().

Sources: [proxyclient/m1n1/trace/__init__.py:82-116](), [proxyclient/m1n1/trace/dart.py:57-60]()

### RegMap System: Symbolic Register Access

The RegMap system provides a symbolic way to define hardware registers. It allows defining bitfields within registers using `Register32` or `Register64`.

**Example: SPMI Register Definition**
```python
class R_CMD(Register32):
    EXTRA       = 31, 16
    ALERT       = 15
    SLAVE_ID    = 11, 8
    OPCODE      = 7, 0

class SPMIRegs(RegMap):
    STATUS            = 0x00, R_STATUS
    CMD               = 0x04, R_CMD
    REPLY             = 0x08, R_REPLY
```
Sources: [proxyclient/m1n1/hw/spmi.py:23-83]()

### RegCache: Caching for Async Contexts

The `RegCache` class caches register values. This is critical because in `ASYNC` trace mode, the host processes events after the guest has already resumed; therefore, it cannot perform a fresh hardware read of the register to see what was just written [proxyclient/m1n1/trace/__init__.py:18-49]().

Sources: [proxyclient/m1n1/trace/__init__.py:8-49]()

## Guest Launching and Tools

### run_guest.py
This tool is the primary entry point for running a guest kernel (Mach-O or raw binary) under the hypervisor [proxyclient/tools/run_guest.py:12-30]().
- Loads symbols for the guest kernel [proxyclient/tools/run_guest.py:102]().
- Attaches VirtIO devices (e.g., 9P for file sharing) [proxyclient/tools/run_guest.py:74-76]().
- Configures counter redirects (e.g., `AGTCNTRDIR_EL1`) for macOS payloads [proxyclient/tools/run_guest.py:47-51]().
- Supports executing Python scripts before starting the guest to set up specific tracers [proxyclient/tools/run_guest.py:106-111]().

### run_guest_kernel.sh
A shell wrapper that automates the creation of a combined m1n1 + Linux kernel image [proxyclient/tools/run_guest_kernel.sh:59-85](). It handles:
- Appending Device Tree Blobs (DTBs) [proxyclient/tools/run_guest_kernel.sh:68]().
- Packaging initramfs with a custom `m1n1_initramfs` magic header [proxyclient/tools/run_guest_kernel.sh:75-85]().
- Chainloading into the new image [proxyclient/tools/run_guest_kernel.sh:87-88]().

### chainload.py
Used to load a new m1n1 or kernel image into memory and jump to it. It handles ADT adjustments, SEP firmware preservation, and boot argument setup for XNU or Linux kernels [proxyclient/tools/chainload.py:19-174]().

Sources: [proxyclient/tools/run_guest.py:1-129](), [proxyclient/tools/run_guest_kernel.sh:1-93](), [proxyclient/tools/chainload.py:1-174]()

## Hypervisor Trace Scripts

The framework includes a suite of specialized trace scripts located in `proxyclient/hv/` that use the `ADTDevTracer` and `RegMap` systems to monitor specific hardware.

| Script | Monitored Subsystem | Key RegMaps Used |
|--------|---------------------|------------------|
| `trace_atc.py` | USB-C / ATC PHY | `Usb2PhyRegs`, `AtcPhyRegs`, `XhciRegs`, `Dwc3CoreRegs` [proxyclient/hv/trace_atc.py:10-44]() |
| `trace_mesa.py` | Biometric Sensor | `ASCTracer`, `DARTTracer`, `GPIOTracer`, `SPITracer` [proxyclient/hv/trace_mesa.py:14-23]() |
| `trace_gpio.py` | GPIO & IRQs | `GPIOTracer` with pin name mapping [proxyclient/hv/trace_gpio.py:3-40]() |
| `trace_dart.py` | IOMMU (DART) | `DART8020Regs`, `DART8110Regs` [proxyclient/m1n1/trace/dart.py:30-34]() |

### GDB Server Integration
The hypervisor includes a GDB server implementation (`proxyclient/m1n1/hv/gdbserver/`) allowing standard debuggers to attach to the guest kernel. It provides target descriptions for `aarch64` cores and FPU registers [proxyclient/m1n1/hv/gdbserver/features/aarch64-core.xml:1-5](), [proxyclient/m1n1/hv/gdbserver/features/aarch64-fpu.xml:1-5]().

Sources: [proxyclient/hv/trace_atc.py:1-62](), [proxyclient/hv/trace_mesa.py:1-213](), [proxyclient/hv/trace_gpio.py:1-41](), [proxyclient/m1n1/trace/dart.py:1-98]()

---

# Page: Graphics (AGX) Subsystem

# Graphics (AGX) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/agx/__init__.py](proxyclient/m1n1/agx/__init__.py)
- [proxyclient/m1n1/agx/channels.py](proxyclient/m1n1/agx/channels.py)
- [proxyclient/m1n1/agx/event.py](proxyclient/m1n1/agx/event.py)
- [proxyclient/m1n1/agx/initdata.py](proxyclient/m1n1/agx/initdata.py)
- [proxyclient/m1n1/agx/render.py](proxyclient/m1n1/agx/render.py)
- [proxyclient/m1n1/fw/agx/channels.py](proxyclient/m1n1/fw/agx/channels.py)
- [proxyclient/m1n1/fw/agx/cmdqueue.py](proxyclient/m1n1/fw/agx/cmdqueue.py)
- [proxyclient/m1n1/fw/agx/initdata.py](proxyclient/m1n1/fw/agx/initdata.py)
- [proxyclient/m1n1/fw/agx/microsequence.py](proxyclient/m1n1/fw/agx/microsequence.py)
- [proxyclient/m1n1/hw/agx.py](proxyclient/m1n1/hw/agx.py)

</details>



## Purpose and Scope

This document provides an overview of the Apple Graphics (AGX) subsystem within m1n1, which enables GPU management, command submission, and debugging for Apple Silicon GPUs. The AGX subsystem is primarily implemented in Python and provides facilities for GPU initialization, memory management, command queue submission, and hardware monitoring.

For specific aspects of the GPU subsystem, see:
- GPU power management and ASC communication: [AGX GPU Management and Initialization](#8.1)
- Detailed message structures and ring buffers: [GPU Communication Channels](#8.2)
- Virtual memory and page tables: [GPU Memory and Address Translation (UAT)](#8.3)
- Command buffer construction and pipelines: [GPU Command Submission and Rendering](#8.4)
- Performance monitoring and structure decoding: [GPU Tracing and Analysis](#8.5)
- Display controller and logo display: [Display Controller and Framebuffer](#8.6)

## Architecture Overview

The AGX subsystem manages Apple's proprietary GPU through a multi-layered architecture that includes firmware communication via ASC (Apple System Controller), virtual memory management via UAT (Unified Address Translation), and a channel-based command submission system.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python GPU Framework"
        AGX["AGX Class<br/>m1n1/agx/__init__.py"]
        Channels["Channel System<br/>AGXChannels"]
        UAT["UAT<br/>GPU Virtual Memory"]
        ASC["AGXASC<br/>ASC Communication"]
    end
    
    subgraph "Memory Management"
        Allocators["GPUAllocator<br/>kobj, cmdbuf, kshared"]
        Objects["GPUObject<br/>Memory Tracking"]
        PageTables["4-level Page Tables"]
    end
    
    subgraph "Command & Control"
        TXChannels["TX Channels<br/>GPUCmdQueueChannel, GPUDeviceControlChannel"]
        RXChannels["RX Channels<br/>GPUEventChannel, GPULogChannel, GPUStatsChannel"]
        EventMgr["GPUEventManager"]
    end
    
    subgraph "Firmware/Hardware"
        AGXFW["GPU Firmware (RTKit)"]
        SGXRegs["SGX Hardware Registers<br/>SGXRegs / SGXRegsT602X"]
    end
    
    AGX --> Channels
    AGX --> UAT
    AGX --> ASC
    AGX --> EventMgr
    
    Channels --> TXChannels
    Channels --> RXChannels
    
    UAT --> Allocators
    Allocators --> Objects
    UAT --> PageTables
    
    ASC --> AGXFW
    TXChannels --> AGXFW
    AGXFW --> RXChannels
    AGXFW --> SGXRegs
```

Sources: [proxyclient/m1n1/agx/__init__.py:22-108](), [proxyclient/m1n1/fw/agx/channels.py:16-175](), [proxyclient/m1n1/agx/channels.py:7-180]()

## Core Components

### AGX Management Class

The `AGX` class serves as the central orchestrator for all GPU operations. It handles hardware detection via the Apple Device Tree (ADT) and initializes the required memory regions.

| Component | Purpose | Key Attributes / Methods |
|-----------|---------|----------------|
| Initialization | GPU power-on, firmware boot, channel setup | `poke_sgx()`, `init_channels()` |
| Memory Management | Virtual address space allocation | `kobj`, `cmdbuf`, `kshared`, `uat` |
| Communication | ASC message handling, channel polling | `asc`, `ch`, `poll_objects()` |
| Event Management | Event allocation and notification | `event_mgr` |
| Error Handling | Fault detection and recovery | `find_object()`, `faulted()` |

Sources: [proxyclient/m1n1/agx/__init__.py:22-108](), [proxyclient/m1n1/agx/__init__.py:109-137]()

### Communication Channels

The GPU uses a channel-based architecture with separate ring buffers for bidirectional communication. TX channels send commands to the GPU, while RX channels receive events and logs.

```mermaid
graph LR
    subgraph "TX Channels (CPU to GPU)"
        TA_Queue["TA_0..3<br/>RunCmdQueueMsg"]
        3D_Queue["3D_0..3<br/>RunCmdQueueMsg"]
        CL_Queue["CL_0..3<br/>RunCmdQueueMsg"]
        DevCtrl["DevCtrl<br/>DeviceControlMsg"]
        FWCtl["FWCtl<br/>FWCtlMsg"]
    end
    
    subgraph "RX Channels (GPU to CPU)"
        Event["Event<br/>EventMsg"]
        FWLog["FWLog[0..5]<br/>FWLogMsg"]
        KTrace["KTrace<br/>KTraceMsg"]
        Stats["Stats<br/>StatsMsg"]
    end
    
    TA_Queue --> GPUFirmware["GPU Firmware"]
    3D_Queue --> GPUFirmware
    CL_Queue --> GPUFirmware
    DevCtrl --> GPUFirmware
    FWCtl --> GPUFirmware
    
    GPUFirmware --> Event
    GPUFirmware --> FWLog
    GPUFirmware --> KTrace
    GPUFirmware --> Stats
```

**Channel Types:**

| Channel Name | Direction | Message Type | Purpose |
|--------------|-----------|--------------|---------|
| TA_0..3 | TX | `RunCmdQueueMsg` | Tiling Accelerator command submission |
| 3D_0..3 | TX | `RunCmdQueueMsg` | 3D rendering command submission |
| CL_0..3 | TX | `RunCmdQueueMsg` | Compute command submission |
| DevCtrl | TX | `DeviceControlMsg` | Device control operations (Init, Destroy, Write32) |
| FWCtl | TX | `FWCtlMsg` | Firmware control (Cache invalidation) |
| Event | RX | `EventMsg` | GPU event notifications (Fired, Fault, Timeout) |
| FWLog | RX | `FWLogMsg` | Firmware log messages |
| Stats | RX | `StatsMsg` | Power and performance statistics |

Sources: [proxyclient/m1n1/fw/agx/channels.py:16-175](), [proxyclient/m1n1/agx/channels.py:59-179]()

### Memory Allocators

The AGX subsystem creates several specialized memory allocators via `GPUAllocator` to manage different GPU memory requirements.

```mermaid
graph TB
    subgraph "GPU Virtual Address Space"
        FW["Firmware VA Base<br/>rtkit_private_vm_region_base"]
        Kern["Kernel VA Base<br/>fw_va_base + fw_va_size"]
        
        kobj["kobj<br/>+0x00000000<br/>Shared, AP=1"]
        cmdbuf["cmdbuf<br/>+0x20000000<br/>Shared, AP=1, UXN, PXN"]
        kshared["kshared<br/>+0x40000000<br/>Shared, AP=1"]
        kshared2["kshared2<br/>+0x60000000<br/>Shared, AP=0, PXN"]
        kgpurw["kgpurw<br/>+0x70000000<br/>Shared, AP=0, UXN, PXN"]
        ktimestamp["ktimestamp<br/>+0x71000000<br/>Shared, AP=1"]
    end
    
    Kern --> kobj
    Kern --> cmdbuf
    Kern --> kshared
    Kern --> kshared2
    Kern --> kgpurw
    Kern --> ktimestamp
```

Sources: [proxyclient/m1n1/agx/__init__.py:49-91]()

## Initialization Sequence

### GPU Startup Flow

The initialization sequence involves setting up the UAT, allocating ring buffers, and bootstrapping the ASC firmware.

1.  **Hardware Detection**: Read GPU (`/arm-io/sgx`) and ASC (`/arm-io/gfx-asc`) device nodes from ADT [proxyclient/m1n1/agx/__init__.py:34-40]().
2.  **UAT Setup**: Initialize `UAT` and the base `Heap` for firmware/RTKit objects [proxyclient/m1n1/agx/__init__.py:54-59]().
3.  **Channel Allocation**: Allocate state objects and ring buffers for all communication channels via `alloc_channels()` [proxyclient/m1n1/agx/__init__.py:138-165]().
4.  **ASC Boot**: Initialize `AGXASC` to handle the RTKit firmware lifecycle and mailbox communication [proxyclient/m1n1/agx/__init__.py:61-63]().
5.  **Subsystem Init**: Send `DC_Init` via the `GPUDeviceControlChannel` to finalize firmware setup [proxyclient/m1n1/agx/channels.py:78-79]().

Sources: [proxyclient/m1n1/agx/__init__.py:166-196](), [proxyclient/m1n1/agx/channels.py:10-40]()

## Fault Handling and Recovery

The AGX hardware reports faults through the `FAULT_INFO` register, which is decoded to identify the failing unit and memory address.

### Fault Detection Flow

```mermaid
graph TB
    Fault["Fault Occurred<br/>AGX.faulted(msg)"]
    
    FaultInfo["Read FAULT_INFO Register<br/>R_FAULT_INFO"]
    
    Decode["Decode Fault Unit<br/>agx_decode_unit(UNIT)"]
    
    ObjectLookup["find_object(ADDR)<br/>Identify faulting GPUObject"]
    
    Fault --> FaultInfo
    FaultInfo --> Decode
    Decode --> ObjectLookup
```

**Fault Information Register (`R_FAULT_INFO`):**

| Field | Bits | Description |
|-------|------|-------------|
| `ADDR` | 63:30 | Faulting virtual address |
| `CONTEXT` | 22:17 | GPU context ID |
| `UNIT` | 16:9 | Faulting hardware unit (e.g., VDM, PDM, CDM) |
| `REASON` | 3:1 | Reason (`FAULT_REASON`: AF_FAULT, WRITE_ONLY, READ_ONLY, etc.) |
| `FAULTED` | 0 | Fault status bit |

Sources: [proxyclient/m1n1/hw/agx.py:15-24](), [proxyclient/m1n1/hw/agx.py:129-139](), [proxyclient/m1n1/agx/__init__.py:109-118]()

## Event Management

GPU events are used for synchronization between the GPU and CPU, typically signaled via the `Event` channel.

| Component | Responsibility |
|-----------|---------------|
| `GPUEventManager` | Manages a pool of 128 event IDs [proxyclient/m1n1/agx/event.py:13-20](). |
| `GPUEvent` | Tracks the fired state of an individual event [proxyclient/m1n1/agx/event.py:49-59](). |
| `fired(flags)` | Processes 128-bit bitmaps received from the GPU (via `EventMsg`) to mark events as completed [proxyclient/m1n1/agx/event.py:36-48](). |

Sources: [proxyclient/m1n1/agx/event.py:12-59]()

## Tracing and Analysis

m1n1 provides a comprehensive framework to monitor GPU activity in real-time by intercepting doorbell writes and decoding complex firmware structures.

- **AGXTracer**: High-level tracer for monitoring command queues and device control messages.
- **ConstructClass**: Provides a base for reloadable, structured decoding of GPU firmware structures like `InitData`, `WorkCommand3D`, and `MicroSequence` [proxyclient/m1n1/fw/agx/initdata.py:10-27](), [proxyclient/m1n1/fw/agx/cmdqueue.py:157-190]().
- **Structure Decoding**: Extensive use of `Construct` to map GPU memory objects to Python objects for inspection.

Sources: [proxyclient/m1n1/fw/agx/cmdqueue.py:9-190](), [proxyclient/m1n1/fw/agx/microsequence.py:1-220]()

---

# Page: AGX GPU Management and Initialization

# AGX GPU Management and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/experiments/agx_boot.py](proxyclient/experiments/agx_boot.py)
- [proxyclient/m1n1/agx/__init__.py](proxyclient/m1n1/agx/__init__.py)
- [proxyclient/m1n1/agx/channels.py](proxyclient/m1n1/agx/channels.py)
- [proxyclient/m1n1/agx/event.py](proxyclient/m1n1/agx/event.py)
- [proxyclient/m1n1/fw/agx/__init__.py](proxyclient/m1n1/fw/agx/__init__.py)
- [proxyclient/m1n1/fw/agx/channels.py](proxyclient/m1n1/fw/agx/channels.py)
- [proxyclient/m1n1/fw/asc/__init__.py](proxyclient/m1n1/fw/asc/__init__.py)
- [proxyclient/m1n1/fw/asc/base.py](proxyclient/m1n1/fw/asc/base.py)
- [proxyclient/m1n1/fw/asc/crash.py](proxyclient/m1n1/fw/asc/crash.py)
- [proxyclient/m1n1/fw/asc/ioreporting.py](proxyclient/m1n1/fw/asc/ioreporting.py)
- [proxyclient/m1n1/fw/asc/kdebug.py](proxyclient/m1n1/fw/asc/kdebug.py)
- [proxyclient/m1n1/fw/asc/mgmt.py](proxyclient/m1n1/fw/asc/mgmt.py)
- [proxyclient/m1n1/fw/asc/oslog.py](proxyclient/m1n1/fw/asc/oslog.py)
- [proxyclient/m1n1/fw/asc/syslog.py](proxyclient/m1n1/fw/asc/syslog.py)
- [proxyclient/m1n1/hw/admac.py](proxyclient/m1n1/hw/admac.py)
- [proxyclient/m1n1/hw/agx.py](proxyclient/m1n1/hw/agx.py)
- [proxyclient/m1n1/hw/asc.py](proxyclient/m1n1/hw/asc.py)
- [proxyclient/m1n1/hw/i2c.py](proxyclient/m1n1/hw/i2c.py)
- [proxyclient/m1n1/hw/nco.py](proxyclient/m1n1/hw/nco.py)
- [proxyclient/m1n1/hw/sep.py](proxyclient/m1n1/hw/sep.py)
- [src/asc.c](src/asc.c)
- [src/asc.h](src/asc.h)
- [src/nvme.c](src/nvme.c)
- [src/nvme.h](src/nvme.h)
- [src/rtkit.c](src/rtkit.c)
- [src/rtkit.h](src/rtkit.h)

</details>



This page documents the initialization and management of the Apple Graphics (AGX) GPU subsystem in m1n1. It covers the `AGX` class initialization, ASC (Apple System Controller) communication setup, GPU power management, fault detection, and recovery mechanisms.

## Overview

The `AGX` class in [proxyclient/m1n1/agx/__init__.py:22-409]() serves as the main controller for managing the Apple Silicon GPU. It handles memory region setup, ASC firmware communication, channel initialization for GPU-CPU communication, and hardware fault recovery.

### AGX Management Architecture

```mermaid
graph TD
    AGX["AGX Class<br/>(proxyclient/m1n1/agx/__init__.py)"]
    
    subgraph "Initialization"
        INIT["__init__<br/>Setup memory, ASC, UAT"]
        RESUME["resume<br/>Start ASC endpoints"]
        START["start<br/>Build initdata, send to FW"]
    end
    
    subgraph "Hardware Communication"
        ASC["AGXASC<br/>(proxyclient/m1n1/fw/agx/__init__.py)"]
        SGX["SGXRegs<br/>(proxyclient/m1n1/hw/agx.py)"]
        DOORBELL["DoorbellEP<br/>Kick firmware"]
    end
    
    subgraph "Memory Management"
        UAT["UAT<br/>Unified Address Translation"]
        ALLOCATORS["GPUAllocator<br/>kobj, cmdbuf, kshared, etc."]
    end
    
    subgraph "Fault Handling"
        CHECK_HALT["check_for_halt<br/>Monitor IRQs"]
        CHECK_FAULT["check_fault<br/>Read FAULT_INFO"]
        RECOVER["recover<br/>Attempt recovery"]
    end
    
    AGX --> INIT
    INIT --> UAT
    INIT --> ASC
    INIT --> ALLOCATORS
    
    AGX --> RESUME
    AGX --> START
    
    ASC --> DOORBELL
    AGX --> SGX
    
    AGX --> CHECK_HALT
    CHECK_HALT --> CHECK_FAULT
    CHECK_FAULT --> RECOVER
```

Sources:
- [proxyclient/m1n1/agx/__init__.py:22-100]()
- [proxyclient/m1n1/fw/agx/__init__.py:12-33]()

## AGX Class Initialization

The `AGX.__init__` method performs the following initialization steps:

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Client
    participant AGX as AGX (proxyclient/m1n1/agx/__init__.py)
    participant UAT as UAT (proxyclient/m1n1/hw/uat.py)
    participant ASC as AGXASC (proxyclient/m1n1/fw/agx/__init__.py)
    participant Allocators as GPUAllocator (proxyclient/m1n1/agx/object.py)
    
    Client->>AGX: AGX(u)
    AGX->>AGX: Read ADT nodes<br/>(sgx_dev, asc_dev)
    AGX->>AGX: Setup memory regions<br/>(fw_va_base, kern_va_base)
    AGX->>UAT: UAT(iface, u)
    UAT-->>AGX: UAT instance
    AGX->>Allocators: Create GPUAllocators<br/>(kobj, cmdbuf, kshared, etc.)
    AGX->>ASC: AGXASC(u, base, agx, uat)
    ASC-->>AGX: ASC instance
    AGX->>AGX: GPUEventManager(agx)
    AGX->>AGX: poke_sgx()
```

### Memory Region Setup

The initialization establishes several virtual address regions [proxyclient/m1n1/agx/__init__.py:49-51]():

| Region | Base Address | Purpose |
|--------|--------------|---------|
| `fw_va_base` | `sgx_dev.rtkit_private_vm_region_base` | Firmware private virtual memory |
| `kern_va_base` | `fw_va_base + fw_va_size` | Kernel virtual memory base |

### GPU Allocators

The AGX class creates multiple `GPUAllocator` instances for different memory purposes [proxyclient/m1n1/agx/__init__.py:65-86]():

- `kobj`: Kernel Objects (Shared, Read/Write) [proxyclient/m1n1/agx/__init__.py:65-67]()
- `cmdbuf`: Command Buffers (Shared, Execute Never) [proxyclient/m1n1/agx/__init__.py:68-70]()
- `kshared`: Shared Kernel Data [proxyclient/m1n1/agx/__init__.py:71-73]()
- `kshared2`: Shared Kernel Data (Read-Only for CPU) [proxyclient/m1n1/agx/__init__.py:74-76]()
- `kgpurw`: GPU Read/Write Memory [proxyclient/m1n1/agx/__init__.py:77-79]()
- `ktimestamp`: Timestamp Objects [proxyclient/m1n1/agx/__init__.py:80-82]()
- `klow`: Low Kernel Memory (fixed at `0x1500000000`) [proxyclient/m1n1/agx/__init__.py:84-86]()

Sources:
- [proxyclient/m1n1/agx/__init__.py:26-103]()
- [proxyclient/m1n1/agx/object.py:4-10]()

## ASC Communication Setup

The AGX class uses the `AGXASC` class to communicate with the GPU firmware via the Apple System Controller (ASC) mailbox.

### AGXASC Initialization

The `AGXASC` instance is created and manages firmware endpoints [proxyclient/m1n1/fw/agx/__init__.py:62-66]():

```python
class AGXASC(StandardASC):
    ENDPOINTS = {
        0x20: FirmwareEP,
        0x21: DoorbellEP,
    }
```

### ASC Communication Flow

```mermaid
sequenceDiagram
    participant AGX
    participant AGXASC as AGXASC (fw/agx/__init__.py)
    participant FW_EP as FirmwareEP (EP 0x20)
    participant DB_EP as DoorbellEP (EP 0x21)
    participant Firmware as GPU Firmware
    
    AGX->>AGXASC: start()
    AGXASC->>Firmware: Boot ASC via CPU_CONTROL
    
    AGX->>AGXASC: start_ep(0x20)
    AGXASC->>FW_EP: Initialize FirmwareEP
    AGX->>AGXASC: start_ep(0x21)
    AGXASC->>DB_EP: Initialize DoorbellEP
    
    AGX->>FW_EP: send_initdata(addr)
    FW_EP->>Firmware: Send InitMsg(INITDATA=addr)
```

### Doorbell Mechanism

The `DoorbellEP` provides methods to notify the firmware of new work [proxyclient/m1n1/fw/agx/__init__.py:49-60]():

- `doorbell(channel)`: Sends a `DoorbellMsg` for a specific channel [proxyclient/m1n1/fw/agx/__init__.py:53-56]().
- `fwctl_doorbell()`: Sends a `FWCtlMsg` [proxyclient/m1n1/fw/agx/__init__.py:58-60]().

Sources:
- [proxyclient/m1n1/fw/agx/__init__.py:34-66]()
- [proxyclient/m1n1/hw/asc.py:45-122]()

## GPU Power Management

GPU power is managed through PMGR and hardware-specific registers.

### Hardware Poke

The `poke_sgx` method performs early hardware initialization by writing to an SGX control register [proxyclient/m1n1/agx/__init__.py:104-108]():

```python
def poke_sgx(self):
    self.sgx_base = self.sgx_dev.get_reg(0)[0]
    self.p.read32(self.sgx_base + 0xd14000)
    self.p.write32(self.sgx_base + 0xd14000, 0x70001)
```

### IRQ Monitoring

The AGX class monitors GPU interrupt state via the AIC (Apple Interrupt Controller) [proxyclient/m1n1/agx/__init__.py:209-215]():

```python
def get_irqs(self):
    hw_state = self.aic_base + 0x6800
    irqs = []
    for irq in self.sgx_dev.interrupts:
        v = int(bool((self.p.read32(hw_state + (irq // 32) * 4) & (1 << (irq % 32)))))
        irqs.append(v)
    return irqs
```

Sources:
- [proxyclient/m1n1/agx/__init__.py:104-108]()
- [proxyclient/m1n1/agx/__init__.py:209-219]()

## Channel Initialization

The `init_channels` method allocates memory for GPU-CPU communication channels [proxyclient/m1n1/agx/__init__.py:166-196]():

- **Command Queues**: 4 groups of TA (Tiling), 3D (Rendering), and CL (Compute) channels [proxyclient/m1n1/agx/__init__.py:173-180]().
- **Device Control**: `GPUDeviceControlChannel` for context management and initialization [proxyclient/m1n1/agx/__init__.py:183]().
- **Event Channel**: `GPUEventChannel` for receiving fault and completion notifications [proxyclient/m1n1/agx/__init__.py:186]().
- **Logging**: `GPULogChannel` for firmware log output [proxyclient/m1n1/agx/__init__.py:187]().

Sources:
- [proxyclient/m1n1/agx/__init__.py:138-196]()
- [proxyclient/m1n1/agx/channels.py:7-179]()

## Fault Detection and Recovery

The AGX subsystem detects GPU hangs or memory faults and attempts recovery.

### Fault Information Decoding

Faults are identified by reading the `FAULT_INFO` register [proxyclient/m1n1/agx/__init__.py:310-333]():

```python
def check_fault(self):
    fault_info = self.sgx.FAULT_INFO.reg
    if not fault_info.FAULTED:
        return
    # ... decode fault address and GPU unit ...
```

### Recovery Flow

When a fault is detected, `recover()` is called to resume the GPU [proxyclient/m1n1/agx/__init__.py:343-356]():

1. Read the firmware status structure (`fw_status`).
2. Check if the GPU is in a halted state.
3. Clear the `halted` flag in memory.
4. Set the `resume` flag to 1 to signal the firmware to continue.

Sources:
- [proxyclient/m1n1/agx/__init__.py:310-356]()
- [proxyclient/m1n1/hw/agx.py:7-31]()

## ASC and RTKit Framework

The ASC (Apple System Controller) framework provides a standard interface for coprocessors.

### RTKit Interface (C)

In the C environment, `rtkit.c` manages firmware lifecycle [src/rtkit.c:129-174]():

- `rtkit_init`: Initializes an RTKit instance with ASC and IOMMU (DART/SART) [src/rtkit.c:129-174]().
- `rtkit_send`: Sends messages to specific RTKit endpoints (Syslog, Crashlog, Management) [src/rtkit.c:185-193]().
- `rtkit_map`: Maps physical memory for coprocessor access via SART or DART [src/rtkit.c:195-225]().

### NVMe Coprocessor (C)

The NVMe driver utilizes RTKit to manage the storage coprocessor [src/nvme.c:126-133]():

- Uses `rtkit_init` to manage the NVMe ASC [src/nvme.c:127]().
- Implements NVMe-specific queue management (`alloc_queue`) [src/nvme.c:134-162]() and command execution (`nvme_exec_command`) [src/nvme.c:211-231]().

Sources:
- [src/rtkit.c:129-264]()
- [src/asc.c:32-131]()
- [src/nvme.c:134-210]()

---

# Page: GPU Communication Channels

# GPU Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/agx/__init__.py](proxyclient/m1n1/agx/__init__.py)
- [proxyclient/m1n1/agx/channels.py](proxyclient/m1n1/agx/channels.py)
- [proxyclient/m1n1/agx/event.py](proxyclient/m1n1/agx/event.py)
- [proxyclient/m1n1/agx/initdata.py](proxyclient/m1n1/agx/initdata.py)
- [proxyclient/m1n1/agx/render.py](proxyclient/m1n1/agx/render.py)
- [proxyclient/m1n1/fw/agx/channels.py](proxyclient/m1n1/fw/agx/channels.py)
- [proxyclient/m1n1/fw/agx/cmdqueue.py](proxyclient/m1n1/fw/agx/cmdqueue.py)
- [proxyclient/m1n1/fw/agx/initdata.py](proxyclient/m1n1/fw/agx/initdata.py)
- [proxyclient/m1n1/fw/agx/microsequence.py](proxyclient/m1n1/fw/agx/microsequence.py)
- [proxyclient/m1n1/hw/agx.py](proxyclient/m1n1/hw/agx.py)

</details>



## Purpose and Scope

This document describes the channel-based communication system used to exchange messages between the CPU and the AGX GPU firmware. Channels provide a structured, ring-buffer-based mechanism for submitting commands to the GPU and receiving events, logs, statistics, and other data from the firmware.

For GPU initialization and firmware management, see [AGX GPU Management and Initialization](#8.1). For memory mapping and address translation, see [GPU Memory and Address Translation (UAT)](#8.3). For command submission details, see [GPU Command Submission and Rendering](#8.4).

---

## Channel Architecture Overview

The GPU communication system uses multiple unidirectional channels, each implemented as a ring buffer with state tracking. Channels are categorized as either TX (CPU to GPU) or RX (GPU to CPU) and serve different purposes such as command submission, device control, event notification, logging, and statistics.

### Channel Organization

```mermaid
graph TB
    subgraph CPU["CPU Side (m1n1 Proxy)"]
        AGX["AGX Class"]
        TXChannels["TX Channels (GPUTXChannel)"]
        RXChannels["RX Channels (GPURXChannel)"]
    end
    
    subgraph Memory["Shared Memory (UAT)"]
        StateBuffers["Channel State Buffers<br/>(ChannelStateFields)"]
        RingBuffers["Ring Buffers<br/>(kshared/kobj allocators)"]
    end
    
    subgraph GPU["GPU Firmware (ASC)"]
        FW["AGX Firmware"]
        CmdProcessor["Command Processor"]
        EventGenerator["Event Generator"]
    end
    
    AGX -->|"alloc_channels()"| StateBuffers
    AGX -->|"alloc_channels()"| RingBuffers
    
    TXChannels -->|"send_message()"| RingBuffers
    TXChannels -->|"doorbell()"| FW
    
    RingBuffers -->|"poll()"| RXChannels
    
    FW --> CmdProcessor
    FW --> EventGenerator
    
    CmdProcessor -.reads.-> RingBuffers
    EventGenerator -.writes.-> RingBuffers
    
    RXChannels --> AGX
```

Sources: [proxyclient/m1n1/agx/__init__.py:138-195](), [proxyclient/m1n1/agx/channels.py:7-57]()

---

## Channel Types and Instances

The system creates 17 distinct channel instances organized into two categories: TX (transmit) and RX (receive).

### TX Channels (CPU → GPU)

| Channel Name | Count | Purpose | Message Type | Channel ID |
|--------------|-------|---------|--------------|------------|
| `TA_0` to `TA_3` | 4 | Tiling Accelerator command submission | `RunCmdQueueMsg` | `(index << 2) \| 0` |
| `3D_0` to `3D_3` | 4 | 3D rendering command submission | `RunCmdQueueMsg` | `(index << 2) \| 1` |
| `CL_0` to `CL_3` | 4 | Compute command submission | `RunCmdQueueMsg` | `(index << 2) \| 2` |
| `DevCtrl` | 1 | Device control operations | `DeviceControlMsg` | `0x11` |
| `FWCtl` | 1 | Firmware control/invalidation | `FWCtlMsg` | N/A |

### RX Channels (GPU → CPU)

| Channel Name | Count | Purpose | Message Type | Ring Size |
|--------------|-------|---------|--------------|-----------|
| `Event` | 1 | GPU events and notifications | `EventMsg` | 0x100 |
| `FWLog` | 6 | Firmware log streams | `FWLogMsg` | 0x100 each |
| `KTrace` | 1 | Kernel trace messages | `KTraceMsg` | 0x200 |
| `Stats` | 1 | Performance statistics | `StatsMsg` | 0x100 |

Sources: [proxyclient/m1n1/agx/__init__.py:166-192](), [proxyclient/m1n1/fw/agx/channels.py:454-485]()

### Channel Allocation Flow

```mermaid
sequenceDiagram
    participant AGX as AGX.__init__()
    participant alloc as AGX.alloc_channels()
    participant kshared as GPUAllocator (kshared)
    participant kobj as GPUAllocator (kernel)
    participant chinfo as ChannelInfoSet
    
    AGX->>AGX: init_channels()
    
    loop For each channel type
        AGX->>alloc: alloc_channels(cls, name, id, count, ring_size, rx)
        alloc->>kshared: new_buf(0x30 * count, "state")
        kshared-->>alloc: state_obj (GPUObject)
        
        alt TX Channel
            alloc->>kobj: new_buf(ring_size * count, "ring")
        else RX Channel
            alloc->>kshared: new_buf(ring_size * count, "ring")
        end
        kobj-->>alloc: ring_buf (GPUObject)
        
        alloc->>chinfo: Set state_addr, ringbuffer_addr
        alloc-->>AGX: GPUChannel instances
    end
```

Sources: [proxyclient/m1n1/agx/__init__.py:138-164]()

---

## Message Structures

Each channel uses a specific message structure. Messages are fixed-size constructs parsed using the `construct` library.

### Command Queue Messages

`RunCmdQueueMsg` is used by TA, 3D, and CL channels to submit work to the GPU.

**Structure** (0x30 or 0x40 bytes depending on GPU generation):
- `queue_type` (4 bytes): 0=SubmitTA, 1=Submit3D, 2=SubmitCompute [proxyclient/m1n1/fw/agx/channels.py:29-33]()
- `cmdqueue_addr` (8 bytes): GPU virtual address of `CommandQueueInfo`
- `head` (4 bytes): Head pointer in command queue
- `event_number` (4 bytes): Event ID to signal on completion
- `new_queue` (4 bytes): Flag indicating first submission
- `timestamp` (8 bytes): Submission timestamp
- `data` (16 bytes): Additional data

Sources: [proxyclient/m1n1/fw/agx/channels.py:16-43](), [proxyclient/m1n1/agx/channels.py:59-74]()

### Device Control Messages

The `DevCtrl` channel accepts various message types for device management:

| Message Type | Name | Purpose |
|--------------|------|---------|
| `DC_Init` | Initialize | Initialize device after firmware start [proxyclient/m1n1/fw/agx/channels.py:87-93]() |
| `DC_UpdateIdleTS` | Update Idle Timestamp | Update idle time tracking [proxyclient/m1n1/fw/agx/channels.py:146-151]() |
| `DC_DestroyContext` | Destroy Context | Tear down GPU context [proxyclient/m1n1/fw/agx/channels.py:45-58]() |
| `DC_Write32` | Write Register | Write to GPU register [proxyclient/m1n1/fw/agx/channels.py:60-72]() |
| `DC_ConfigurePerfCounters` | Configure Perf | Set up performance counters [proxyclient/m1n1/fw/agx/channels.py:105-110]() |
| `DC_GrowTVBAck` | TVB Grow Ack | Acknowledge tile visibility buffer growth [proxyclient/m1n1/fw/agx/channels.py:119-128]() |

Sources: [proxyclient/m1n1/fw/agx/channels.py:45-175](), [proxyclient/m1n1/agx/channels.py:75-129]()

### Event Messages

The `Event` channel receives notifications from the GPU:

| Message Type | Structure | Purpose |
|--------------|-----------|---------|
| `FaultMsg` | Type 0 | GPU fault notification [proxyclient/m1n1/fw/agx/channels.py:346-350]() |
| `FlagMsg` | Type 1 | Event firing flags (2×64 bits) [proxyclient/m1n1/fw/agx/channels.py:352-358]() |
| `TimeoutMsg` | Type 4 | Command timeout notification [proxyclient/m1n1/fw/agx/channels.py:360-366]() |
| `GrowTVBMsg` | Type 7 | Request to grow tile visibility buffer [proxyclient/m1n1/fw/agx/channels.py:372-375]() |
| `ChannelError` | Type 8 | Channel communication error [proxyclient/m1n1/fw/agx/channels.py:377-381]() |

**FlagMsg Structure**:
```
firing[0]: bits 0-63  → Event IDs 0-63
firing[1]: bits 0-63  → Event IDs 64-127
```

Sources: [proxyclient/m1n1/fw/agx/channels.py:346-390](), [proxyclient/m1n1/agx/channels.py:147-159]()

### Statistics Messages

The `Stats` channel provides performance and power monitoring data:

```mermaid
graph LR
    StatsChannel["Stats Channel"]
    
    StatsChannel --> Power["StatsMsg_Power<br/>Type 0x00<br/>mW power"]
    StatsChannel --> PowerOn["StatsMsg_PowerOn<br/>Type 0x02<br/>Power-on event"]
    StatsChannel --> PowerOff["StatsMsg_PowerOff<br/>Type 0x03<br/>Power-off event"]
    StatsChannel --> Util["StatsMsg_Util<br/>Type 0x04<br/>Utilization metrics"]
    StatsChannel --> AvgPower["StatsMsg_AvgPower<br/>Type 0x09<br/>Average power"]
    StatsChannel --> Temp["StatsMsg_Temp<br/>Type 0x0a<br/>Temperature"]
    StatsChannel --> PState["StatsMsg_PowerState<br/>Type 0x0b<br/>Power state"]
    StatsChannel --> FWBusy["StatsMsg_FWBusy<br/>Type 0x0c<br/>Firmware activity"]
    StatsChannel --> PStateRange["StatsMsg_PState<br/>Type 0x0d<br/>P-state range"]
    StatsChannel --> TempSensor["StatsMsg_TempSensor<br/>Type 0x0e<br/>Per-sensor temp"]
```

Sources: [proxyclient/m1n1/fw/agx/channels.py:177-336]()

### Kernel Trace Messages

`KTraceMsg` provides low-level tracing of GPU firmware operations with coded events:

**Structure** (0x38 bytes):
- `timestamp` (8 bytes): 24 MHz timestamp
- `args[4]` (32 bytes): Event-specific arguments
- `code` (1 byte): Event code
- `channel` (1 byte): Event channel (0x00 or 0x01)
- `thread` (1 byte): Thread ID (irq, bg, smpl, pwr, rec, kern)

**Common trace events** (channel, code, flag):
- `(0x00, 0x00, 0)`: StartTA
- `(0x00, 0x04, 0)`: Start3D
- `(0x00, 0x07, 0)`: StartCP (Compute)
- `(0x00, 0x0a, 0)`: StampUpdateTA
- `(0x00, 0x0c, 0)`: StampUpdate3D
- `(0x00, 0x28, 0)`: EvtNotify

Sources: [proxyclient/m1n1/fw/agx/channels.py:392-443](), [proxyclient/m1n1/agx/channels.py:167-172]()

---

## Ring Buffer Implementation

Each channel uses a ring buffer with separate read and write pointers tracked in channel state.

### Channel State Structure

**ChannelStateFields** (0x30 bytes):
- `READ_PTR` at offset 0x00: Consumer read pointer (32-bit)
- `WRITE_PTR` at offset 0x20: Producer write pointer (32-bit)

**FWControlStateFields** (0x20 bytes for FWCtl channel):
- `READ_PTR` at offset 0x00
- `WRITE_PTR` at offset 0x10

Sources: [proxyclient/m1n1/fw/agx/channels.py:487-497]()

### Ring Buffer Memory Layout

```mermaid
graph TB
    subgraph "Channel Memory Structure"
        State["State Buffer (GPUObject)<br/>kshared allocator<br/>0x30 bytes per ring"]
        Ring["Ring Buffer (GPUObject)<br/>kobj (TX) / kshared (RX)<br/>item_size × ring_size"]
    end
    
    subgraph "State Buffer Detail"
        ReadPtr["READ_PTR @ 0x00"]
        WritePtr["WRITE_PTR @ 0x20"]
    end
    
    subgraph "Ring Buffer Detail"
        Item0["Item 0"]
        Item1["Item 1"]
        ItemN["Item N-1"]
    end
    
    State --> ReadPtr
    State --> WritePtr
    Ring --> Item0
    Ring --> Item1
    Ring --> ItemN
    
    ReadPtr -.points to.-> Item0
    WritePtr -.points to.-> Item1
```

Sources: [proxyclient/m1n1/agx/__init__.py:147-151](), [proxyclient/m1n1/fw/agx/channels.py:499-526]()

### TX Channel Operation

```mermaid
sequenceDiagram
    participant Client as GPURenderer
    participant TXChan as GPUTXChannel
    participant State as ChannelStateFields
    participant Ring as Ring Buffer (Memory)
    participant ASC as AGXASC (Doorbell)
    
    Client->>TXChan: send_message(msg)
    TXChan->>State: Read WRITE_PTR
    State-->>TXChan: wptr
    
    TXChan->>Ring: Write msg at offset (wptr * item_size)
    TXChan->>State: WRITE_PTR = (wptr + 1) % ring_size
    TXChan->>ASC: doorbell(channel_id)
    
    Note over ASC: ASC wakes and<br/>processes new message
```

Sources: [proxyclient/m1n1/agx/channels.py:30-40]()

### RX Channel Polling

```mermaid
sequenceDiagram
    participant AGX as AGX.work()
    participant RXChan as GPURXChannel
    participant State as ChannelStateFields
    participant Ring as Ring Buffer (Memory)
    participant Handler as handle_message()
    
    AGX->>RXChan: poll()
    RXChan->>State: Read WRITE_PTR, READ_PTR
    State-->>RXChan: wptr, rptr
    
    loop while rptr != wptr
        RXChan->>Ring: Read msg at offset (rptr * item_size)
        Ring-->>RXChan: raw_msg
        RXChan->>RXChan: MSG_CLASS.parse(raw_msg)
        RXChan->>Handler: handle_message(msg)
        RXChan->>RXChan: rptr = (rptr + 1) % ring_size
    end
    
    RXChan->>State: READ_PTR = rptr
```

Sources: [proxyclient/m1n1/agx/channels.py:41-54](), [proxyclient/m1n1/agx/__init__.py:197-204]()

---

## Channel Communication Patterns

### Command Submission Flow

```mermaid
sequenceDiagram
    participant Renderer as GPURenderer
    participant Queue as GPU3DWorkQueue
    participant CmdChan as GPUCmdQueueChannel
    participant DevCtrl as GPUDeviceControlChannel
    participant Event as GPUEventChannel
    participant EventMgr as GPUEventManager
    
    Renderer->>Queue: submit(work)
    Queue->>CmdChan: run(queue, event_id)
    
    Note over CmdChan: Build RunCmdQueueMsg<br/>queue_type=1 (3D)<br/>cmdqueue_addr<br/>event_number
    
    CmdChan->>CmdChan: send_message(msg)
    CmdChan->>CmdChan: doorbell(channel_id)
    
    Note over GPU: GPU firmware processes commands
    
    GPU-->>Event: FlagMsg with firing bits
    Event->>EventMgr: fired(flags)
    EventMgr->>EventMgr: Fire event[event_id]
```

Sources: [proxyclient/m1n1/agx/channels.py:59-74](), [proxyclient/m1n1/agx/event.py:36-47]()

### Event Notification System

The event system uses a bitmap mechanism where each of 128 event IDs maps to a bit position in a 2×64-bit array transmitted via `FlagMsg`.

**Event ID Mapping**:
```
Event ID  0-63  → firing[0], bits 0-63
Event ID 64-127 → firing[1], bits 0-63
```

**Event Lifecycle**:
1. `GPUEventManager.allocate_event()` allocates a `GPUEvent` and ID from the free pool [proxyclient/m1n1/agx/event.py:22-30]().
2. Command submission includes the event ID in `RunCmdQueueMsg.event_number` [proxyclient/m1n1/agx/channels.py:68]().
3. GPU firmware sets the corresponding bit when work completes.
4. `GPUEventChannel` receives `FlagMsg` and calls `GPUEventManager.fired()` [proxyclient/m1n1/agx/channels.py:151-152]().
5. Event manager iterates bits and calls `GPUEvent.fire()` for matching IDs [proxyclient/m1n1/agx/event.py:36-47]().
6. Client code checks `GPUEvent.fired` status or waits.
7. `GPUEventManager.free_event()` returns event ID to pool [proxyclient/m1n1/agx/event.py:32-34]().

Sources: [proxyclient/m1n1/agx/event.py:12-58](), [proxyclient/m1n1/agx/channels.py:147-159]()

---

## Firmware Log Channels

The system allocates 6 separate `FWLog` channels, each with its own ring buffer. However, these channels share a common characteristic: they all receive `FWLogMsg` structures.

**FWLogMsg Structure** (0xd8 bytes):
- `msg_type`: 0x03 (constant) [proxyclient/m1n1/fw/agx/channels.py:339]()
- `seq_no`: Sequence number
- `timestamp`: 24 MHz timestamp
- `msg`: 200-byte ASCII string [proxyclient/m1n1/fw/agx/channels.py:343]()

The 6 log channels represent different log levels or categories from the RTKit-based firmware.

Sources: [proxyclient/m1n1/fw/agx/channels.py:338-344, 469-480](), [proxyclient/m1n1/agx/channels.py:160-166]()

---

## Channel Initialization Sequence

```mermaid
sequenceDiagram
    participant Start as AGX.start()
    participant Init as AGX.init_channels()
    participant Resume as AGX.resume()
    participant ASC as AGXASC
    participant DevCtrl as GPUDeviceControlChannel
    
    Start->>Resume: resume()
    Resume->>ASC: asc.start()
    Resume->>ASC: asc.start_ep(0x20)
    Resume->>ASC: asc.start_ep(0x21)
    
    Start->>Init: init_channels()
    
    Note over Init: Allocate all 17 channels<br/>Create ring buffers<br/>Initialize state pointers
    
    Init-->>Start: Channels ready
    
    Start->>Start: build_initdata()
    Start->>ASC: fw.send_initdata(addr)
    Start->>ASC: work()
    
    Start->>DevCtrl: send_init()
    Note over DevCtrl: Send DC_Init message
    Start->>ASC: work()
    
    Start->>DevCtrl: update_idle_ts()
    Note over DevCtrl: Send DC_UpdateIdleTS
    Start->>ASC: work()
```

Sources: [proxyclient/m1n1/agx/__init__.py:166-195, 358-389]()

---

## Channel Information Set

The `ChannelInfoSet` structure is passed to the firmware during initialization (within the `InitData` structure) and contains the addresses of all channel state buffers and ring buffers.

**Structure**:
```
For each channel type (TA, 3D, CL, etc.):
    state_addr: 64-bit GPU physical address
    ringbuffer_addr: 64-bit GPU physical address
```

The `FWCtl` channel uses a separate `fwctl_chinfo` structure because it has a different state field layout (`FWControlStateFields`).

Sources: [proxyclient/m1n1/fw/agx/channels.py:553-562](), [proxyclient/m1n1/agx/__init__.py:153-159]()

---

## Doorbell Mechanism

TX channels trigger firmware processing via doorbell writes to the ASC (Apple System Controller).

### Doorbell Targets

| Channel Type | Doorbell Method | Target Endpoint |
|--------------|----------------|-----------------|
| Command Queue (TA/3D/CL) | `asc.db.doorbell(id)` | `channel_id` [proxyclient/m1n1/agx/channels.py:32]() |
| DevCtrl | `asc.db.doorbell(0x11)` | `0x11` [proxyclient/m1n1/agx/channels.py:32]() |
| FWCtl | `asc.db.fwctl_doorbell()` | Special [proxyclient/m1n1/agx/channels.py:135]() |

Sources: [proxyclient/m1n1/agx/channels.py:31-39, 134-136]()

---

## Error and Fault Handling

### Channel Errors

The `Event` channel can receive `ChannelError` messages (type 8) indicating communication failures. These are logged but specific handling depends on the error context.

### Timeout Detection

`TimeoutMsg` (type 4) is sent when GPU work fails to complete within the expected time. The message includes:
- `counter`: Halt counter at timeout [proxyclient/m1n1/fw/agx/channels.py:363]().
- `stamp_index`: Index of the pending stamp that timed out [proxyclient/m1n1/fw/agx/channels.py:365]().

The `AGX` class handles timeouts in the `timeout()` method, which logs pending stamps, checks fault info, and attempts recovery.

Sources: [proxyclient/m1n1/fw/agx/channels.py:360-366, 377-381](), [proxyclient/m1n1/agx/__init__.py:242-269]()

### Fault Notifications

`FaultMsg` (type 0) indicates a GPU memory fault (e.g., page fault). The `faulted()` method in `AGX` checks the `FAULT_INFO` registers (via `SGXRegs`) and attempts to identify the faulting object and offset using `find_object()`.

Sources: [proxyclient/m1n1/fw/agx/channels.py:346-350](), [proxyclient/m1n1/agx/__init__.py:270-290](), [proxyclient/m1n1/hw/agx.py:26-32]()

---

# Page: GPU Memory and Address Translation (UAT)

# GPU Memory and Address Translation (UAT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/agx/context.py](proxyclient/m1n1/agx/context.py)
- [proxyclient/m1n1/agx/object.py](proxyclient/m1n1/agx/object.py)
- [proxyclient/m1n1/constructutils.py](proxyclient/m1n1/constructutils.py)
- [proxyclient/m1n1/fw/agx/handoff.py](proxyclient/m1n1/fw/agx/handoff.py)
- [proxyclient/m1n1/hw/uat.py](proxyclient/m1n1/hw/uat.py)
- [proxyclient/m1n1/proxyutils.py](proxyclient/m1n1/proxyutils.py)
- [proxyclient/m1n1/shell.py](proxyclient/m1n1/shell.py)
- [proxyclient/m1n1/trace/agx.py](proxyclient/m1n1/trace/agx.py)
- [rust/src/float.rs](rust/src/float.rs)
- [rust/src/gpu/hw/mod.rs](rust/src/gpu/hw/mod.rs)
- [rust/src/gpu/hw/t600x.rs](rust/src/gpu/hw/t600x.rs)
- [rust/src/gpu/hw/t602x.rs](rust/src/gpu/hw/t602x.rs)
- [rust/src/gpu/hw/t8103.rs](rust/src/gpu/hw/t8103.rs)
- [rust/src/gpu/hw/t8112.rs](rust/src/gpu/hw/t8112.rs)
- [rust/src/gpu/initdata.rs](rust/src/gpu/initdata.rs)

</details>



## Purpose and Scope

This document describes the Unified Address Translation (UAT) system, which provides virtual memory management for the Apple GPU (AGX). The UAT is the GPU's equivalent of an MMU, using ARMv8-style page tables to translate GPU virtual addresses to physical addresses. This system is shared between the GPU firmware (gfx-asc) and the AGX hardware.

The UAT implementation in m1n1 handles page table creation, translation range management, and synchronization with the GPU firmware.

## Architecture Overview

The UAT implements a 4-level page table hierarchy similar to ARMv8, with page tables shared between the GPU firmware running on the Apple System Controller (ASC) and the AGX hardware. The firmware automatically loads Translation Table Base Registers (TTBRs) during boot and whenever a context switch occurs.

**UAT System Architecture**

```mermaid
graph TB
    subgraph "CPU Side (m1n1 Python)"
        UAT_C["UAT Class<br/>(hw/uat.py)"]
        Allocator["GPUAllocator<br/>(agx/object.py)"]
        Handoff["GFXHandoff<br/>(fw/agx/handoff.py)"]
    end
    
    subgraph "GPU Memory Layout"
        GPURegion["gpu-region-base<br/>TTBR Storage<br/>(64 contexts × 16 bytes)"]
        L0["L0 Table<br/>(TTBR Base)"]
        L1["L1 Table"]
        L2["L2 Table"]
        L3["L3 Table<br/>(Page PTEs)"]
    end
    
    subgraph "Hardware Entities"
        ASC["ASC Coprocessor<br/>(Firmware)"]
        AGX["AGX GPU Hardware"]
    end
    
    UAT_C -->|"Writes TTBRs"| GPURegion
    UAT_C -->|"Synchronizes via"| Handoff
    Allocator -->|"Uses"| UAT_C
    
    GPURegion --> L0
    L0 --> L1
    L1 --> L2
    L2 --> L3
    
    ASC -->|"Reads TTBR from"| GPURegion
    AGX -->|"Walks tables from"| L0
```

Sources: [proxyclient/m1n1/hw/uat.py:1-8](), [proxyclient/m1n1/hw/uat.py:242-246](), [proxyclient/m1n1/agx/object.py:179-196]()

## Page Table Structure

The UAT uses a 4-level page table hierarchy with 16KB pages. The translation depth and bit offsets vary slightly between GPU generations (G13 vs G14/G15).

### Level Definitions (G15 Example)

| Level | Offset Bits | Table Size | Entry Class |
|-------|-------------|------------|-------------|
| L0 (TTBR) | 42 | 2 entries | `TTBR` |
| L1 | 36 | 64 entries | `PTE` |
| L2 | 25 | 2048 entries | `PTE` |
| L3 | 14 | 2048 entries | `Page_PTE` |

**Constants:**
- Page size: 16KB (`PAGE_SIZE = 0x4000`) [rust/src/gpu/initdata.rs:21]().
- Index bits: 11 (`IDX_BITS = 11`) for L2/L3.
- Input Address Space (IAS): 39 bits [rust/src/gpu/initdata.rs:24]().

Sources: [proxyclient/m1n1/hw/uat.py:243-260](), [rust/src/gpu/initdata.rs:18-30]()

### Page Table Entry Classes

**TTBR (Translation Table Base Register)**
The `TTBR` class represents the top-level page table base register. Each context has two TTBRs stored at `gpu-region-base + context_id * 16`. `TTBR0` covers the lower half of the address space, and `TTBR1` covers the upper half.

```mermaid
classDiagram
    class TTBR {
        +ASID bits[63:48]
        +BADDR bits[47:1]
        +VALID bit[0]
        +offset()
        +set_offset(offset)
    }
```

Sources: [proxyclient/m1n1/hw/uat.py:39-57]()

**PTE (Page Table Entry)**
The `PTE` class handles intermediate page table entries and final page mappings (via the `Page_PTE` subclass).

| Field | Bits | Description |
|-------|------|-------------|
| `OS` | 55 | Owned by host OS (1) or firmware (0) |
| `UXN` | 54 | User Execute Never |
| `PXN` | 53 | Privileged Execute Never |
| `OFFSET` | 47:14 | Physical address of next table or page |
| `nG` | 11 | non-Global (ASID-specific caching) |
| `AF` | 10 | Access Flag |
| `SH` | 9:8 | Shareability |
| `AP` | 7:6 | Access Permissions |
| `AttrIndex` | 4:2 | Index into `MemoryAttr` |
| `TYPE` | 1 | Table (1) or Block (0) |
| `VALID` | 0 | Entry is valid |

Sources: [proxyclient/m1n1/hw/uat.py:59-71]()

### Memory Attributes

The `MemoryAttr` enum defines the cacheability and shareability of memory regions.

| Value | Name | Usage |
|-------|------|-------|
| 0 | `Normal` | ASC firmware internal access (Writeback RW) |
| 1 | `Device` | MMIO registers (nGnRnE) |
| 2 | `Shared` | Shared between CPU and AGX (Outer-shareable, Inner NC) |

Sources: [proxyclient/m1n1/hw/uat.py:20-37]()

## GPU Allocator Management

GPU memory is managed through `GPUAllocator`, which handles virtual address (VA) space allocation and physical memory mapping via the UAT.

### Memory Regions
M1N1 typically sets up several allocators for different purposes within a `GPUContext`:
- **Userspace (`uobj`)**: General buffers for shaders and data, typically starting at `0x1600000000` [proxyclient/m1n1/agx/context.py:33-35]().
- **GEM (`gobj`)**: Graphics Execution Manager buffers, starting at `0x1500000000` [proxyclient/m1n1/agx/context.py:37-38]().
- **Pipelines (`pobj`)**: Executable shader code regions, starting at `0x1100000000` [proxyclient/m1n1/agx/context.py:42-43]().

### GPUObject and Pushing
A `GPUObject` represents a specific allocated buffer.
- `push()`: Serializes the Python-side `Construct` object or raw bytes and writes it to physical memory using `writemem` or `compressed_writemem` [proxyclient/m1n1/agx/object.py:44-98]().
- `pull()`: Reads physical memory and parses it back into the Python object [proxyclient/m1n1/agx/object.py:100-119]().

Sources: [proxyclient/m1n1/agx/object.py:10-40](), [proxyclient/m1n1/agx/context.py:30-44]()

## Address Translation and Streams

### UatStream for Non-contiguous Buffers
Because GPU virtual memory may be backed by non-contiguous physical pages, m1n1 provides `UatStream`. This class implements a file-like interface that automatically handles page boundary crossings by performing `iotranslate` on every access and maintaining a small cache [proxyclient/m1n1/hw/uat.py:168-209]().

```mermaid
graph LR
    subgraph "UatStream.read(size)"
        Req["Request size"]
        Bound["Check Page Boundary"]
        Trans["iotranslate(VA) -> PA"]
        Phys["Physical Read(PA)"]
        Cache["Update Cache"]
    end
    Req --> Bound
    Bound --> Trans
    Trans --> Phys
    Phys --> Cache
```

Sources: [proxyclient/m1n1/hw/uat.py:168-209]()

### Key Translation Functions
- `iotranslate(ctx, start, size)`: Walks the page tables for a given context and returns a list of physical memory ranges.
- `iomap_at(ctx, iova, addr, size, **flags)`: Maps a physical address (`addr`) to a GPU virtual address (`iova`) by creating necessary page table entries [proxyclient/m1n1/agx/context.py:76]().
- `UatAccessor`: Provides a simple interface to read/write GPU virtual memory by translating addresses on the fly [proxyclient/m1n1/hw/uat.py:136-167]().

## Synchronization (GFXHandoff)

Updating page tables while the GPU is active requires synchronization with the firmware to ensure TLB consistency. This is managed via the `GFXHandoff` structure, which uses a lock-based protocol (Dekker's algorithm) to arbitrate access between the AP (Application Processor) and FW (Firmware).

**Handoff Interaction**
1. AP (m1n1) sets `LOCK_AP` [proxyclient/m1n1/fw/agx/handoff.py:41]().
2. AP waits for firmware to release `LOCK_FW` [proxyclient/m1n1/fw/agx/handoff.py:42]().
3. AP updates page tables and flushes dirty entries.
4. AP releases `LOCK_AP` [proxyclient/m1n1/fw/agx/handoff.py:54]().

The handoff structure also handles cache flush requests via `prepare_cacheflush` and `wait_cacheflush` [proxyclient/m1n1/fw/agx/handoff.py:89-98]().

Sources: [proxyclient/m1n1/fw/agx/handoff.py:24-56](), [proxyclient/m1n1/fw/agx/handoff.py:89-121]()

## UAT Tracing

The `AGXTracer` monitors GPU virtual memory by hooking physical memory access to page tables.

```mermaid
graph TD
    subgraph "AGXTracer VM Monitoring"
        TTBR_Tr["TTBR Tracer<br/>(Monitors gpu-region)"]
        UAT_Tr["UATMapTracer<br/>(Monitors PTE writes)"]
        GPUVM_Tr["GPUVM Tracer<br/>(Monitors data pages)"]
    end
    
    TTBR_Tr -->|"On Update"| UAT_Tr
    UAT_Tr -->|"On PTE Map"| GPUVM_Tr
    GPUVM_Tr -->|"Access Log"| Log["readlog / writelog"]
```

- `add_ttbr_tracers()`: Installs tracers on the memory where the ASC firmware reads TTBRs.
- `uat_write()`: Callback triggered when the CPU or firmware writes to a page table entry. It dynamically updates tracers for the next level of the hierarchy.
- `ChannelTracer`: Uses the UAT to poll ring buffers and decode messages by translating GPU virtual addresses to physical memory [proxyclient/m1n1/trace/agx.py:107-111]().

Sources: [proxyclient/m1n1/trace/agx.py:78-111](), [proxyclient/m1n1/hw/uat.py:5-8]()

---

# Page: GPU Command Submission and Rendering

# GPU Command Submission and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/experiments/aes.py](proxyclient/experiments/aes.py)
- [proxyclient/experiments/agx_1tri.py](proxyclient/experiments/agx_1tri.py)
- [proxyclient/experiments/agx_cancel.py](proxyclient/experiments/agx_cancel.py)
- [proxyclient/experiments/agx_deps.py](proxyclient/experiments/agx_deps.py)
- [proxyclient/experiments/agx_dumpstructs.py](proxyclient/experiments/agx_dumpstructs.py)
- [proxyclient/experiments/agx_parallel.py](proxyclient/experiments/agx_parallel.py)
- [proxyclient/experiments/agx_renderframe.py](proxyclient/experiments/agx_renderframe.py)
- [proxyclient/experiments/agx_tlb.py](proxyclient/experiments/agx_tlb.py)
- [proxyclient/experiments/agx_tracetimings.py](proxyclient/experiments/agx_tracetimings.py)
- [proxyclient/experiments/agx_xtest.py](proxyclient/experiments/agx_xtest.py)
- [proxyclient/m1n1/agx/initdata.py](proxyclient/m1n1/agx/initdata.py)
- [proxyclient/m1n1/agx/render.py](proxyclient/m1n1/agx/render.py)
- [proxyclient/m1n1/agx/shim.py](proxyclient/m1n1/agx/shim.py)
- [proxyclient/m1n1/agx/uapi.py](proxyclient/m1n1/agx/uapi.py)
- [proxyclient/m1n1/fw/agx/cmdqueue.py](proxyclient/m1n1/fw/agx/cmdqueue.py)
- [proxyclient/m1n1/fw/agx/initdata.py](proxyclient/m1n1/fw/agx/initdata.py)
- [proxyclient/m1n1/fw/agx/microsequence.py](proxyclient/m1n1/fw/agx/microsequence.py)
- [proxyclient/m1n1/setup.py](proxyclient/m1n1/setup.py)

</details>



## Purpose and Scope

This document describes the GPU command submission and rendering subsystem in m1n1, focusing on how graphics workloads are constructed, submitted, and executed on the Apple AGX GPU. It covers the `GPURenderer` class, work command structures, microsequences (SKU commands), tiling configuration, and buffer management for rendering operations.

For GPU initialization and power management, see [AGX GPU Management and Initialization](#8.1). For channel-based communication with firmware, see [GPU Communication Channels](#8.2). For GPU virtual memory and address translation, see [GPU Memory and Address Translation (UAT)](#8.3).

Sources: [proxyclient/m1n1/agx/render.py:1-120]()

## Rendering Pipeline Overview

The Apple AGX GPU uses a tile-based deferred rendering architecture. Rendering is split into two major phases executed by separate hardware units:

1. **Tiling Accelerator (TA)**: Processes vertex shaders and bins geometry into tiles.
2. **3D Renderer**: Executes fragment shaders and performs rasterization per tile.

Commands flow from the host through the firmware to hardware command processors. Each phase has its own work queue and command structures.

```mermaid
graph TB
    subgraph "Host (Python Space)"
        Renderer["GPURenderer"]
        SubmitMethod["GPURenderer.submit()"]
        WorkObj["GPUWork"]
    end
    
    subgraph "Code Entities (Command Construction)"
        TA_WC["WorkCommandTA"]
        Barrier["WorkCommandBarrier"]
        3D_WC["WorkCommand3D"]
        TA_MS["GPUMicroSequence (TA)"]
        3D_MS["GPUMicroSequence (3D)"]
    end
    
    subgraph "Work Queues (Ring Buffers)"
        TA_Queue["GPUTAWorkQueue"]
        3D_Queue["GPU3DWorkQueue"]
        RB["Ring Buffer (ring._addr)"]
    end
    
    subgraph "Hardware Execution"
        TA_HW["Tiling Accelerator"]
        3D_HW["3D Renderer"]
    end
    
    Renderer --> SubmitMethod
    SubmitMethod --> TA_WC
    SubmitMethod --> Barrier
    SubmitMethod --> 3D_WC
    TA_WC --> TA_MS
    3D_WC --> 3D_MS
    
    TA_WC --> TA_Queue
    3D_WC --> 3D_Queue
    TA_Queue --> RB
    
    RB --> TA_HW
    RB --> 3D_HW
    
    TA_HW -.produces.-> TVB["TVB (Tiled Vertex Buffer)"]
    TVB -.consumed by.-> 3D_HW
    
    SubmitMethod --> WorkObj
```

Sources: [proxyclient/m1n1/agx/render.py:107-151](), [proxyclient/m1n1/agx/render.py:221-923]()

## GPURenderer Class

The `GPURenderer` class manages the rendering pipeline for a GPU context. It constructs and submits work commands for both tiling and 3D rendering phases.

### Initialization

The renderer is initialized with a `GPUContext` and configuration parameters, setting up internal work queues and synchronization stamps.

**Key Components:**

| Field | Type | Purpose |
|-------|------|---------|
| `ctx` | `GPUContext` | GPU context with memory allocators [proxyclient/m1n1/agx/render.py:127]() |
| `buffer_mgr` | `GPUBufferManager` | Manages dynamic scene buffers [proxyclient/m1n1/agx/render.py:135]() |
| `wq_ta` | `GPUTAWorkQueue` | Work queue for tiling commands [proxyclient/m1n1/agx/render.py:151]() |
| `wq_3d` | `GPU3DWorkQueue` | Work queue for 3D rendering commands [proxyclient/m1n1/agx/render.py:150]() |
| `stamp_ta1/ta2` | `StampCounter` | Synchronization stamps for TA [proxyclient/m1n1/agx/render.py:164-169]() |
| `stamp_3d1/3d2` | `StampCounter` | Synchronization stamps for 3D [proxyclient/m1n1/agx/render.py:176-181]() |
| `event_control` | `EventControl` | Tracks GPU events and submission IDs [proxyclient/m1n1/agx/render.py:199]() |

Sources: [proxyclient/m1n1/agx/render.py:120-219]()

### Submit Method

The `submit(cmdbuf)` method constructs all necessary command structures and submits them to the respective queues. It handles the allocation of temporary buffers like `aux_fb` and `deflake` buffers, calculates tiling grid parameters, and builds the microsequences for execution.

Sources: [proxyclient/m1n1/agx/render.py:221-923]()

## Work Commands

Work commands are submitted to the GPU firmware via ring buffers. They describe complete rendering operations including state, buffers, and shader programs.

### WorkCommandTA Structure

The Tiling Accelerator command processes vertices and bins geometry.

| Field | Type | Description |
|-------|------|-------------|
| `magic` | `0x0` | TA command identifier [proxyclient/m1n1/fw/agx/cmdqueue.py:298]() |
| `context_id` | `Int32ul` | GPU context index |
| `event_control` | `EventControl*` | Event management structure |
| `buffer_mgr` | `BufferManagerInfo*` | Buffer manager state [proxyclient/m1n1/fw/agx/cmdqueue.py:303]() |
| `microsequence_ptr` | `Int64ul` | Pointer to the SKU command sequence |
| `tiling_params` | `TilingParameters` | Grid configuration for tile binning |

Sources: [proxyclient/m1n1/fw/agx/cmdqueue.py:295-368]()

### WorkCommand3D Structure

The 3D rendering command performs fragment shading and rasterization per tile.

| Field | Type | Description |
|-------|------|-------------|
| `magic` | `0x1` | 3D command identifier [proxyclient/m1n1/fw/agx/cmdqueue.py:214]() |
| `tvb_tilemap` | `Int64ul` | Pointer to tile map produced by TA [proxyclient/m1n1/fw/agx/cmdqueue.py:231]() |
| `registers` | `RegisterDefinition[]` | Hardware register settings for G14X+ [proxyclient/m1n1/fw/agx/cmdqueue.py:223]() |
| `struct_2` | `Start3DStruct2` | Framebuffer and depth/stencil configuration |

Sources: [proxyclient/m1n1/fw/agx/cmdqueue.py:211-286]()

### WorkCommandBarrier

A `WorkCommandBarrier` is used to synchronize between TA and 3D phases, ensuring vertex processing completes before rasterization starts. It references a `StampCounter` and a `wait_value`.

Sources: [proxyclient/m1n1/fw/agx/cmdqueue.py:9-28]()

## Microsequences (SKU Commands)

Microsequences are sequences of commands executed by the firmware arm core to coordinate hardware command processors. They are referred to in firmware error messages as "SKU commands".

```mermaid
graph LR
    subgraph "MicroSequence (Code Entity)"
        Start["Start3DCmd (0x24)"]
        TS1["TimestampCmd"]
        Wait["WaitForInterruptCmd"]
        TS2["TimestampCmd"]
        Final["Finalize3DCmd (0x25)"]
        End["EndCmd (0x18)"]
    end
    
    Start --> TS1 --> Wait --> TS2 --> Final --> End
```

**Key Commands:**
- `Start3DCmd`: Initiates 3D hardware execution [proxyclient/m1n1/fw/agx/microsequence.py:412]().
- `Finalize3DCmd`: Updates synchronization stamps and signals completion [proxyclient/m1n1/fw/agx/microsequence.py:450]().
- `TimestampCmd`: Records GPU/CPU timing data [proxyclient/m1n1/fw/agx/microsequence.py:25]().

Sources: [proxyclient/m1n1/fw/agx/microsequence.py:1-482]()

## Buffer Management

The `GPUBufferManager` provides dynamic memory allocation for scene buffers (TVB, etc.) used during rendering. It maintains a pool of blocks that the firmware can request as needed.

```mermaid
graph TB
    subgraph "BufferManagerInfo (Code Entity)"
        BC["BufferManagerBlockControl"]
        BM_Info["BufferManagerInfo"]
        BM_Counter["BufferManagerCounter"]
    end
    
    subgraph "Memory Structures"
        PL["page_list (VA)"]
        BL["block_list (VA)"]
        Blocks["Physical Memory Blocks"]
    end
    
    BM_Info --> PL
    BM_Info --> BL
    PL --> Blocks
    BL --> Blocks
    BC --> Blocks
```

**Implementation Details:**
- `BufferManagerInfo` contains pointers to the `page_list` and `block_list` [proxyclient/m1n1/fw/agx/microsequence.py:95-101]().
- The firmware automatically requests new blocks from the pool via the `BufferManagerBlockControl` structure [proxyclient/m1n1/fw/agx/microsequence.py:60-66]().

Sources: [proxyclient/m1n1/fw/agx/microsequence.py:85-149]()

## Tiling and TVB Management

The `TilingParameters` structure defines how the screen is divided into tiles for binning.

| Parameter | Calculation |
|-----------|-------------|
| `tile_width` | 32 pixels [proxyclient/m1n1/agx/render.py:311]() |
| `tiles_x` | `(width + 31) // 32` [proxyclient/m1n1/agx/render.py:313]() |
| `mtile_x1` | Meta-tile alignment (usually 4x4 tiles) [proxyclient/m1n1/agx/render.py:325]() |

The **Tiled Vertex Buffer (TVB)** consists of:
- `tvb_tilemap`: Metadata pointers for each tile [proxyclient/m1n1/agx/render.py:359]().
- `tvb_heapmeta`: Tracks heap usage for tiling [proxyclient/m1n1/agx/render.py:365]().

Sources: [proxyclient/m1n1/agx/render.py:309-414](), [proxyclient/m1n1/fw/agx/microsequence.py:484-499]()

## Resource Tracking (GPUWork)

The `GPUWork` class tracks all temporary resources (buffers, timestamps, commands) allocated for a single rendering job to ensure they are freed after completion.

Sources: [proxyclient/m1n1/agx/render.py:107-119]()

## Hardware Initialization Data (InitData)

The `InitData` structures define hardware parameters, frequency curves, and power management thresholds sent to the firmware during GPU startup.

| Class | Purpose |
|-------|---------|
| `AGXHWDataShared1` | Shared hardware tables and constants [proxyclient/m1n1/fw/agx/initdata.py:39]() |
| `AGXHWDataShared2Curve` | Frequency/voltage curves for performance states [proxyclient/m1n1/fw/agx/initdata.py:54]() |
| `AGXHWDataA130Extra` | GPU SE (Sensor Engine) thresholds and filter constants [proxyclient/m1n1/fw/agx/initdata.py:168]() |

Sources: [proxyclient/m1n1/fw/agx/initdata.py:10-213]()

---

# Page: GPU Tracing and Analysis

# GPU Tracing and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/hv/README.md](proxyclient/hv/README.md)
- [proxyclient/hv/trace_agx.py](proxyclient/hv/trace_agx.py)
- [proxyclient/hv/trace_agx_defer.py](proxyclient/hv/trace_agx_defer.py)
- [proxyclient/hv/trace_agx_pwr.py](proxyclient/hv/trace_agx_pwr.py)
- [proxyclient/hv/trace_all.py](proxyclient/hv/trace_all.py)
- [proxyclient/hv/trace_dart.py](proxyclient/hv/trace_dart.py)
- [proxyclient/m1n1/constructutils.py](proxyclient/m1n1/constructutils.py)
- [proxyclient/m1n1/fw/agx/handoff.py](proxyclient/m1n1/fw/agx/handoff.py)
- [proxyclient/m1n1/hw/dart.py](proxyclient/m1n1/hw/dart.py)
- [proxyclient/m1n1/hw/dart8020.py](proxyclient/m1n1/hw/dart8020.py)
- [proxyclient/m1n1/hw/uat.py](proxyclient/m1n1/hw/uat.py)
- [proxyclient/m1n1/proxyutils.py](proxyclient/m1n1/proxyutils.py)
- [proxyclient/m1n1/shell.py](proxyclient/m1n1/shell.py)
- [proxyclient/m1n1/trace/__init__.py](proxyclient/m1n1/trace/__init__.py)
- [proxyclient/m1n1/trace/agx.py](proxyclient/m1n1/trace/agx.py)
- [proxyclient/m1n1/trace/dart.py](proxyclient/m1n1/trace/dart.py)
- [proxyclient/m1n1/utils.py](proxyclient/m1n1/utils.py)

</details>



This document describes the GPU tracing and analysis infrastructure in m1n1, which provides comprehensive monitoring and debugging capabilities for the Apple AGX GPU. The system captures GPU communication, memory access patterns, command submission, and work execution for reverse engineering and driver development.

For GPU management and initialization, see [AGX GPU Management and Initialization](#8.1). For details on the communication protocol itself, see [GPU Communication Channels](#8.2). For memory management, see [GPU Memory and Address Translation (UAT)](#8.3). For command construction, see [GPU Command Submission and Rendering](#8.4).

## Overview

The AGX tracing system operates as part of m1n1's hypervisor framework, intercepting and analyzing GPU activity at multiple levels:

- **Memory access tracing**: Monitors GPU virtual memory via UAT page table updates.
- **Communication tracing**: Tracks messages in GPU firmware channels.
- **Command queue analysis**: Decodes and logs work submissions (TA, 3D, Compute).
- **Hardware register monitoring**: Traces MMIO accesses to GPU registers.
- **Structure Decoding**: Uses the `ConstructClass` framework to automatically decode complex GPU memory structures.
- **Performance counter integration**: Captures and interprets GPU hardware performance metrics.

The tracer runs in the hypervisor context, using stage-2 page table hooks to intercept GPU memory operations and channel state updates.

**Sources:** [proxyclient/m1n1/trace/agx.py:369-434](), [proxyclient/m1n1/constructutils.py:189-210]()

## Tracing Architecture

```mermaid
graph TB
    subgraph "Python Hypervisor Context"
        AGXTracer["AGXTracer<br/>(ASCTracer subclass)"]
        SGXTracer["SGXTracer<br/>(ADTDevTracer)"]
        HandoffTracer["HandoffTracer<br/>(monitors handoff region)"]
    end
    
    subgraph "Channel & Queue Monitoring"
        ChannelTracer["ChannelTracer<br/>(per-channel instances)"]
        FWCtlTracer["FWCtlChannelTracer<br/>(firmware control)"]
        CmdQueueTracer["CommandQueueTracer<br/>(per-queue instances)"]
    end
    
    subgraph "Memory Tracing"
        UATMonitor["UAT Translation Tracers<br/>(page table hooks)"]
        GPUVMMonitor["GPUVM Tracers<br/>(memory access hooks)"]
        TTBRTracer["TTBR Tracers<br/>(context switch hooks)"]
    end
    
    subgraph "Analysis & Output"
        RegMonitor["RegMonitor<br/>(memory region monitor)"]
        AGXDecode["libagxdecode<br/>(external tool integration)"]
        DumpFiles["JSON dump files<br/>(command recording)"]
        ConstructClass["ConstructClass Framework<br/>(structure decoding)"]
    end
    
    subgraph "GPU Hardware & Firmware"
        UAT["UAT Page Tables"]
        Channels["Communication Channels"]
        CmdQueues["Command Queues"]
        GPUMem["GPU Memory"]
    end
    
    AGXTracer --> ChannelTracer
    AGXTracer --> CmdQueueTracer
    AGXTracer --> UATMonitor
    AGXTracer --> RegMonitor
    AGXTracer --> AGXDecode
    AGXTracer --> SGXTracer
    AGXTracer --> HandoffTracer
    
    ChannelTracer --> FWCtlTracer
    
    UATMonitor --> TTBRTracer
    UATMonitor --> GPUVMMonitor
    
    CmdQueueTracer --> DumpFiles
    DumpFiles --> ConstructClass
    
    UATMonitor -.monitors.-> UAT
    ChannelTracer -.monitors.-> Channels
    CmdQueueTracer -.monitors.-> CmdQueues
    GPUVMMonitor -.monitors.-> GPUMem
```

**Sources:** [proxyclient/m1n1/trace/agx.py:369-493](), [proxyclient/m1n1/trace/agx.py:78-212](), [proxyclient/m1n1/trace/agx.py:213-318](), [proxyclient/m1n1/constructutils.py:189-210]()

## AGXTracer Class

The `AGXTracer` class is the central coordinator for all GPU tracing activities. It inherits from `ASCTracer` (for Apple System Controller tracing) and adds GPU-specific functionality.

### Initialization and Configuration

| Configuration Option | Type | Purpose |
|---------------------|------|---------|
| `trace_kernva` | bool | Trace kernel virtual memory accesses |
| `trace_userva` | bool | Trace user context virtual memory accesses |
| `trace_kernmap` | bool | Monitor kernel page table updates |
| `trace_usermap` | bool | Monitor user context page table updates |
| `pause_after_init` | bool | Pause execution after GPU initialization |
| `shell_after_init` | bool | Drop to interactive shell after init |
| `encoder_id_filter` | callable | Filter work items by encoder ID |
| `exclude_context_id` | int | Skip work items from specific context |
| `cmd_dump_dir` | str | Directory for JSON command dumps |
| `skip_asc_tracing` | bool | Disable ASC message tracing after init |

The tracer maintains several state tracking structures:

```python
# From AGXTracer.__init__
self.cmdqueues = {}          # Command queue tracers by info_addr
self.channels = []           # Channel tracer instances
self.va_to_pa = {}           # Virtual to physical address mappings
self.readlog = {}            # GPU memory read log
self.writelog = {}           # GPU memory write log
self.buffer_mgr_map = {}     # Buffer manager tracking
```

**Sources:** [proxyclient/m1n1/trace/agx.py:380-433](), [proxyclient/m1n1/trace/agx.py:404-416]()

## Structure Decoding: ConstructClass

m1n1 uses the `ConstructClass` framework to bridge the gap between raw binary data in GPU memory and Python objects. This framework extends the `construct` library to provide reloadable classes that can decode complex structures from `UatStream` or physical memory.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CCBase["ConstructClassBase"]
        RCMeta["ReloadableConstructMeta"]
        CCException["ConstructClassException"]
    end

    subgraph "Natural Language Space"
        BinaryData["Binary Memory Data"]
        PythonObject["Python Object with Methods"]
        Reload["Live Code Reloading"]
    end

    BinaryData --> CCBase
    CCBase --> PythonObject
    RCMeta --> Reload
    CCBase -- "uses" --> CCException
```

The `ConstructClassBase` offers two primary benefits:
1. **Reloadability**: Classes can be updated at runtime without losing state.
2. **Method Definition**: Unlike raw `construct` structs, `ConstructClass` instances can have helper methods to interpret the decoded data.

**Sources:** [proxyclient/m1n1/constructutils.py:144-188](), [proxyclient/m1n1/constructutils.py:189-210]()

## UAT Memory Tracing

The UAT tracing subsystem monitors GPU page table updates and memory accesses by installing hypervisor hooks on physical memory pages containing page tables.

### TTBR (Context) Tracking

The system traces TTBR (Translation Table Base Register) updates to detect GPU context switches:

```mermaid
graph LR
    subgraph "GPU Region"
        TTBRs["TTBR Entries<br/>gpu_region + ctx*16<br/>64 contexts × 16 bytes"]
    end
    
    subgraph "Tracer Hook"
        TTBRHook["TTBR Write Handler<br/>uat_write(level=3)"]
    end
    
    subgraph "Actions"
        InvalidateCache["Invalidate UAT cache"]
        DumpPT["Dump page tables"]
        AddMapTracers["add_uatmap_tracers(ctx)"]
        AddVMTracers["add_gpuvm_tracers(ctx)"]
    end
    
    TTBRs -.write detected.-> TTBRHook
    TTBRHook --> InvalidateCache
    InvalidateCache --> DumpPT
    DumpPT --> AddMapTracers
    AddMapTracers --> AddVMTracers
```

When a TTBR write is detected, the tracer:
1. Invalidates the UAT page table cache.
2. Parses and dumps the new page table structure.
3. Installs tracers on all page table pages for that context.
4. Installs tracers on all mapped GPU virtual memory pages.

**Sources:** [proxyclient/m1n1/trace/agx.py:568-596](), [proxyclient/m1n1/trace/agx.py:495-506]()

### GPU Virtual Memory Access Logging

Once page mappings are established, the tracer monitors all GPU memory accesses using `iotranslate` and `ioread`:

```python
# Memory access event structure
def event_gpuvm(self, evt, iova, paddr, name=None, base=None, ctx=None):
    # Record in read/write logs
    if evt.flags.WRITE:
        self.writelog[iova] = (self.vmcnt, evt)
    else:
        self.readlog[iova] = (self.vmcnt, evt)
    
    # Log access with metadata
    logline = (f"[cpu{evt.flags.CPU}] GPUVM[{ctx}/{self.vmcnt:5}]: "
               f"<{attr}>{rw}.{width} {iova:#x}({paddr:#x}) = {data:#x}")
```

**Sources:** [proxyclient/m1n1/trace/agx.py:669-714](), [proxyclient/m1n1/hw/uat.py:141-168]()

## Channel Tracing

The `ChannelTracer` class monitors GPU communication channels by watching the ring buffer state structures.

### Channel State Monitoring

Each channel has multiple ring buffers (typically 2-4) with state structures at offset intervals of `0x30` bytes. The tracer monitors `WPTR` (Write Pointer) at offset `0x20` and `RPTR` (Read Pointer) at offset `0x00`.

```mermaid
graph TB
    subgraph "Channel State Memory"
        StateStruct["Channel State Structure<br/>UAT-mapped region"]
        Ring0["Ring 0: RPTR(0x00) WPTR(0x20)"]
        Ring1["Ring 1: RPTR(0x30) WPTR(0x50)"]
        Ring2["Ring 2: RPTR(0x60) WPTR(0x80)"]
        
        StateStruct --> Ring0
        StateStruct --> Ring1
        StateStruct --> Ring2
    end
    
    subgraph "Tracer Hooks"
        RPTRRead["RPTR read handler<br/>state_read()"]
        WPTRWrite["WPTR write handler<br/>state_write()"]
    end
    
    subgraph "Processing"
        PollRing["poll_ring(ring, tail)"]
        GetMessage["channel.get_message(ring, idx)"]
        HandleMsg["tracer.handle_ringmsg(msg)"]
    end
    
    Ring0 -.access.-> RPTRRead
    Ring0 -.access.-> WPTRWrite
    
    RPTRRead --> PollRing
    WPTRWrite --> PollRing
    PollRing --> GetMessage
    GetMessage --> HandleMsg
```

**Sources:** [proxyclient/m1n1/trace/agx.py:78-114](), [proxyclient/m1n1/trace/agx.py:115-153](), [proxyclient/m1n1/trace/agx.py:157-179]()

## Command Queue Tracing

The `CommandQueueTracer` monitors GPU work submission through command queues (TA, 3D, and CP).

### Work Item Extraction

```mermaid
sequenceDiagram
    participant Ring as "Ring Message"
    participant Tracer as "CommandQueueTracer"
    participant RB as "Command Ring Buffer"
    participant Stream as "UAT Stream"
    
    Ring->>Tracer: RunCmdQueueMsg(head, queue_type)
    Tracer->>Tracer: update_info()
    Tracer->>Tracer: get_workitems(workmsg)
    
    loop rptr to head
        Tracer->>RB: read pointer at rptr*8
        RB->>Tracer: work_item_addr
        Tracer->>Stream: CmdBufWork.parse_stream(addr)
        Stream->>Tracer: work_item
        
        alt dumpfile exists
            Tracer->>Tracer: json.dump(work_item)
        end
        
        Tracer->>Tracer: yield work_item
        Tracer->>Tracer: rptr = (rptr+1) % rb_size
    end
    
    Tracer->>Tracer: state.rptr = rptr
```

**Sources:** [proxyclient/m1n1/trace/agx.py:213-318](), [proxyclient/m1n1/trace/agx.py:274-310]()

## Performance Counter Monitoring

The system monitors GPU performance counters when enabled by the firmware through messages like `DC_ConfigurePerfCounters`.

### Counter Configuration and Dumping

Counter specifications are loaded from a plist file (via `COUNTERS` environment variable). When counters are active, the tracer dumps specific buffer regions from `regionC` of the GPU `InitData`.

| Pointer | Size | Purpose |
|---------|------|---------|
| `unkptr_8894` | `size_889c` | Counter buffer 1 |
| `unkptr_88a0` | `size_889c` | Counter buffer 2 |
| `unkptr_88a8` | Dynamic | Extended counter data |
| `unkptr_88b4` | 0x1000 | Additional counter data |

**Sources:** [proxyclient/m1n1/trace/agx.py:817-854](), [proxyclient/m1n1/trace/agx.py:435-442]()

## HV-based AGX Trace Scripts

m1n1 includes specialized scripts for launching the hypervisor with GPU tracing enabled. These scripts automate the setup of MMIO tracing, IRQ monitoring, and tracer instantiation.

| Script | Purpose |
|--------|---------|
| `trace_agx.py` | Standard GPU tracing for ASC and SGX. |
| `trace_agx_defer.py` | Defers tracing until after initialization, useful for focused analysis. |
| `trace_agx_pwr.py` | Specifically targets power management and performance state (P-state) analysis. |

### trace_agx.py Implementation
This script initializes the `AGXTracer`, sets up MMIO ranges for the `sgx` and `gfx-asc` devices, and adds HV calls to pause/resume tracing from the guest.

```python
# Example from trace_agx.py
agx_tracer = AGXTracer(hv, "/arm-io/gfx-asc", verbose=1)
agx_tracer.start()

def resume_tracing(ctx):
    agx_tracer.resume()
    return True

hv.add_hvcall(100, resume_tracing)
```

**Sources:** [proxyclient/hv/trace_agx.py:13-39](), [proxyclient/hv/trace_agx_defer.py:9-23](), [proxyclient/hv/trace_agx_pwr.py:13-70]()

---

# Page: Display Controller and Framebuffer

# Display Controller and Framebuffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/experiments/dcp.py](proxyclient/experiments/dcp.py)
- [proxyclient/experiments/dcp_iboot.py](proxyclient/experiments/dcp_iboot.py)
- [proxyclient/experiments/dcpext_iboot.py](proxyclient/experiments/dcpext_iboot.py)
- [proxyclient/hv/trace_dcp.py](proxyclient/hv/trace_dcp.py)
- [proxyclient/m1n1/fw/__init__.py](proxyclient/m1n1/fw/__init__.py)
- [proxyclient/m1n1/fw/afk/__init__.py](proxyclient/m1n1/fw/afk/__init__.py)
- [proxyclient/m1n1/fw/afk/epic.py](proxyclient/m1n1/fw/afk/epic.py)
- [proxyclient/m1n1/fw/afk/rbep.py](proxyclient/m1n1/fw/afk/rbep.py)
- [proxyclient/m1n1/fw/common.py](proxyclient/m1n1/fw/common.py)
- [proxyclient/m1n1/fw/dcp/__init__.py](proxyclient/m1n1/fw/dcp/__init__.py)
- [proxyclient/m1n1/fw/dcp/client.py](proxyclient/m1n1/fw/dcp/client.py)
- [proxyclient/m1n1/fw/dcp/dcpav.py](proxyclient/m1n1/fw/dcp/dcpav.py)
- [proxyclient/m1n1/fw/dcp/dcpep.py](proxyclient/m1n1/fw/dcp/dcpep.py)
- [proxyclient/m1n1/fw/dcp/iboot.py](proxyclient/m1n1/fw/dcp/iboot.py)
- [proxyclient/m1n1/fw/dcp/ipc.py](proxyclient/m1n1/fw/dcp/ipc.py)
- [proxyclient/m1n1/fw/dcp/manager.py](proxyclient/m1n1/fw/dcp/manager.py)
- [proxyclient/m1n1/fw/dcp/parse_log.py](proxyclient/m1n1/fw/dcp/parse_log.py)
- [proxyclient/m1n1/trace/asc.py](proxyclient/m1n1/trace/asc.py)
- [src/afk.c](src/afk.c)
- [src/afk.h](src/afk.h)
- [src/arm_cpu_regs.h](src/arm_cpu_regs.h)
- [src/dcp.c](src/dcp.c)
- [src/dcp.h](src/dcp.h)
- [src/dcp/dpav_ep.c](src/dcp/dpav_ep.c)
- [src/dcp/dpav_ep.h](src/dcp/dpav_ep.h)
- [src/dcp/dptx_phy.c](src/dcp/dptx_phy.c)
- [src/dcp/dptx_phy.h](src/dcp/dptx_phy.h)
- [src/dcp/dptx_port_ep.c](src/dcp/dptx_port_ep.c)
- [src/dcp/dptx_port_ep.h](src/dcp/dptx_port_ep.h)
- [src/dcp/system_ep.c](src/dcp/system_ep.c)
- [src/dcp/system_ep.h](src/dcp/system_ep.h)
- [src/dcp_iboot.c](src/dcp_iboot.c)
- [src/dcp_iboot.h](src/dcp_iboot.h)
- [src/display.c](src/display.c)
- [src/display.h](src/display.h)
- [src/fb.c](src/fb.c)
- [src/fb.h](src/fb.h)
- [src/memory.c](src/memory.c)
- [src/memory.h](src/memory.h)

</details>



## Purpose and Scope

The Display Controller and Framebuffer subsystem in M1N1 is responsible for initializing, configuring, and managing displays on Apple Silicon devices. This includes framebuffer configuration for boot handoff, display mode selection, interaction with Apple's Display Control Processor (DCP), and handling device-specific quirks. The framebuffer configuration is critical for proper boot handoff to the operating system kernel.

This page covers:
- Boot-time framebuffer configuration and device tree setup
- Display controller initialization and DCP communication
- Display mode selection and framebuffer mapping
- DCP firmware interface (iboot/EPIC/AFK protocols)
- DCP IPC tracing and DPTX port endpoints
- Logo display and image blitting

## Boot-Time Framebuffer Configuration

Before the display controller is initialized, M1N1 must configure the framebuffer parameters for boot handoff to the next stage. This involves reading parameters from boot arguments and updating the device tree.

### Framebuffer Parameters
The framebuffer parameters are obtained from the `cur_boot_args.video` structure, containing the base physical address, dimensions, stride, and color depth. M1N1 maps the framebuffer using DART (IOMMU) to ensure both the Display Controller hardware and the DCP can access the same memory region.
Sources: [src/display.c:160-220](), [src/fb.h:10-18]()

### Device Tree Framebuffer Setup
The `dt_set_fb()` function configures the `framebuffer` node in the device tree, setting properties like `reg`, `width`, `height`, `stride`, and `format`. M1N1 typically handles 32-bit (8-bit per channel) and 30-bit (10-bit per channel) color depths.
Sources: [src/display.c:108-112](), [src/fb.c:127-144]()

## Display Controller Architecture

The display controller interfaces with Apple's DCP (Display Control Processor), a specialized coprocessor running RTKit-based firmware. M1N1 manages several display configurations for different SoC generations (M1, M2, M2 Pro/Max/Ultra).

### Display Controller Component Diagram
```mermaid
flowchart TB
    subgraph HW["Hardware Layer"]
        DPTX["DPTX/HDMI Interface"]
        DISP["Display Controller Hardware"]
    end

    subgraph DCP_SUB["DCP Subsystem (dcp_dev_t)"]
        DCP["dcp_init()"]
        DART_DCP["dart_init_adt(dcp_dart)"]
        DART_DISP["dart_init_adt(disp_dart)"]
        IOVAD["iovad_init()"]
        RTKIT["rtkit_init()"]
        AFK["afk_epic_init()"]
    end
    
    subgraph EP["DCP Endpoints"]
        DPAV["dcp_dpav_init()"]
        DPTX_EP["dcp_dptx_init()"]
        SYS_EP["dcp_system_init()"]
    end

    subgraph MEM["Memory Space"]
        FB["Framebuffer Physical Memory"]
        DVA["DART Virtual Address Space"]
    end

    DCP --> DART_DCP
    DCP --> DART_DISP
    DCP --> IOVAD
    DCP --> RTKIT
    DCP --> AFK
    
    AFK --> DPAV
    AFK --> DPTX_EP
    AFK --> SYS_EP
    
    DART_DCP --> DVA
    DART_DISP --> DVA
    DVA --> FB
    
    DPTX_EP --> DPTX
    DISP --> FB
```
Sources: [src/display.c:38-104](), [src/dcp.c:147-235](), [src/dcp.c:95-102]()

## DCP Firmware Interface

The DCP uses a complex layered communication stack. Low-level transport is handled by RTKit, while the upper layers use AFK and EPIC.

### AFK and EPIC Protocols
AFK (Apple Fabric Kernel) provides ring-buffer based communication. EPIC (Extended Peripheral Interconnect) sits on top of AFK, defining message types like `NOTIFY`, `COMMAND`, `REPLY`, and `NOTIFY_ACK`.

- **AFK Ring Buffers**: Managed via `afk_rb_hdr`, which contains read/write pointers and buffer size. Data is transferred in 64-byte blocks.
- **EPIC Messages**: Consist of an `EPICHeader` followed by an `EPICSubHeader`. Subtypes include `ANNOUNCE`, `RETCODE`, and `STD_SERVICE`.

Sources: [src/afk.c:11-48](), [src/afk.c:50-85](), [proxyclient/m1n1/fw/afk/epic.py:12-65]()

### DCP Communication Flow
```mermaid
sequenceDiagram
    participant Host as M1N1 (C/Python)
    participant RTK as RTKit/ASC
    participant AFK as AFK/EPIC Layer
    participant DCP as DCP Firmware

    Host->>RTK: rtkit_send(RBEP_INIT)
    RTK-->>Host: rtkit_recv(RBEP_INIT_ACK)
    Host->>RTK: rtkit_send(RBEP_GETBUF)
    RTK-->>Host: rtkit_recv(RBEP_GETBUF_ACK with DVA)
    Host->>AFK: afk_epic_tx(channel, type, data)
    AFK->>DCP: Write to Ring Buffer + Doorbell
    DCP->>AFK: Update wptr
    AFK-->>Host: EPIC Response/Notify
```
Sources: [src/afk.c:165-269](), [src/afk.c:296-335](), [proxyclient/m1n1/fw/afk/rbep.py:10-40]()

## Display Mode Selection

M1N1 selects display modes by querying the DCP. Timing and color modes are sorted and selected based on validity and compatibility with the available framebuffer.

- **Timing Mode**: M1N1 iterates through available modes, preferring resolutions ≤ 1920x1200 and refresh rates ≤ 60Hz that fit within the allocated VRAM.
- **Color Mode**: Prefers 32bpp (8-bit) or 30-bit color modes, with specific colorimetry and EOTF (Electro-Optical Transfer Function) requirements.

Sources: [src/display.c:108-158](), [proxyclient/m1n1/fw/dcp/iboot.py:61-87]()

## DCP IPC Tracing

M1N1 provides a hypervisor-based tracer for monitoring DCP communication. This is implemented in `trace_dcp.py` and uses `AFKRingBufSniffer` to inspect AFK ring buffers in guest memory.

### IPC Tracing Architecture
```mermaid
flowchart LR
    subgraph Guest["Guest OS (DCP Driver)"]
        G_AFK["AFK Ring Buffer"]
    end
    subgraph Tracer["M1N1 Tracer (trace_dcp.py)"]
        Sniffer["AFKRingBufSniffer"]
        EP["AFKEp"]
        EPIC["EPICServiceTracer"]
    end
    
    Sniffer --"ioread via DART"--> G_AFK
    EP --"handle_ipc()"--> Sniffer
    EPIC --"handle_cmd()/handle_reply()"--> EP
```
Sources: [proxyclient/hv/trace_dcp.py:50-142](), [proxyclient/hv/trace_dcp.py:201-235]()

## DPTX Port Endpoints and External Displays

External displays (HDMI/DisplayPort) are managed through DPTX (DisplayPort Transmitter) endpoints.

### DPTX Initialization
The `dcp_hdmi_dptx_init()` function initializes the DP-to-HDMI GPIOs via SMC, the DPTX PHY, and the DPAV/DPTX endpoints. This allows M1N1 to enable power for external display converters and establish communication with the DPTX hardware.
Sources: [src/dcp.c:28-93](), [src/dcp/dptx_phy.c:11-40]()

## Logo Display and Graphics

M1N1 includes a basic graphics library for blitting images and displaying a boot logo.

- **Logo Assets**: M1N1 supports multiple logo sizes (48, 128, 256 pixels) stored as raw binary blobs.
- **Blitting**: The `fb_blit()` function handles copying pixel data to the framebuffer with support for `PIX_FMT_XRGB` and `PIX_FMT_XBGR` formats.
- **Logo Improvement**: The `fb_improve_logo()` function applies a specific transformation to the original boot logo, likely for aesthetic or branding purposes.

Sources: [src/fb.c:55-71](), [src/fb.c:155-179](), [src/fb.c:263-276]()

## Summary of Key Structures

| Structure | File | Description |
|-----------|------|-------------|
| `fb_t` | [src/fb.h:10-18]() | Core framebuffer parameters (ptr, stride, width, height, size) |
| `dcp_dev_t` | [src/dcp.h:15-42]() | Main DCP device handle containing DART, RTKit, and AFK instances |
| `display_config_t` | [src/display.h:15-30]() | SoC-specific display paths and parameters (ADT paths, PMGR devices) |
| `afk_rb_hdr` | [src/afk.c:11-19]() | AFK ring buffer header for IPC synchronization |
| `epic_hdr` | [src/afk.c:50-56]() | EPIC message header for high-level RPC |
| `dcp_timing_mode_t` | [src/dcp_iboot.h:20-28]() | Display timing parameters (width, height, fps) |

Sources: [src/fb.h:10-18](), [src/dcp.h:15-42](), [src/display.h:15-30](), [src/afk.c:11-19](), [src/afk.c:50-56](), [src/dcp_iboot.h:20-28]()

---

# Page: Peripheral Support

# Peripheral Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpufreq.c](src/cpufreq.c)
- [src/cpufreq.h](src/cpufreq.h)
- [src/hv_vuart.c](src/hv_vuart.c)
- [src/iodev.c](src/iodev.c)
- [src/iodev.h](src/iodev.h)
- [src/pcie.c](src/pcie.c)
- [src/pcie.h](src/pcie.h)
- [src/pmgr.c](src/pmgr.c)
- [src/pmgr.h](src/pmgr.h)
- [src/uartproxy.c](src/uartproxy.c)
- [src/usb.c](src/usb.c)
- [src/usb.h](src/usb.h)
- [src/usb_dwc3.c](src/usb_dwc3.c)
- [src/usb_dwc3.h](src/usb_dwc3.h)
- [src/usb_types.h](src/usb_types.h)

</details>



This page provides an overview of how m1n1 interacts with and manages peripheral devices on Apple Silicon. It covers memory-mapped I/O (MMIO), the I/O device abstraction layer (`iodev`), peripheral discovery via the Apple Device Tree (ADT), and high-level management of hardware like USB, PCIe, and CPU frequency clusters.

For detailed implementation of specific controllers and protocols, see:
* [USB and I/O Device Management](#9.1) — USB DWC3, UART, PCIe, PMGR, I2C, SPI, SPMI.
* [Coprocessors and Specialized Hardware](#9.2) — ASC/RTKit, ISP, AOP, Audio, SMC, SEP.

## Overview of Peripheral Support

In m1n1, a "peripheral" is a hardware component external to the CPU cores but integrated into the SoC. These range from simple UARTs to complex subsystems like the PCIe controller or the Always-On Processor (AOP).

m1n1 interacts with peripherals through three primary layers:
1.  **Memory-Mapped I/O (MMIO)**: Direct register access via defined physical address ranges.
2.  **I/O Device Abstraction (`iodev`)**: A standardized C interface for stream-like devices (UARTs, USB serial, framebuffers).
3.  **Power & Clock Management (PMGR)**: Managing the power state and clock gating for peripherals before they can be accessed.

### Peripheral Abstraction Hierarchy

The following diagram bridges the logical concept of a "Device" to the specific code structures used in m1n1.

**Diagram: Peripheral Software Stack**
```mermaid
graph TD
    subgraph "Logic Space"
        User["Proxy / Console"]
    end

    subgraph "Code Entity Space (iodev.h / iodev.c)"
        IODev["struct iodev"]
        Ops["struct iodev_ops"]
        ID["iodev_id_t (IODEV_UART, IODEV_USB0...)"]
    end

    subgraph "Driver Space"
        UART["src/uart.c"]
        USB["src/usb_dwc3.c"]
        VUART["src/hv_vuart.c"]
        PCIe["src/pcie.c"]
    end

    subgraph "Hardware Space"
        Regs["MMIO Registers"]
        PM["PMGR (src/pmgr.c)"]
    end

    User --> ID
    ID --> IODev
    IODev --> Ops
    Ops --> UART
    Ops --> USB
    Ops --> VUART
    UART --> Regs
    USB --> Regs
    PCIe --> Regs
    UART -.-> PM
    USB -.-> PM
    PCIe -.-> PM
```
Sources: [src/iodev.h:12-44](), [src/iodev.c:26-32](), [src/pmgr.c:196-208]()

## Memory-Mapped I/O and PMGR

Peripherals are mapped into the physical address space. Accessing them usually requires enabling their power domain via the Power Management (PMGR) subsystem.

*   **MMIO Mapping**: The MMU maps peripheral regions (ARM-IO) using specific attributes like `Device-nGnRnE` to ensure strict ordering and no caching.
*   **Power Management**: The `pmgr.c` driver parses the ADT to find "clock-gates" and power domains. Functions like `pmgr_power_enable()` [src/pmgr.c:196-201]() or `pmgr_adt_power_enable()` [src/pmgr.c:267-275]() are used to wake up hardware before initialization.
*   **Recursive Powering**: `pmgr_set_mode_recursive()` handles dependencies where one device requires its parent power domain to be active [src/pmgr.c:151-194]().

Sources: [src/pmgr.c:84-96](), [src/pmgr.h:13-26]()

## I/O Device Abstraction (iodev)

The `iodev` system provides a unified interface for data streams. This allows the m1n1 proxy or console to work over UART, USB, or even a virtualized UART in the hypervisor without changing the core logic.

| Function | Description | Source |
| :--- | :--- | :--- |
| `iodev_read` | Reads data from the device buffer | [src/iodev.c:82-93]() |
| `iodev_write` | Writes data to the device | [src/iodev.c:95-106]() |
| `iodev_can_read` | Polls if data is available | [src/iodev.c:56-67]() |
| `iodev_handle_events` | Processes internal device IRQs/buffers | [src/iodev.c:261-275]() |

### Device Registration
Devices are registered in a global array `iodevs` [src/iodev.c:26-32](). Standard IDs include `IODEV_UART`, `IODEV_USB_VUART`, and `IODEV_FB` (framebuffer) [src/iodev.h:12-21]().

Sources: [src/iodev.h:28-36](), [src/iodev.c:39-54]()

## Key Peripheral Subsystems

### USB and PCIe
m1n1 supports the Synopsys DWC3 USB controller, primarily used for the `uartproxy` interface over USB-C.
*   **USB**: Initialized via `usb_dwc3_init()` [src/usb_dwc3.c:172](). It relies on DART (Apple's IOMMU) for DMA [src/usb.c:65-85]().
*   **PCIe**: The PCIe driver [src/pcie.c]() handles the complex sequence of PHY bringup, LTSSM state transitions, and link training for NVMe or Wi-Fi controllers. It uses specific fuse bits for different SoC generations like T8103 or T6000 [src/pcie.c:113-135]().

**Diagram: USB Bringup Flow**
```mermaid
sequenceDiagram
    participant U as usb.c
    participant P as pmgr.c
    participant D as dart.c
    participant W as usb_dwc3.c

    U->>P: pmgr_adt_power_enable(ATC/DRD/DART)
    U->>D: dart_init_adt()
    U->>U: usb_phy_bringup()
    U->>W: usb_dwc3_init(regs, dart)
    W->>W: dwc3_core_init()
```
Sources: [src/usb.c:126-160](), [src/usb.c:162-173](), [src/usb_dwc3.c:96-136]()

### Virtual UART (vUART)
Used primarily within the hypervisor, the vUART emulates a Samsung-style UART [src/hv_vuart.c:80-134](). It redirects guest UART access to an m1n1 `iodev`, allowing guest logs to be captured via the USB proxy [src/hv_vuart.c:97-100]().

Sources: [src/hv_vuart.c:144-150](), [src/iodev.h:16-16]()

### CPU Frequency (cpufreq)
m1n1 manages CPU cluster P-states (performance states) and features. This involves writing to cluster-specific registers to set desired frequencies and enabling features like APSC (Apple Power State Control) [src/cpufreq.c:132-157]().

Sources: [src/cpufreq.c:80-130](), [src/cpufreq.c:172-217]()

### Specialized Coprocessors
Many Apple peripherals are not directly controlled by the CPU but via coprocessors (like the ASC). m1n1 provides the `RTKit` and `ASC` frameworks to load firmware and communicate with these units (e.g., for GPU or Audio).

For more details, see [Coprocessors and Specialized Hardware](#9.2).

---

# Page: USB and I/O Device Management

# USB and I/O Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.h](config.h)
- [proxyclient/experiments/spi.py](proxyclient/experiments/spi.py)
- [proxyclient/hv/trace_atc.py](proxyclient/hv/trace_atc.py)
- [proxyclient/m1n1/hw/atc.py](proxyclient/m1n1/hw/atc.py)
- [proxyclient/m1n1/hw/dwc3.py](proxyclient/m1n1/hw/dwc3.py)
- [proxyclient/m1n1/hw/spi.py](proxyclient/m1n1/hw/spi.py)
- [src/clk.c](src/clk.c)
- [src/clk.h](src/clk.h)
- [src/cpufreq.c](src/cpufreq.c)
- [src/cpufreq.h](src/cpufreq.h)
- [src/hv_vuart.c](src/hv_vuart.c)
- [src/i2c.c](src/i2c.c)
- [src/i2c.h](src/i2c.h)
- [src/iodev.c](src/iodev.c)
- [src/iodev.h](src/iodev.h)
- [src/pcie.c](src/pcie.c)
- [src/pcie.h](src/pcie.h)
- [src/pmgr.c](src/pmgr.c)
- [src/pmgr.h](src/pmgr.h)
- [src/sio.c](src/sio.c)
- [src/sio.h](src/sio.h)
- [src/spmi.c](src/spmi.c)
- [src/spmi.h](src/spmi.h)
- [src/tps6598x.c](src/tps6598x.c)
- [src/tps6598x.h](src/tps6598x.h)
- [src/uartproxy.c](src/uartproxy.c)
- [src/usb.c](src/usb.c)
- [src/usb.h](src/usb.h)
- [src/usb_dwc3.c](src/usb_dwc3.c)
- [src/usb_dwc3.h](src/usb_dwc3.h)
- [src/usb_types.h](src/usb_types.h)

</details>



The m1n1 codebase implements a flexible I/O device abstraction layer and USB subsystem that provides a unified interface for communication with various types of devices. This system manages physical hardware including USB DWC3 controllers, PCIe bridges, I2C/SPI/SPMI buses, and power management controllers (PMGR), while providing a consistent `iodev` interface for higher-level protocols like the UART proxy and system console.

## I/O Device Abstraction (iodev)

The `iodev` abstraction provides a consistent interface for interacting with different types of physical and virtual devices. This allows the rest of the codebase to perform I/O operations without knowing the specific details of the underlying hardware (UART, USB CDC, Framebuffer, etc.).

### Data Structures and Registry

The system maintains an array of device references `iodevs` indexed by `iodev_id_t` [src/iodev.c:26-32](). Each registered device implements the operations defined in `struct iodev_ops` [src/iodev.h:28-36]().

```mermaid
classDiagram
    class iodev {
        +struct iodev_ops *ops
        +spinlock_t lock
        +iodev_usage_t usage
        +void *opaque
    }
    
    class iodev_ops {
        +ssize_t (*can_read)(void*)
        +bool (*can_write)(void*)
        +ssize_t (*read)(void*, void*, size_t)
        +ssize_t (*write)(void*, const void*, size_t)
        +ssize_t (*queue)(void*, const void*, size_t)
        +void (*flush)(void*)
        +void (*handle_events)(void*)
    }
    
    iodev "1" --> "1" iodev_ops : Contains operations
    
    class "iodev_id_t" {
        <<enumeration>>
        IODEV_UART
        IODEV_DOCKCHANNEL_UART
        IODEV_FB
        IODEV_USB_VUART
        IODEV_USB0...USB7
        IODEV_LOG
    }
```
Sources: [src/iodev.h:12-21](), [src/iodev.h:28-36](), [src/iodev.h:38-44](), [src/iodev.c:26-32]()

### Console Buffer Management

The I/O device system includes a console buffer mechanism (`con_buf`) that ensures output is directed to all devices marked with the `USAGE_CONSOLE` flag [src/iodev.c:155-164](). It maintains separate read pointers (`con_rp`) for each device to handle varying output speeds [src/iodev.c:37]().

| Feature | Implementation |
|---------|----------------|
| Buffer Size | 8192 bytes (`CONSOLE_BUFFER_SIZE`) [src/iodev.c:17]() |
| Write Logic | `iodev_console_write` copies data to `con_buf` and attempts to flush to all active console `iodevs` [src/iodev.c:166-259](). |
| Thread Safety | Uses `console_lock` and checks `mmu_active()` to determine if spinlocks are required [src/iodev.c:168-177](). |

Sources: [src/iodev.c:17-37](), [src/iodev.c:166-259]()

## USB Subsystem Architecture

The USB subsystem supports DWC3 (DesignWare Core USB 3.0) controllers and implements the Communication Device Class (CDC) Abstract Control Model (ACM) for serial communication [src/usb_dwc3.c:132-134]().

### USB Initialization Flow

The system brings up USB controllers by coordinating with the Power Management (PMGR) and DART (IOMMU) subsystems. It enables power for the ATC PHY, DART, and DRD controller before initializing the PHY and the DWC3 core [src/usb.c:126-173]().

```mermaid
sequenceDiagram
    participant U as "usb.c"
    participant P as "pmgr.c"
    participant D as "dart.c"
    participant W as "usb_dwc3.c"

    U->>P: pmgr_adt_power_enable(FMT_ATC_PATH)
    U->>P: pmgr_adt_power_enable(FMT_DRD_PATH)
    U->>U: usb_phy_bringup()
    Note over U: Configures PIPEHANDLER MUX and Reset
    U->>D: dart_init_adt(FMT_DART_PATH)
    U->>W: usb_dwc3_init(drd_regs, usb_dart)
    W->>W: dwc3_core_init()
    W->>W: dwc3_gadget_init()
```
Sources: [src/usb.c:65-85](), [src/usb.c:126-160](), [src/usb.c:162-173](), [src/usb_dwc3.c:918-958]()

### DWC3 Driver Implementation

The DWC3 driver (`src/usb_dwc3.c`) operates the controller in gadget mode, exposing CDC ACM pipes [src/usb_dwc3.c:125-134](). It manages Transfer Request Blocks (TRBs) and ring buffers for data movement [src/usb_dwc3.c:112-123]().

- **Endpoints**: Supports up to 16 endpoints [src/usb_dwc3.c:24](). EP0 handles setup packets, while bulk endpoints handle data for CDC interfaces [src/usb_dwc3.c:62-79]().
- **Memory Layout**: Uses DART-mapped IOVAs for `SCRATCHPAD_IOVA`, `EVENT_BUFFER_IOVA`, and `TRB_BUFFER_IOVA` [src/usb_dwc3.c:57-60]().
- **State Machine**: EP0 state is managed via `enum ep0_state`, transitioning from `IDLE` to `SETUP_HANDLE`, `DATA_SEND/RECV`, and `STATUS` phases [src/usb_dwc3.c:83-94]().

Sources: [src/usb_dwc3.c:24-60](), [src/usb_dwc3.c:83-94](), [src/usb_dwc3.c:114-135]()

## Power Management (PMGR)

The PMGR driver manages the power state and clock gating of various hardware blocks on the SoC [src/pmgr.c:13-17]().

- **Recursive Power-up**: `pmgr_power_enable` uses `pmgr_set_mode_recursive` to enable a device and all its parent power domains [src/pmgr.c:196-201]().
- **ADT Integration**: It parses the Apple Device Tree to find `clock-gates` and `ps-regs` to determine register offsets for specific hardware IDs [src/pmgr.c:210-226]().
- **Device States**: Common states include `PMGR_PS_ACTIVE` (0xF), `PMGR_PS_CLKGATE` (0x4), and `PMGR_PS_PWRGATE` (0x0) [src/pmgr.h:13-15]().

Sources: [src/pmgr.c:13-17](), [src/pmgr.c:150-193](), [src/pmgr.c:196-201](), [src/pmgr.h:13-15]()

## PCIe and Peripheral Interfaces

### PCIe Initialization

The PCIe driver (`src/pcie.c`) handles the bringup of the Apple PCIe controllers [src/pcie.c:240-243]().
- **PHY Setup**: Involves applying "fuses" (calibration data) from the ADT to PHY registers [src/pcie.c:105-135]().
- **Link Training**: Configures the DesignWare core DBI registers and polls `APCIE_PORT_LINKSTS_UP` until the link is established [src/pcie.c:56-59]().
- **Controller Types**: Distinguishes between different SoC generations (T8103, T602x, T8122, T6031) via `struct reg_info` [src/pcie.c:144-209]().

Sources: [src/pcie.c:105-135](), [src/pcie.c:144-209](), [src/pcie.c:221-238]()

### I2C and SPI

- **I2C**: Implements the PASEMI I2C controller [src/i2c.c:10-25](). `i2c_smbus_read/write` functions manage FIFO flags like `PASEMI_TX_FLAG_START` and `PASEMI_TX_FLAG_STOP` to execute transactions [src/i2c.c:130-180]().
- **SPI/SPMI**: SPMI (System Power Management Interface) is used for communicating with PMICs. The driver (`src/spmi.c`) manages bus communication and parity.

Sources: [src/i2c.c:10-25](), [src/i2c.c:130-180](), [src/spmi.c:1-10]()

## UART Proxy and Virtual UART

### UART Proxy Protocol

The UART Proxy (`src/uartproxy.c`) is a command-based protocol that multiplexes m1n1 proxy commands over a single serial link (Physical UART, Dockchannel, or USB) [src/uartproxy.c:125-148]().
- **Packet Format**: Requests start with a sentinel `0xAA55FF` followed by a type (e.g., `REQ_PROXY`, `REQ_MEMREAD`) [src/uartproxy.c:54-59]().
- **Checksums**: Uses a custom `checksum_block` function to validate packet integrity [src/uartproxy.c:82-92]().

Sources: [src/uartproxy.c:54-59](), [src/uartproxy.c:82-92](), [src/uartproxy.c:150-181]()

### Virtual UART (VUART)

The Virtual UART implementation allows a guest OS in the hypervisor to interact with a hardware-like UART interface that is actually backed by an `iodev` [src/iodev.c:23-32](). The hypervisor traps guest access to UART registers and redirects them to `iodev_read` and `iodev_write`.

Sources: [src/iodev.c:23-32](), [src/iodev.h:16]()

## USB-C Management (TPS6598x)

Management of the USB-C physical connector is handled via the TPS6598x controller over I2C [src/tps6598x.c:27-49]().
- **Interrupts**: The driver can disable and restore IRQs to manage state transitions safely [src/tps6598x.c:105-173]().
- **Register Access**: Uses 4-character command codes (e.g., `GAID` for App ID, `SSPS` for power state) to interact with the controller firmware [src/tps6598x.c:175-195]().

Sources: [src/tps6598x.c:27-49](), [src/tps6598x.c:105-173](), [src/tps6598x.c:175-195]()

---

# Page: Coprocessors and Specialized Hardware

# Coprocessors and Specialized Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/experiments/aop_als.py](proxyclient/experiments/aop_als.py)
- [proxyclient/experiments/aop_audio.py](proxyclient/experiments/aop_audio.py)
- [proxyclient/experiments/avd.py](proxyclient/experiments/avd.py)
- [proxyclient/experiments/avd_e.py](proxyclient/experiments/avd_e.py)
- [proxyclient/experiments/avd_fw.py](proxyclient/experiments/avd_fw.py)
- [proxyclient/experiments/cpu_pstate_latencies.py](proxyclient/experiments/cpu_pstate_latencies.py)
- [proxyclient/experiments/cpu_pstates.py](proxyclient/experiments/cpu_pstates.py)
- [proxyclient/experiments/isp.py](proxyclient/experiments/isp.py)
- [proxyclient/experiments/jpeg.py](proxyclient/experiments/jpeg.py)
- [proxyclient/experiments/mtp.py](proxyclient/experiments/mtp.py)
- [proxyclient/experiments/ohmmeter.py](proxyclient/experiments/ohmmeter.py)
- [proxyclient/experiments/prores.py](proxyclient/experiments/prores.py)
- [proxyclient/experiments/scaler.py](proxyclient/experiments/scaler.py)
- [proxyclient/experiments/smc.py](proxyclient/experiments/smc.py)
- [proxyclient/experiments/speaker_amp.py](proxyclient/experiments/speaker_amp.py)
- [proxyclient/hv/trace_aop.py](proxyclient/hv/trace_aop.py)
- [proxyclient/hv/trace_avd.py](proxyclient/hv/trace_avd.py)
- [proxyclient/hv/trace_codecs.py](proxyclient/hv/trace_codecs.py)
- [proxyclient/hv/trace_isp.py](proxyclient/hv/trace_isp.py)
- [proxyclient/hv/trace_prores.py](proxyclient/hv/trace_prores.py)
- [proxyclient/hv/trace_smc.py](proxyclient/hv/trace_smc.py)
- [proxyclient/m1n1/fw/aop/__init__.py](proxyclient/m1n1/fw/aop/__init__.py)
- [proxyclient/m1n1/fw/aop/base.py](proxyclient/m1n1/fw/aop/base.py)
- [proxyclient/m1n1/fw/aop/ipc.py](proxyclient/m1n1/fw/aop/ipc.py)
- [proxyclient/m1n1/fw/asc/__init__.py](proxyclient/m1n1/fw/asc/__init__.py)
- [proxyclient/m1n1/fw/asc/base.py](proxyclient/m1n1/fw/asc/base.py)
- [proxyclient/m1n1/fw/asc/crash.py](proxyclient/m1n1/fw/asc/crash.py)
- [proxyclient/m1n1/fw/asc/ioreporting.py](proxyclient/m1n1/fw/asc/ioreporting.py)
- [proxyclient/m1n1/fw/asc/kdebug.py](proxyclient/m1n1/fw/asc/kdebug.py)
- [proxyclient/m1n1/fw/asc/mgmt.py](proxyclient/m1n1/fw/asc/mgmt.py)
- [proxyclient/m1n1/fw/asc/oslog.py](proxyclient/m1n1/fw/asc/oslog.py)
- [proxyclient/m1n1/fw/asc/syslog.py](proxyclient/m1n1/fw/asc/syslog.py)
- [proxyclient/m1n1/fw/avd/__init__.py](proxyclient/m1n1/fw/avd/__init__.py)
- [proxyclient/m1n1/fw/avd/decoder.py](proxyclient/m1n1/fw/avd/decoder.py)
- [proxyclient/m1n1/fw/isp/__init__.py](proxyclient/m1n1/fw/isp/__init__.py)
- [proxyclient/m1n1/fw/isp/isp_base.py](proxyclient/m1n1/fw/isp/isp_base.py)
- [proxyclient/m1n1/fw/isp/isp_chan.py](proxyclient/m1n1/fw/isp/isp_chan.py)
- [proxyclient/m1n1/fw/isp/isp_cmd.py](proxyclient/m1n1/fw/isp/isp_cmd.py)
- [proxyclient/m1n1/fw/isp/isp_opcodes.py](proxyclient/m1n1/fw/isp/isp_opcodes.py)
- [proxyclient/m1n1/fw/isp/isp_vid.py](proxyclient/m1n1/fw/isp/isp_vid.py)
- [proxyclient/m1n1/fw/mtp.py](proxyclient/m1n1/fw/mtp.py)
- [proxyclient/m1n1/fw/smc.py](proxyclient/m1n1/fw/smc.py)
- [proxyclient/m1n1/hw/admac.py](proxyclient/m1n1/hw/admac.py)
- [proxyclient/m1n1/hw/asc.py](proxyclient/m1n1/hw/asc.py)
- [proxyclient/m1n1/hw/codecs/__init__.py](proxyclient/m1n1/hw/codecs/__init__.py)
- [proxyclient/m1n1/hw/codecs/cs42l84.py](proxyclient/m1n1/hw/codecs/cs42l84.py)
- [proxyclient/m1n1/hw/codecs/ssm3515.py](proxyclient/m1n1/hw/codecs/ssm3515.py)
- [proxyclient/m1n1/hw/dart8110.py](proxyclient/m1n1/hw/dart8110.py)
- [proxyclient/m1n1/hw/i2c.py](proxyclient/m1n1/hw/i2c.py)
- [proxyclient/m1n1/hw/isp.py](proxyclient/m1n1/hw/isp.py)
- [proxyclient/m1n1/hw/jpeg.py](proxyclient/m1n1/hw/jpeg.py)
- [proxyclient/m1n1/hw/nco.py](proxyclient/m1n1/hw/nco.py)
- [proxyclient/m1n1/hw/prores.py](proxyclient/m1n1/hw/prores.py)
- [proxyclient/m1n1/hw/scaler.py](proxyclient/m1n1/hw/scaler.py)
- [proxyclient/m1n1/hw/sep.py](proxyclient/m1n1/hw/sep.py)
- [proxyclient/m1n1/trace/isp.py](proxyclient/m1n1/trace/isp.py)
- [proxyclient/tools/codecshell.py](proxyclient/tools/codecshell.py)
- [proxyclient/tools/smccli.py](proxyclient/tools/smccli.py)
- [src/asc.c](src/asc.c)
- [src/asc.h](src/asc.h)
- [src/nvme.c](src/nvme.c)
- [src/nvme.h](src/nvme.h)
- [src/rtkit.c](src/rtkit.c)
- [src/rtkit.h](src/rtkit.h)
- [src/smc.c](src/smc.c)
- [src/smc.h](src/smc.h)

</details>



This page documents the m1n1 implementation and support for Apple Silicon's diverse ecosystem of coprocessors and specialized hardware accelerators. These blocks typically utilize the Apple System Controller (ASC) for management and the RTKit real-time operating system framework for communication.

## Coprocessor Infrastructure: ASC and RTKit

Most specialized blocks (GPU, ISP, AVD, etc.) are managed by a dedicated ARM core running Apple's proprietary RTKit firmware. Communication is handled via mailboxes (ASC) and a standardized messaging protocol (RTKit).

### Apple System Controller (ASC)
The ASC provides the low-level mailbox hardware for bidirectional communication between the Application Processor (AP) and the Integrated Output Processor (IOP).

*   **Mailbox Control**: Manages "A2I" (AP to IOP) and "I2A" (IOP to AP) channels [src/asc.c:14-24]().
*   **CPU Management**: Functions like `asc_cpu_start` and `asc_cpu_stop` control the power state of the coprocessor core [src/asc.c:69-77]().
*   **Messaging**: `asc_send` and `asc_recv` handle the raw 64-bit + 32-bit message pairs [src/asc.c:89-131]().

### RTKit Framework
RTKit sits on top of ASC to provide structured services such as logging, crash reporting, and power management.

*   **Endpoints**: RTKit uses "endpoints" (EP) to multiplex services. Common ones include Management (0), CrashLog (1), SysLog (2), and IOReporter (4) [src/rtkit.c:22-27]().
*   **Memory Management**: RTKit devices use either a DART (IOMMU) or SART (Streaming Aperture) to access system memory. The `rtkit_map` function abstracts these translations [src/rtkit.c:195-225]().
*   **Initialization**: `rtkit_init` sets up the `rtkit_dev` structure and associates it with its ASC and IOMMU hardware [src/rtkit.c:129-169]().

**ASC/RTKit Communication Flow**
Title: ASC and RTKit Entity Relationship
```mermaid
graph TD
    subgraph "ApplicationProcessor(AP)-m1n1Space"
        A["rtkit_dev_t(C) / StandardASC(Py)"] -- "uses" --> B["asc_dev_t(C) / ASC(Py)"]
        A -- "maps via" --> C["dart_dev_t / sart_dev_t"]
        D["StandardASC"] -- "manages" --> E["ASCBaseEndpoint"]
    end

    subgraph "IntegratedOutputProcessor(IOP)-FirmwareSpace"
        F["RTKit_OS"] -- "EP_0" --> G["ASCManagementEndpoint"]
        F -- "EP_1" --> H["ASCCrashLogEndpoint"]
        F -- "EP_2" --> I["ASCSysLogEndpoint"]
    end

    B <== "asc_send / asc_recv" ==> F
```
Sources: [src/asc.c:26-57](), [src/rtkit.c:83-104](), [proxyclient/m1n1/fw/asc/__init__.py:18-48](), [src/rtkit.c:129-169]()

## Media and Graphics Accelerators

### ProRes Accelerator (APR)
The ProRes engine (APR) is a hardware accelerator for Apple's ProRes video codec. It uses a descriptor ring-based DMA interface.

*   **Descriptor Ring**: Managed via `DR_ADDR_LO/HI`, `DR_HEAD`, and `DR_TAIL` registers [proxyclient/m1n1/hw/prores.py:118-123]().
*   **Encoders**: Supports complex metadata structures like `EncodeNotRawDescriptor` which define surface widths, strides, and luma/chroma IOVAs [proxyclient/m1n1/hw/prores.py:7-96]().
*   **Experiments**: Implementation in `prores.py` demonstrates setting up DART mappings via `DART8110` and applying hardware tunables to initialize the engine [proxyclient/experiments/prores.py:29-90]().

### JPEG Engine
The JPEG block provides hardware-accelerated encoding and decoding. It supports various subsampling modes (4:4:4, 4:2:2, 4:2:0).

*   **Interface**: Controlled via `JPEGRegs` in the hardware abstraction layer [proxyclient/m1n1/hw/jpeg.py]().
*   **Data Flow**: Involves mapping input bitstreams and output pixel surfaces (RGBA, YUV planar, etc.) through the DART [proxyclient/experiments/jpeg.py:170-210]().

### Video Decoder (AVD) and Scaler
*   **AVD**: Handles H.264, HEVC, and other formats. Managed via RTKit through the `AVDDecoder` class [proxyclient/m1n1/fw/avd/decoder.py]().
*   **Scaler**: A dedicated block for image resizing and swizzling. It features multiple planes (SRC/DST) and transformation controls (flip/rotate) [proxyclient/experiments/scaler.py:133-232]().

## Audio Subsystem (ADMAC and MCA)

Audio on Apple Silicon involves the **ADMAC** (Audio DMA Controller) and **MCA** (Multi-Channel Audio) blocks.

### ADMAC
A multi-channel DMA engine specifically for audio data.
*   **Channels**: Each channel (`ADMACChannel`) has a descriptor ring (`CHAN_DESC_RING`) and a report ring (`CHAN_REPORT_RING`) [proxyclient/m1n1/hw/admac.py:101-102, 190]().
*   **Descriptors**: `ADMACDescriptor` objects define the memory address and length for DMA transfers [proxyclient/m1n1/hw/admac.py:129-144]().
*   **SRAM**: ADMAC uses internal SRAM carveouts for buffering, configured via `CHAN_SRAM_CARVEOUT` [proxyclient/m1n1/hw/admac.py:96]().

### MCA and Codecs
*   **MCA**: Manages the serial protocols (I2S/TDM) and clock generation (NCO). Controlled via `MCACluster` [proxyclient/m1n1/hw/mca.py]().
*   **Codecs**: External codecs (like the TAS5770L speaker amp) are controlled via I2C [proxyclient/experiments/speaker_amp.py:114-135]().

Sources: [proxyclient/m1n1/hw/admac.py:67-113](), [proxyclient/experiments/speaker_amp.py:56-101]()

## Storage: NVMe
Apple's NVMe controller is a custom block that integrates an ASC/RTKit coprocessor (ANS) and a specialized MMU (NVMMU).

*   **Queue Management**: Uses `apple_nvmmu_tcb` (Task Control Blocks) to manage DMA operations [src/nvme.c:94-106]().
*   **Submission**: Commands are written to a linear Submission Queue (SQ) and triggered via doorbell registers like `NVME_DB_LINEAR_ASQ` [src/nvme.c:234-237]().
*   **Initialization**: The sequence involves powering the ANS coprocessor, initializing RTKit, and then enabling the NVMe controller logic [src/nvme.c:354-410]().

**NVMe Submission Logic**
Title: NVMe Command Path
```mermaid
graph LR
    subgraph "m1n1_Driver"
        CMD["nvme_command"] --> EXEC["nvme_exec_command"]
    end

    subgraph "Hardware_Registers"
        EXEC -- "write tag" --> ASQ["NVME_DB_LINEAR_ASQ"]
        EXEC -- "write TCB" --> NVMMU["NVMMU_ASQ_BASE"]
    end

    subgraph "ANS_Coprocessor"
        ASQ --> FW["ANS_Firmware"]
        FW -- "DMA read" --> TCB["apple_nvmmu_tcb"]
    end
```
Sources: [src/nvme.c:68-106](), [src/nvme.c:211-263]()

## Always-On Processor (AOP) and SMC

### Always-On Processor (AOP)
The AOP is a low-power core that handles sensors (ALS, accelerometers) and audio triggers while the main system is asleep.
*   **IPC**: Communication uses a dedicated AOP IPC protocol [proxyclient/m1n1/fw/aop/ipc.py]().

### System Management Controller (SMC)
The SMC on Apple Silicon is a software service running on a coprocessor (usually AOP).
*   **Keys**: It uses a Key-Value store interface for system parameters (battery, thermal, power) [proxyclient/m1n1/fw/smc.py]().

## Security and System: SEP and MTP

### Secure Enclave Processor (SEP)
The SEP handles cryptographic operations and secure boot. m1n1 interacts with SEP via `SEPRegs` primarily for power management and state handoff [proxyclient/m1n1/hw/sep.py]().

### Multitouch Processor (MTP)
The MTP handles input from trackpads and keyboards.
*   **Protocol**: Uses a packet-based protocol over an ASC-managed transport [proxyclient/m1n1/fw/mtp.py]().
*   **HID**: Experiments in `mtp.py` demonstrate parsing MTP packets into HID events [proxyclient/experiments/mtp.py]().

## Specialized Hardware Summary Table

| Subsystem | Coprocessor | Driver/HAL | Key Function/Class |
| :--- | :--- | :--- | :--- |
| **ISP** | ISP IOP | `isp.py` | `ISPTracer` |
| **NVMe** | ANS2 | `nvme.c` | `nvme_exec_command` |
| **ProRes** | APR IOP | `prores.py` | `ProResRegs` |
| **Audio** | SIO IOP | `admac.py` | `ADMACChannel` |
| **Video** | AVD IOP | `decoder.py` | `AVDDecoder` |
| **DART** | N/A | `dart8110.py`| `DART8110` |
| **Always-On** | AOP | `ipc.py` | `AOPStack` |

Sources: [src/nvme.c:211](), [proxyclient/m1n1/hw/admac.py:190](), [proxyclient/m1n1/hw/prores.py:99](), [proxyclient/m1n1/fw/asc/__init__.py:18](), [proxyclient/m1n1/hw/dart8110.py:121]()

---

# Page: Utility Systems and Libraries

# Utility Systems and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [proxyclient/experiments/touchbar_apple_prepare.sh](proxyclient/experiments/touchbar_apple_prepare.sh)
- [proxyclient/experiments/touchbar_bad_apple.py](proxyclient/experiments/touchbar_bad_apple.py)
- [proxyclient/experiments/touchbar_rainbow.py](proxyclient/experiments/touchbar_rainbow.py)
- [proxyclient/m1n1/gpiola.py](proxyclient/m1n1/gpiola.py)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/src/chainload.rs](rust/src/chainload.rs)
- [rust/src/dlmalloc.rs](rust/src/dlmalloc.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [src/math/exp2f_data.c](src/math/exp2f_data.c)
- [src/math/exp2f_data.h](src/math/exp2f_data.h)
- [src/math/expf.c](src/math/expf.c)
- [src/math/libm.h](src/math/libm.h)
- [src/math/powf.c](src/math/powf.c)
- [src/math/powf_data.c](src/math/powf_data.c)
- [src/math/powf_data.h](src/math/powf_data.h)
- [src/minilzlib/inputbuf.c](src/minilzlib/inputbuf.c)
- [src/minilzlib/minlzlib.h](src/minilzlib/minlzlib.h)
- [src/minilzlib/minlzma.h](src/minilzlib/minlzma.h)
- [src/minilzlib/xzstream.c](src/minilzlib/xzstream.c)
- [src/string.c](src/string.c)
- [src/tinf/tinf.h](src/tinf/tinf.h)
- [src/tinf/tinfgzip.c](src/tinf/tinfgzip.c)
- [src/tinf/tinflate.c](src/tinf/tinflate.c)
- [src/tinf/tinfzlib.c](src/tinf/tinfzlib.c)
- [src/types.h](src/types.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [src/utils_asm.S](src/utils_asm.S)
- [sysinc/endian.h](sysinc/endian.h)
- [sysinc/math.h](sysinc/math.h)
- [sysinc/string.h](sysinc/string.h)

</details>



The m1n1 project includes a comprehensive set of utility systems and libraries that provide essential functionality used throughout the codebase. These utilities form the foundation for hardware interaction, data manipulation, debugging, and system monitoring. This page describes the core low-level utilities including register access, memory operations, timing, synchronization, and helper functions.

## Overview

The utility systems in M1N1 can be divided into several categories:

1.  **Core C Utilities** - Low-level functions for memory access, register manipulation, timing, and debugging.
2.  **Rust Utilities** - Memory allocation via `dlmalloc`, floating point support, and panic handling.
3.  **Standard Library Shims** - Embedded implementations of `string.h` and `math.h` suitable for a bare-metal environment.
4.  **Hardware Analysis Tools** - Logic analyzer implementations and specialized tracing utilities.

### Utility System Architecture

```mermaid
graph TD
    subgraph "Core C Utilities [src/utils.c]"
        C_MEM["Memory Access Functions"]
        C_REG["Register Manipulation"]
        C_TIME["Timing Functions"]
        C_DBG["Debug Utilities"]
        C_SYNC["Synchronization"]
    end

    subgraph "Rust Runtime [rust/src/lib.rs]"
        R_ALLOC["DLMalloc Allocator"]
        R_PANIC["Panic Handler"]
        R_FLOAT["Float Support"]
    end

    subgraph "Standard Libs [src/string.c, src/math/]"
        STR["String Library"]
        MATH["Math Library (libm)"]
    end

    subgraph "Hardware Analysis [proxyclient/m1n1/gpiola.py]"
        GPIO_LA["GPIOLogicAnalyzer"]
        VCD_GEN["VCD Generator"]
    end

    C_MEM --> R_ALLOC
    STR --> C_DBG
    C_REG --> GPIO_LA
```

Sources: [src/utils.h:1-10](), [src/utils.c:1-12](), [rust/src/lib.rs:1-35](), [proxyclient/m1n1/gpiola.py:9-32]()

## Core C Utilities

The C utilities provide fundamental low-level functions needed for system initialization, memory management, and hardware control.

### Memory Access Functions

The core memory access functions provide type-specific read and write operations for interacting with hardware registers and memory-mapped I/O (MMIO). These functions are implemented as inline assembly in `src/utils.h` to ensure proper memory ordering and atomic operations.

#### Memory Access API

| Function | Description | Implementation |
| :--- | :--- | :--- |
| `read64(addr)` | Read 64-bit value from address | `ldr %0, [%1]` [src/utils.h:30-35]() |
| `write64(addr, data)` | Write 64-bit value to address | `str %0, [%1]` [src/utils.h:37-40]() |
| `read32(addr)` | Read 32-bit value from address | `ldr %w0, [%1]` [src/utils.h:85-90]() |
| `write32(addr, data)` | Write 32-bit value to address | `str %w0, [%1]` [src/utils.h:92-95]() |
| `read16(addr)` | Read 16-bit value from address | `ldrh %w0, [%1]` [src/utils.h:140-145]() |
| `write16(addr, data)` | Write 16-bit value to address | `strh %w0, [%1]` [src/utils.h:147-150]() |
| `read8(addr)` | Read 8-bit value from address | `ldrb %w0, [%1]` [src/utils.h:197-202]() |
| `write8(addr, data)` | Write 8-bit value to address | `strb %w0, [%1]` [src/utils.h:204-207]() |

**Bit Manipulation Functions**
The header also provides atomic-like read-modify-write helpers using `orr` (set) and `bic` (clear) instructions:
*   `set64/32/16/8`: Sets bits [src/utils.h:42-52](), [src/utils.h:103-113]().
*   `clear64/32/16/8`: Clears bits [src/utils.h:54-64](), [src/utils.h:115-125]().
*   `mask64/32/16/8`: Clears and sets bits in one operation [src/utils.h:66-77](), [src/utils.h:127-138]().

#### Bulk Memory Operations
Optimized assembly implementations for bulk operations are provided in `src/utils_asm.S`. These use `ldp`/`stp` for 128-bit moves and standard `ldr`/`str` for smaller widths.

| Function | Description | Source |
| :--- | :--- | :--- |
| `memcpy128` | Copy in 16-byte chunks | [src/utils_asm.S:7-18]() |
| `memcpy64` | Copy in 8-byte chunks | [src/utils_asm.S:19-29]() |
| `memset64` | Fill with 8-byte pattern | [src/utils_asm.S:31-41]() |
| `memset8` | Fill with 1-byte pattern | [src/utils_asm.S:100-110]() |

### Timing and Synchronization

#### Timing Functions
M1n1 uses the ARM generic timer (`CNTPCT_EL0`) and frequency register (`CNTFRQ_EL0`) for delays and timeouts.

*   `udelay(u32 d)`: Busy-waits for `d` microseconds [src/utils.c:95-102]().
*   `timeout_calculate(u32 usec)`: Returns a future tick value [src/utils.c:116-120]().
*   `timeout_expired(u64 timeout)`: Returns true if the current tick exceeds `timeout` [src/utils.c:122-127]().

#### Synchronization Primitives
M1n1 implements a recursive spinlock using `ldaxr` (Load-Acquire Exclusive) and `stxr` (Store Exclusive) in `src/utils.c`.

*   `spin_lock(spinlock_t *lock)`: Acquires the lock. If the current CPU already owns it, increments `count` [src/utils.c:141-170]().
*   `spin_unlock(spinlock_t *lock)`: Decrements `count` and releases the lock if it reaches zero [src/utils.c:172-179]().

### Standard Libraries (C)

#### String Library (`src/string.c`)
A minimal implementation of the C standard string library, providing:
*   Memory operations: `memcpy`, `memmove`, `memcmp`, `memset`, `memchr` [src/string.c:9-83]().
*   String operations: `strcpy`, `strncpy`, `strcmp`, `strncmp`, `strlen`, `strnlen`, `strchr`, `strrchr`, `strstr` [src/string.c:85-214]().
*   `atol`: A naive ASCII to long converter [src/string.c:216-233]().

#### Math Library (`src/math/`)
M1n1 includes a port of `libm` components for floating-point math.
*   `expf(float)` [src/math/expf.c:1-5]().
*   `powf(float, float)` [src/math/powf.c:1-5]().
*   Definitions for `NAN` and `INFINITY` [sysinc/math.h:6-12]().

## Rust Infrastructure

The Rust implementation in m1n1 provides a safe environment for high-level logic (like AGX management or ADT parsing) while maintaining bare-metal compatibility.

*   **Global Allocator**: Uses `DLMalloc` as the `#[global_allocator]` [rust/src/lib.rs:34-35]().
*   **Panic Handling**: The `panic` function prints the panic info via `println!` and calls `flush_and_reboot()` [rust/src/lib.rs:42-47]().
*   **Allocation Error**: Handles OOM by panicking with the requested layout size [rust/src/lib.rs:49-53]().

## Hardware Analysis Utilities

### GPIO Logic Analyzer
The `GPIOLogicAnalyzer` class in `proxyclient/m1n1/gpiola.py` allows for high-speed sampling of GPIO pins and MMIO registers by JIT-compiling ARM assembly and running it on a secondary CPU core.

*   **Assembly Generation**: Dynamically builds a loop that samples pins and registers, storing them in a buffer [proxyclient/m1n1/gpiola.py:45-137]().
*   **VCD Export**: Converts captured data into Value Change Dump (VCD) format for viewing in tools like GTKWave [proxyclient/m1n1/gpiola.py:164-230]().

### Mapping Entity to Code Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        REG_RW["Register Read/Write"]
        HEX_DUMP["Memory Inspection"]
        LOCK["Multicore Sync"]
        TIMER["Microsecond Delay"]
        MALLOC["Memory Allocation"]
    end

    subgraph "Code Entity Space"
        REG_RW --- read32["read32() in src/utils.h"]
        REG_RW --- write32["write32() in src/utils.h"]
        HEX_DUMP --- hexdump_c["hexdump() in src/utils.c"]
        LOCK --- spin_lock["spin_lock() in src/utils.c"]
        TIMER --- udelay["udelay() in src/utils.c"]
        MALLOC --- DLMalloc["DLMalloc in rust/src/dlmalloc.rs"]
    end
```

Sources: [src/utils.h:85-95](), [src/utils.c:26-49](), [src/utils.c:95-102](), [src/utils.c:141-170](), [rust/src/lib.rs:34-35]()

## Miscellaneous Helpers

*   `ALIGN_UP(x, a)` / `ALIGN_DOWN(x, a)`: Macros for address alignment [src/utils.h:22-23]().
*   `ARRAY_SIZE(s)`: Calculates number of elements in a static array [src/utils.h:20]().
*   `is_heap(void *addr)`: Determines if an address belongs to the m1n1 heap region [src/utils.c:181-188]().
*   `top_of_memory_alloc(size_t size)`: Allocates memory from the top of available RAM, moving down and inserting guard pages [src/utils.c:206-223]().
*   `BIT(x)` / `GENMASK(msb, lsb)`: Bit manipulation macros [src/types.h:52-54]().
*   `FIELD_PREP(field, val)` / `FIELD_GET(field, val)`: Bitfield extraction and preparation [src/types.h:56-57]().

Sources: [src/utils.h:20-23](), [src/utils.c:181-223](), [src/types.h:52-57]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [m1n1.conf.example](m1n1.conf.example)
- [proxyclient/hv/README.md](proxyclient/hv/README.md)
- [proxyclient/hv/trace_all.py](proxyclient/hv/trace_all.py)
- [proxyclient/hv/trace_dart.py](proxyclient/hv/trace_dart.py)
- [proxyclient/m1n1/constructutils.py](proxyclient/m1n1/constructutils.py)
- [proxyclient/m1n1/fw/agx/handoff.py](proxyclient/m1n1/fw/agx/handoff.py)
- [proxyclient/m1n1/hw/dart.py](proxyclient/m1n1/hw/dart.py)
- [proxyclient/m1n1/hw/dart8020.py](proxyclient/m1n1/hw/dart8020.py)
- [proxyclient/m1n1/hw/uat.py](proxyclient/m1n1/hw/uat.py)
- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [proxyclient/m1n1/proxyutils.py](proxyclient/m1n1/proxyutils.py)
- [proxyclient/m1n1/shell.py](proxyclient/m1n1/shell.py)
- [proxyclient/m1n1/trace/__init__.py](proxyclient/m1n1/trace/__init__.py)
- [proxyclient/m1n1/trace/agx.py](proxyclient/m1n1/trace/agx.py)
- [proxyclient/m1n1/trace/dart.py](proxyclient/m1n1/trace/dart.py)
- [proxyclient/m1n1/utils.py](proxyclient/m1n1/utils.py)
- [rust/src/adt.rs](rust/src/adt.rs)
- [src/adt.c](src/adt.c)
- [src/adt.h](src/adt.h)
- [src/chickens.c](src/chickens.c)
- [src/cpu_regs.h](src/cpu_regs.h)
- [src/exception.c](src/exception.c)
- [src/exception.h](src/exception.h)
- [src/exception_asm.S](src/exception_asm.S)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_asm.S](src/hv_asm.S)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/kboot.c](src/kboot.c)
- [src/main.c](src/main.c)
- [src/midr.h](src/midr.h)
- [src/mitigations.c](src/mitigations.c)
- [src/mitigations.h](src/mitigations.h)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/smp.c](src/smp.c)
- [src/smp.h](src/smp.h)
- [src/soc.h](src/soc.h)
- [src/startup.c](src/startup.c)
- [src/uartproxy.h](src/uartproxy.h)
- [src/vsprintf.c](src/vsprintf.c)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `m1n1` project. It serves as a technical reference for engineers onboarding to the Apple Silicon firmware environment.

## Core System Terms

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **ADT** | **Apple Device Tree**. A proprietary binary format used by Apple's bootloaders (iBoot) to describe hardware. `m1n1` parses this to discover registers, interrupts, and power domains. | [src/adt.c:1-5]() |
| **Proxy** | The communication protocol and system that allows a host computer to control `m1n1` over USB or UART. It enables remote memory access, function calls, and hardware manipulation. | [src/proxy.c:34-41]() |
| **Chicken Bits** | Implementation-defined CPU registers (usually prefixed with `SYS_IMP_APL_`) used to enable/disable specific hardware features or workarounds for CPU errata. | [src/chickens.c:171-180]() |
| **DART** | **Device Address Resolution Table**. Apple's implementation of an IOMMU, used to provide virtual memory mapping for peripherals like USB, PCIe, and the GPU. | [src/kboot.c:19-27]() |
| **PMGR** | **Power Management Manager**. The subsystem responsible for clock gating, power domains, and resetting hardware blocks. | [src/kboot.c:21-21]() |
| **VIC / AIC** | **Apple Interrupt Controller**. The proprietary interrupt controller used in Apple Silicon SoCs. | [src/exception.c:4-5]() |
| **GXF** | **Guard eXecution Framework**. A proprietary Apple hardware feature that provides additional protection levels (Guard Levels) within an Exception Level (e.g., GL1, GL2). | [src/gxf.c:1-10]() |
| **Kboot** | The subsystem in `m1n1` responsible for preparing the environment to boot a Linux kernel, including FDT generation and initrd setup. | [src/kboot.c:1-5]() |

---

## Technical Concept Mapping

The following diagram bridges natural language hardware concepts to their specific implementation entities within the `m1n1` codebase.

### Hardware-to-Code Entity Map
```mermaid
graph TD
    subgraph "Hardware_Domain"
        ["Apple Silicon CPU"]
        ["IOMMU"]
        ["Power/Clock Management"]
        ["Apple Device Tree"]
    end

    subgraph "Code_Entity_Space_m1n1"
        init_cpu["init_cpu() in chickens.c"]
        dart_init["dart_init() in dart.c"]
        pmgr_enable["pmgr_adt_power_enable() in pmgr.c"]
        adt_parse["ADTNode in rust/src/adt.rs"]
    end

    ["Apple Silicon CPU"] --> init_cpu
    ["IOMMU"] --> dart_init
    ["Power/Clock Management"] --> pmgr_enable
    ["Apple Device Tree"] --> adt_parse
```
**Sources:** [src/chickens.c:173-182](), [src/proxy.h:125-129](), [src/proxy.h:107-112](), [rust/src/adt.rs:25-28]()

---

## Proxy and Communication

The **Proxy** system is the heart of `m1n1`'s debugging capabilities. It uses a request/reply mechanism defined by `ProxyRequest` and `ProxyReply` structures.

### Proxy Flow Diagram
```mermaid
sequenceDiagram
    participant Host as "Python Client (proxyclient/m1n1/proxy.py)"
    participant Dev as "m1n1 (src/proxy.c)"
    participant HW as "Hardware / Memory"

    Host->>Dev: Send UartInterface.cmd(REQ_PROXY, payload)
    Note over Dev: proxy_process() dispatches opcode
    Dev->>HW: write64() / read64() / call()
    HW-->>Dev: Data / Retval
    Dev->>Host: Send ProxyReply (opcode, status, retval)
```
**Sources:** [src/proxy.c:34-41](), [proxyclient/m1n1/proxy.py:201-211](), [src/proxy.h:183-192]()

---

## AGX (GPU) Specific Jargon

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **UAT** | **Unified Address Translation**. The GPU-specific MMU and page table format used by Apple's AGX GPUs. | [proxyclient/m1n1/hw/uat.py:5-10]() |
| **ASC** | **Apple System Coprocessor**. A dedicated microcontroller (often ARM-based) that manages the GPU firmware and power states. | [proxyclient/m1n1/trace/agx.py:4-8]() |
| **Kick** | A doorbell mechanism used to notify the GPU/firmware that new work is available in a command queue. | [proxyclient/m1n1/trace/agx.py:56-62]() |
| **RTKit** | A proprietary real-time operating system framework used by Apple for various coprocessors (GPU, NVMe, DCP). | [src/rtkit.c:1-10]() |

---

## Exception and Execution States

`m1n1` operates across multiple ARM Exception Levels and Apple-specific Guard Levels.

| Symbol | Description | Implementation |
|:---|:---|:---|
| `exc_guard` | A software flag used to handle expected data aborts during memory probing. | [src/exception.c:21-22]() |
| `VBAR_EL1` | Vector Base Address Register for EL1. Points to `_vectors_start`. | [src/exception.c:126-132]() |
| `SPSR_EL12` | Saved Program Status Register for EL1 when running under EL2 (Host/Hypervisor). | [src/exception.c:193-195]() |
| `GUARD_MARK` | A state for `exc_guard` that marks a memory access as potentially failing. | [src/proxy.c:145-147]() |

### Exception Handling Logic
```mermaid
graph TD
    ["Exception Occurs"] --> B{"exc_guard State?"}
    B -- "GUARD_SKIP" --> C["Increment PC & Return"]
    B -- "GUARD_MARK" --> D["Set exc_count & Return"]
    B -- "GUARD_OFF" --> E["Panic / print_regs()"]
    E --> F["Reboot"]
```
**Sources:** [src/exception.c:21-25](), [src/proxy.c:127-160](), [src/exception.c:185-225]()

---

## Build and Utility Definitions

*   **Heapblock**: A simple, linear allocator used before the full `dlmalloc` heap is initialized. [src/heapblock.c:1-10]()
*   **iodev**: An abstraction layer for console I/O, supporting UART, USB-VUART, and framebuffers. [src/iodev.c:1-15]()
*   **m1n1.macho**: The final executable format uploaded to Apple Silicon devices via `kmutil` or `m1n1loader`. [Makefile:194-194]()
*   **Chainloading**: The process where `m1n1` loads another version of itself or a different bootloader into memory and executes it. [src/chainload.c:1-10]()
*   **Spin Table**: A structure used during SMP (Symmetric Multi-Processing) startup to manage secondary CPU entry and command execution. [src/smp.c:30-36]()

**Sources:** [src/heapblock.c:1-10](), [src/proxy.h:113-118](), [Makefile:194-251](), [src/proxy.h:20-20](), [src/smp.c:30-36]()