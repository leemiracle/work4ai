<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 2 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [minimal/Linker.ld](minimal/Linker.ld)
- [minimal/Makefile](minimal/Makefile)
- [minimal/boot.S](minimal/boot.S)
- [model/template.h](model/template.h)
- [src/Makefile](src/Makefile)

</details>



The Fujihack build system is a multi-layered architecture designed to compile Position Independent Code (PIC) for ARM Cortex-A5 processors found in Fujifilm cameras. It manages the compilation of the main firmware payload, minimal test binaries, and host-side USB tools.

## System Overview

The build process is orchestrated through a hierarchical Makefile structure. The top-level `Makefile` defines shared rules and toolchain configurations, while subdirectories (`src/`, `minimal/`, `minptp/`) contain specialized Makefiles for specific build targets.

### Compilation Pipeline

The pipeline transforms C, Assembly, and Rust source files into a raw binary blob (`hack.bin`) suitable for injection into camera memory.

1.  **Configuration**: `configure.py` generates `config.mak`, which defines the target `model` [Makefile:1-1]().
2.  **Object Compilation**: Source files are compiled using `arm-none-eabi-gcc` with specific flags for the Cortex-A5 architecture [src/Makefile:11]().
3.  **Linking**: The `arm-none-eabi-ld` linker uses a custom `Linker.ld` script to organize memory sections and handle the Global Offset Table (GOT) [src/Makefile:12]().
4.  **Binary Extraction**: `objcopy` converts the linked ELF file into a flat `hack.bin` [src/Makefile:27]().

### Build Entities Mapping

The following diagram maps high-level build targets to their respective filesystem entities and toolchain components.

**Diagram: Build Target to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Host Tools"
        "usb/main.c" --> "fuji_exe[fuji.exe / fuji]"
    end

    subgraph "Firmware Payloads"
        "src/main.c" --> "hack_elf[hack.elf]"
        "minimal/main.c" --> "min_elf[minimal hack.elf]"
        "hack_elf" --> "objcopy_1[arm-none-eabi-objcopy]"
        "min_elf" --> "objcopy_2[arm-none-eabi-objcopy]"
        "objcopy_1" --> "hack_bin[hack.bin]"
        "objcopy_2" --> "min_bin[minimal/hack.bin]"
    end

    subgraph "Shared Logic"
        "Makefile" --> "Rules & Toolchain"
        "model_h[model/*.h]" --> "Address Offsets"
    end

    "Rules & Toolchain" --> "fuji_exe"
    "Rules & Toolchain" --> "hack_elf"
    "Address Offsets" --> "hack_elf"
```
**Sources:** [Makefile:20-53](), [src/Makefile:1-31](), [minimal/Makefile:1-21]()

## Build Targets

### Main Firmware Build (src/Makefile)
The primary target located in `src/` produces the full Fujihack payload. It includes the Frontier UI engine, the ELF loader, and the RTOS abstraction layer. It utilizes `HACK_BIN_DEPS` to track a large list of object files across `src/` and `src/portable/` [src/Makefile:6-7]().

For details, see [Main Firmware Build (src/Makefile)](#2.1).

### Minimal and MinPTP Builds
Located in the `minimal/` directory, these targets produce stripped-down binaries for rapid testing or specific PTP (Picture Transfer Protocol) hooks. They bypass the heavy UI and application frameworks to provide a bare-bones execution environment [minimal/Makefile:9]().

For details, see [Minimal and MinPTP Builds](#2.2).

### Boot Sequence and Linker Script
The execution begins at `_start` in `boot.S`. Because the code is injected at arbitrary memory locations, the build system generates a Global Offset Table (GOT). The bootloader is responsible for relocating these addresses at runtime before jumping to the C `entry()` function [minimal/boot.S:14-34]().

For details, see [Boot Sequence and Linker Script](#2.3).

## Toolchain Configuration

The system defaults to the `arm-none-eabi` toolchain. It requires specific library paths to find `libc` and `libgcc` for the ARM architecture [Makefile:12-17]().

| Variable | Description | Source |
| :--- | :--- | :--- |
| `ARMCC` | Prefix for the ARM cross-compiler | [Makefile:12]() |
| `ARMCFLAGS` | Includes `-mcpu=cortex-a5`, `-fpic`, and `-mabi=aapcs` | [src/Makefile:11]() |
| `ARMLDFLAGS` | Includes `-T Linker.ld` and `--wrap` symbols | [src/Makefile:12]() |
| `RARCH` | Target for Rust compilation (`armv5te-unknown-linux-musleabi`) | [Makefile:71]() |

### Code Entity Space: Compilation Flow

**Diagram: Source to Binary Flow**
```mermaid
graph LR
    subgraph "Source Files"
        S1[".c / .S files"]
        S2["stub.S"]
        S3[".rs (Rust)"]
    end

    subgraph "Build Process"
        P1["arm-none-eabi-gcc"]
        P2["rustc --target armv5te"]
        P3["arm-none-eabi-ld"]
        P4["arm-none-eabi-objcopy"]
    end

    S1 --> P1
    S2 -- "-D STUBS -D FPIC" --> P1
    S3 --> P2
    P1 --> P3
    P2 --> P3
    P3 -- "Linker.ld" --> P4
    P4 --> OUT["hack.bin"]
```
**Sources:** [Makefile:58-75](), [src/Makefile:25-28](), [minimal/boot.S:1-50]()

**Sources:**
- [Makefile:1-77]()
- [src/Makefile:1-31]()
- [minimal/Makefile:1-22]()
- [minimal/boot.S:1-50]()
- [minimal/Linker.ld:1-54]()

---

