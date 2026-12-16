# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CREDITS.TXT](CREDITS.TXT)
- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [SPONSORS.TXT](SPONSORS.TXT)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [pkgconfig.mk](pkgconfig.mk)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



Capstone is a disassembly framework designed to be the ultimate disassembly engine for binary analysis and reverse engineering in the security community. It provides a powerful, versatile, and architecture-independent API for converting machine code into human-readable assembly language.

This document provides a comprehensive overview of the Capstone Disassembly Engine's architecture, components, and functionality. For more detailed information about specific topics, refer to related pages such as [Architecture and Design](#1.1), [Build System and Configuration](#1.2), and [Supported CPU Architectures](#1.3).

## Purpose and Scope

Capstone offers several key features that make it suitable for a wide range of applications:

- **Multi-architecture support**: Supports 25+ architectures including ARM, AArch64, X86, MIPS, PowerPC, RISC-V, and LoongArch [README.md:19-21]().
- **Auto-Sync Mechanism**: Starting with version 6, Capstone utilizes an Auto-Sync system to stay updated with LLVM backends (e.g., LLVM 16/18), ensuring precision and maintainability [docs/cs_v6_release_guide.md:3-6]().
- **Clean API**: Offers an intuitive, architecture-neutral C API with bindings for over 20 languages [README.md:23-33]().
- **Detailed Decomposer**: Provides deep instruction details, including operands, semantics, and implicit register access [README.md:25-28]().
- **Portability**: Native support for Windows, macOS, iOS, Android, Linux, and *BSD, including special support for embedding into firmware or OS kernels [README.md:35-40]().

Sources: [README.md:13-45](), [cs.c:1-3](), [include/capstone/capstone.h:4-6](), [docs/cs_v6_release_guide.md:3-44]()

## System Architecture

### High-Level Architecture

Capstone's architecture is modular, separating the public API from the internal LLVM-derived disassembly logic and the mapping layer that translates internal `MCInst` structures into user-facing `cs_insn` structures.

```mermaid
graph TD
    subgraph "Capstone Core Engine"
        A["Core Components"]
        B["Architecture Modules"]
        C["API Layer"]
        D["Memory Management"]
    end

    subgraph "Core Components [cs_priv.h]"
        A1["SStream (Formatting)"]
        A2["MCInst (Instruction Representation)"]
        A5["Mapping (ID Mapping)"]
    end

    subgraph "API Layer [capstone.h]"
        C1["cs_open, cs_disasm, cs_close"]
        C2["cs_option"]
        C3["cs_version, cs_support"]
    end
    
    subgraph "Architecture Modules [arch/]"
        B1["ARM/AArch64"]
        B2["X86"]
        B3["Mips (incl. NanoMips)"]
        B4["RISCV (Auto-Sync)"]
        B5["PPC/SystemZ"]
    end

    A --> A1
    A --> A2
    A --> A5

    C --> C1
    C --> C2
    C --> C3

    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5

    Client["Application"] --> C
    C --> A
    C --> B
    C --> D
```

Sources: [cs_priv.h:85-124](), [include/capstone/capstone.h:92-127](), [cs.c:59-82]()

### Disassembly Process Flow

The disassembly pipeline transforms raw bytes into a formatted `cs_insn` through a multi-stage process involving architecture-specific decoders and instruction printers.

```mermaid
flowchart TD
    Start["cs_open()"] --> Configure["cs_option()"]
    Configure --> Disassemble["cs_disasm()"]
    
    subgraph "Internal Pipeline [cs.c]"
        ArchSelect["Select Module (cs_struct)"] --> Decode["Disasm_t (Decoder)"]
        Decode --> MCICreate["MCInst Representation"]
        MCICreate --> Print["Printer_t (Asm Printer)"]
        Print --> Map["Mapping (LLVM ID -> CS ID)"]
        Map --> Detail["Generate cs_detail (optional)"]
    end
    
    Detail --> Results["Return cs_insn*"]
    Results --> Cleanup["cs_close()"]
```

Sources: [cs_priv.h:15-30](), [cs.c:912-965](), [cs.c:1208-1338]()

## Supported Architectures

Capstone v6 significantly updated several modules using the **Auto-Sync** mechanism to align with modern LLVM (v16-v18) [docs/cs_v6_release_guide.md:35-40]().

| Architecture | Code Name | Notable Features / Updates |
|--------------|-----------|----------------------------|
| **ARM** | `CS_ARCH_ARM` | Updated to LLVM-16; Thumb, Thumb-2, Cortex-M support [include/capstone/capstone.h:94-152]() |
| **AArch64** | `CS_ARCH_AARCH64` | Updated to LLVM-18; SME/SVE2 extensions, Apple proprietary instructions [docs/cs_v6_release_guide.md:117-123]() |
| **X86** | `CS_ARCH_X86` | 16/32/64-bit; Intel, AT&T, and MASM syntax support [include/capstone/capstone.h:147-149]() |
| **RISC-V** | `CS_ARCH_RISCV` | Updated to LLVM-18 via Auto-Sync; RV32G/RV64G, Bitmanip, Crypto [docs/cs_v6_release_guide.md:149-155]() |
| **Mips** | `CS_ARCH_MIPS` | Updated to LLVM-18; Adds NanoMips, Mips16, microMips [docs/cs_v6_release_guide.md:142-147]() |
| **LoongArch** | `CS_ARCH_LOONGARCH` | New in v6; Based on LLVM-18 [docs/cs_v6_release_guide.md:105-108]() |
| **PowerPC** | `CS_ARCH_PPC` | Updated to LLVM-16; Paired Single extension, detailed branch info [docs/cs_v6_release_guide.md:124-133]() |

Sources: [include/capstone/capstone.h:92-127](), [cs.c:93-242](), [docs/cs_v6_release_guide.md:33-155]()

## Build System and Configuration

Capstone uses **CMake** as its primary build system, supporting granular control over included architectures and features [CMakeLists.txt:2-100]().

### Key Build Options

| Option | Description | File Reference |
|--------|-------------|----------------|
| `CAPSTONE_ARCHITECTURE_DEFAULT` | Enables all architectures by default (ON). | [CMakeLists.txt:80]() |
| `CAPSTONE_BUILD_DIET` | Removes instruction mnemonics/formatting to reduce binary size. | [CMakeLists.txt:74]() |
| `CAPSTONE_X86_REDUCE` | Minimizes X86 library size by stripping rare instructions. | [CMakeLists.txt:138]() |
| `CAPSTONE_USE_SYS_DYN_MEM` | Uses system `malloc/free` (default ON). | [CMakeLists.txt:78]() |
| `CAPSTONE_HAS_OSXKERNEL` | Enables building for macOS Kernel extensions. | [cs.c:5]() |

Sources: [CMakeLists.txt:68-170](), [cs.c:26-50]()

## Core API Structure

The public interface is defined in `capstone.h`. It centers around the `csh` (Capstone Handle) and the `cs_insn` structure which contains the disassembled instruction data [include/capstone/capstone.h:90-238]().

- **Lifecycle**: `cs_open()` initializes the engine for a specific arch/mode, and `cs_close()` destroys it [include/capstone/capstone.h:510-530]().
- **Disassembly**: `cs_disasm()` processes a buffer and returns an array of `cs_insn` [include/capstone/capstone.h:650]().
- **Configuration**: `cs_option()` toggles features like `CS_OPT_DETAIL` for semantic metadata [include/capstone/capstone.h:580]().

For details, see [Architecture and Design](#1.1).

## Memory Management

Capstone supports custom memory allocators via `cs_option(..., CS_OPT_MEM, ...)`, which is critical for **Kernel Mode** or embedded deployments where standard `malloc` is unavailable [cs.c:21-23]().

- **Windows Kernel**: Uses `winkernel_mm.h` [cs.c:22]().
- **macOS Kernel**: Uses `libkern/libkern.h` [cs.c:7]().

Sources: [cs.c:21-50](), [include/capstone/capstone.h:236]()

## Tools and Utilities

### cstool
A command-line utility located in `cstool/` that allows users to disassemble hex strings directly. It supports various syntax options like `+att`, `+intel`, and `+regalias` [cstool/cstool.c:18-78]().

### Test Suite
Includes `cstest`, a YAML-driven integration testing framework used to verify disassembly correctness against expected outputs [docs/cs_v6_release_guide.md:91]().

Sources: [cstool/cstool.c:1-242](), [suite/cstest/include/test_mapping.h:1-66]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MCInstPrinter.c](MCInstPrinter.c)
- [Mapping.c](Mapping.c)
- [Mapping.h](Mapping.h)
- [SStream.c](SStream.c)
- [SStream.h](SStream.h)
- [arch/LoongArch/LoongArchModule.h](arch/LoongArch/LoongArchModule.h)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cs_simple_types.h](cs_simple_types.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [suite/cstest/include/helper.h](suite/cstest/include/helper.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/cstest/src/helper.c](suite/cstest/src/helper.c)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [tests/unit/include/unit_test.h](tests/unit/include/unit_test.h)
- [tests/unit/sstream.c](tests/unit/sstream.c)
- [utils.c](utils.c)
- [utils.h](utils.h)

</details>



This page explains the overall architecture of Capstone, focusing on its modular design, the two-component module pattern (disassembler + mapping), the `MCInst`/`cs_insn` pipeline, and key internal abstractions.

## High-Level Architecture

Capstone employs a modular design with a clear separation between the core engine, architecture-specific modules, and the public API layer. A defining feature of Capstone is its "Auto-Sync" capability, which allows modules to stay updated with LLVM backends by sharing similar internal structures.

```mermaid
graph TD
    subgraph "Public API Layer (capstone.h)"
        API_OPEN["cs_open()"]
        API_DISASM["cs_disasm()"]
        API_OPT["cs_option()"]
    end

    subgraph "Core Engine (cs.c / cs_priv.h)"
        CS_STRUCT["struct cs_struct"]
        MEM["Memory Management (cs_mem_*)"]
        MAP_CORE["Mapping Logic (Mapping.c)"]
        SS["String Stream (SStream.c)"]
    end

    subgraph "Architecture Modules (arch/ARCH/)"
        MOD["ARCH_global_init"]
        DIS["ARCH_getInstruction (Disassembler)"]
        PRN["ARCH_printInst (InstPrinter)"]
        MAP_ARCH["ARCH_Mapping (Mapping)"]
    end

    API_OPEN --> MOD
    API_DISASM --> DIS
    DIS --> PRN
    PRN --> MAP_ARCH
    MAP_ARCH --> CS_STRUCT
    CS_STRUCT --> API_DISASM
```
**Core Architecture Components Diagram**

Sources: [cs.c:83-91](), [cs_priv.h:85-124](), [include/capstone/capstone.h:93-127](), [docs/cs_v6_release_guide.md:3-7]()

## The Two-Component Module Pattern

Every architecture module in Capstone follows a two-component pattern: the **LLVM-derived Disassembler/Printer** and the **Capstone Mapping Layer**.

1.  **Disassembler + Printer**: These components are derived from LLVM backends. They handle the raw decoding of bytes into an internal `MCInst` and the conversion of that `MCInst` into a basic assembly string.
2.  **Mapping Layer**: This layer bridges the gap between LLVM's internal representation and Capstone's user-facing `cs_insn` and `cs_detail`. It translates LLVM instruction IDs to Capstone IDs and populates metadata like register access and instruction groups.

### Key Internal Abstractions

*   **`MCInst`**: An internal structure representing a decoded instruction with an opcode and operands. It is the primary data carrier between the disassembler and the printer. [MCInst.h]()
*   **`cs_struct`**: The internal representation of the `csh` handle. It stores function pointers to architecture-specific implementations (`printer`, `disasm`, `insn_id`). [cs_priv.h:85-124]()
*   **`SStream`**: A custom string stream implementation used for safe and efficient assembly string formatting, especially in `DIET` mode where printing is minimized. [SStream.c:62-71](), [SStream.h]()
*   **`insn_map`**: A structure that maps LLVM instruction IDs to Capstone-specific metadata, including implicit registers and instruction groups. [cs_priv.h:61-83]()

Sources: [cs_priv.h:15-29](), [Mapping.c:12-40](), [SStream.c:213-227](), [docs/cs_v6_release_guide.md:48-56]()

## The Disassembly Pipeline (MCInst to cs_insn)

The disassembly process is a pipeline that transforms raw bytes into the high-level `cs_insn` structure provided to the user.

```mermaid
sequenceDiagram
    participant U as User (cs_disasm)
    participant C as Core (cs.c)
    participant D as Arch Disassembler
    participant P as Arch Printer
    participant M as Mapping Layer

    U->>C: Request disassembly
    C->>D: ARCH_getInstruction(bytes)
    D-->>C: Returns populated MCInst
    C->>P: ARCH_printInst(MCInst, SStream)
    P-->>C: Returns mnemonic/op_str in SStream
    C->>M: map_insn(MCInst, cs_insn)
    Note over M: Translates LLVM ID to Capstone ID
    Note over M: Populates cs_detail (regs_read/write, groups)
    M-->>C: Final cs_insn
    C-->>U: Array of cs_insn
```
**MCInst to cs_insn Pipeline Diagram**

### Step-by-Step Execution
1.  **Decoding**: The architecture's `Disasm_t` function (e.g., `X86_getInstruction`) decodes bytes into an `MCInst`. [cs_priv.h:22-24]()
2.  **Printing**: The `Printer_t` function formats the `MCInst` into an `SStream`. This generates the `mnemonic` and `op_str`. [cs_priv.h:15-15]()
3.  **Post-Printing/Mapping**: The `PostPrinter_t` or mapping functions (like `map_implicit_reads`) extract metadata from the `MCInst` and the `insn_map` to fill the `cs_detail` structure. [Mapping.c:159-183](), [cs_priv.h:19-20]()

Sources: [cs.c:1209-1250](), [Mapping.c:42-57](), [Mapping.c:215-233](), [SStream.c:143-180]()

## Internal Mapping Logic

Capstone uses a caching mechanism to speed up the lookup of metadata for instructions. When a handle is opened, `populate_insn_map_cache` creates a lookup table for the architecture's instruction map.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Lookup Table** | Caches LLVM ID -> Map Index | `handle->insn_cache` [cs_priv.h:106-106]() |
| **Instruction Map** | Stores metadata for every instruction | `handle->insn_map` [cs_priv.h:113-113]() |
| **Implicit Regs** | Tracks registers used behind the scenes | `regs_use` / `regs_mod` [cs_priv.h:65-68]() |
| **Groups** | Categorizes instructions (e.g., JUMP, CALL) | `groups` [cs_priv.h:69-70]() |

Sources: [Mapping.c:12-40](), [Mapping.c:42-57](), [cs_priv.h:61-83]()

## Summary of Core Data Flow

The data flow ensures that even as architectures are updated via **Auto-Sync** (moving closer to LLVM source), the public API remains stable. The `MCInst` serves as the internal source of truth, while `Mapping.c` utilities like `map_add_implicit_read` and `add_group` ensure the `cs_detail` structure is correctly populated for the end-user.

Sources: [Mapping.c:97-131](), [Mapping.c:215-233](), [docs/cs_v6_release_guide.md:33-43]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILDING.md](BUILDING.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CPackConfig.cmake](CPackConfig.cmake)
- [CPackConfig.txt](CPackConfig.txt)
- [MCInstPrinter.h](MCInstPrinter.h)
- [Makefile](Makefile)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [capstone-config.cmake.in](capstone-config.cmake.in)
- [capstone.pc.in](capstone.pc.in)
- [cmake_uninstall.cmake.in](cmake_uninstall.cmake.in)
- [config.mk](config.mk)
- [cross_configs/README.md](cross_configs/README.md)
- [cross_configs/linux_mips64_ubuntu24.cmake](cross_configs/linux_mips64_ubuntu24.cmake)
- [cross_configs/linux_mips_ubuntu24.cmake](cross_configs/linux_mips_ubuntu24.cmake)
- [cross_configs/linux_ppc64_ubuntu24.cmake](cross_configs/linux_ppc64_ubuntu24.cmake)
- [cross_configs/linux_s390x_fedora42.cmake](cross_configs/linux_s390x_fedora42.cmake)
- [cross_configs/linux_s390x_ubuntu24.cmake](cross_configs/linux_s390x_ubuntu24.cmake)
- [cross_configs/linux_x86.cmake](cross_configs/linux_x86.cmake)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/Makefile](cstool/Makefile)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/getopt.c](cstool/getopt.c)
- [cstool/getopt.h](cstool/getopt.h)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [make.sh](make.sh)
- [packages/freebsd/ports/devel/capstone/Makefile](packages/freebsd/ports/devel/capstone/Makefile)
- [packages/freebsd/ports/devel/capstone/pkg-descr](packages/freebsd/ports/devel/capstone/pkg-descr)
- [packages/freebsd/ports/devel/capstone/pkg-plist](packages/freebsd/ports/devel/capstone/pkg-plist)
- [packages/macports/devel/capstone/Portfile](packages/macports/devel/capstone/Portfile)
- [packages/macports/devel/capstone/files/patch-Makefile.diff](packages/macports/devel/capstone/files/patch-Makefile.diff)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [xcode/Capstone.xcodeproj/project.pbxproj](xcode/Capstone.xcodeproj/project.pbxproj)
- [xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Dynamic Library.xcscheme](xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Dynamic Library.xcscheme)
- [xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Framework.xcscheme](xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Framework.xcscheme)
- [xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Static Library.xcscheme](xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Static Library.xcscheme)
- [xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Tests.xcscheme](xcode/Capstone.xcodeproj/xcshareddata/xcschemes/Tests.xcscheme)
- [xcode/CapstoneFramework/Info.plist](xcode/CapstoneFramework/Info.plist)
- [xcode/CapstoneFramework/module.modulemap](xcode/CapstoneFramework/module.modulemap)
- [xcode/README.md](xcode/README.md)

</details>



This document describes how to build the Capstone disassembly engine from source code and configure its various options. It covers both Makefile and CMake build systems, available configuration options, and platform-specific details. For an overview of the architecture and design, see [Architecture and Design](#1.1).

## Overview of Build Systems

Capstone supports two main build systems—Make and CMake—allowing it to be compiled on various platforms including Linux, macOS, Windows, iOS, and Android.

### Build System Infrastructure

```mermaid
flowchart TB
    subgraph "Build Systems"
        M["Makefile-based"]
        CM["CMakeLists.txt"]
    end
    
    subgraph "Build Scripts"
        MS["make.sh - Convenience Wrapper"]
    end
    
    subgraph "Configuration Files"
        CF1["config.mk - Main Configuration"]
        CF2["pkgconfig.mk - Version Information"]
        CF3["functions.mk - Helper Functions"]
    end
    
    subgraph "Output Entities"
        ST["libcapstone.a (Static)"]
        SH["libcapstone.so/.dll/.dylib (Shared)"]
        PC["capstone.pc (pkg-config)"]
        TOOL["cstool (CLI Tool)"]
    end
    
    MS --> M
    CF1 --> M
    CF2 --> M
    CF3 --> M
    M --> ST
    M --> SH
    M --> PC
    M --> TOOL
    
    CM --> ST
    CM --> SH
    CM --> PC
    CM --> TOOL
```

Sources: [Makefile:1-15](), [CMakeLists.txt:1-17](), [make.sh:1-9]()

## Core Configuration Options

Capstone provides various configuration options that can be set through either build system.

### Architecture Selection

You can choose which architectures to include in your build. By default, all architectures are included. In Makefile builds, this is controlled by `CAPSTONE_ARCHS` in `config.mk` [config.mk:7](). In CMake, individual architectures are toggled via `CAPSTONE_XXX_SUPPORT` options [CMakeLists.txt:135]().

```mermaid
flowchart LR
    subgraph "Architecture Registration"
        direction TB
        ARM["CS_ARCH_ARM"]
        AARCH64["CS_ARCH_AARCH64"]
        MIPS["CS_ARCH_MIPS"]
        X86["CS_ARCH_X86"]
        PPC["CS_ARCH_PPC"]
        SPARC["CS_ARCH_SPARC"]
        SYSZ["CS_ARCH_SYSTEMZ"]
        XCORE["CS_ARCH_XCORE"]
        M68K["CS_ARCH_M68K"]
        TMS["CS_ARCH_TMS320C64X"]
        M680X["CS_ARCH_M680X"]
        EVM["CS_ARCH_EVM"]
        MOS["CS_ARCH_MOS65XX"]
        WASM["CS_ARCH_WASM"]
        BPF["CS_ARCH_BPF"]
        RISCV["CS_ARCH_RISCV"]
        SH["CS_ARCH_SH"]
        TRI["CS_ARCH_TRICORE"]
        ALPHA["CS_ARCH_ALPHA"]
        HPPA["CS_ARCH_HPPA"]
        LOONG["CS_ARCH_LOONGARCH"]
        XTENSA["CS_ARCH_XTENSA"]
        ARC["CS_ARCH_ARC"]
    end
    
    CONFIG["CAPSTONE_ARCHS (Make)\nCAPSTONE_ARCHITECTURE_DEFAULT (CMake)"] --> ARM
    CONFIG --> AARCH64
    CONFIG --> MIPS
    CONFIG --> X86
    CONFIG --> PPC
    CONFIG --> SPARC
    CONFIG --> SYSZ
    CONFIG --> XCORE
    CONFIG --> M68K
    CONFIG --> TMS
    CONFIG --> M680X
    CONFIG --> EVM
    CONFIG --> MOS
    CONFIG --> WASM
    CONFIG --> BPF
    CONFIG --> RISCV
    CONFIG --> SH
    CONFIG --> TRI
    CONFIG --> ALPHA
    CONFIG --> HPPA
    CONFIG --> LOONG
    CONFIG --> XTENSA
    CONFIG --> ARC
```

Sources: [Makefile:120-376](), [CMakeLists.txt:109-136](), [config.mk:7](), [include/capstone/capstone.h:93-127]()

### Memory Size and Performance Options

These options control the memory footprint and performance characteristics of the library.

| Option | Description | Default | Make Variable | CMake Option |
|--------|-------------|---------|--------------|--------------|
| Dynamic Memory | Use system dynamic memory functions (`malloc`, `free`, etc.) | Yes | `CAPSTONE_USE_SYS_DYN_MEM` | `CAPSTONE_USE_DEFAULT_ALLOC` |
| DIET Mode | Compact library: removes mnemonic and operand strings | No | `CAPSTONE_DIET` | `CAPSTONE_BUILD_DIET` |
| X86 Reduce | Removes non-critical X86 sets (FPU, MMX, SSE, AVX, etc.) | No | `CAPSTONE_X86_REDUCE` | `CAPSTONE_X86_REDUCE` |
| X86 ATT Disable | Disables AT&T syntax for X86 to reduce size | No | `CAPSTONE_X86_ATT_DISABLE` | `CAPSTONE_X86_ATT_DISABLE` |

Sources: [config.mk:18-63](), [CMakeLists.txt:74-80](), [cs.c:44-57]()

## Building with Make

The Make build system uses `config.mk` for user settings and `Makefile` for the build logic.

### Configuration Files
- **config.mk**: Primary configuration for architecture selection and features [config.mk:1-83]().
- **pkgconfig.mk**: Defines package versioning (Major, Minor, Extra) [Makefile:5]().
- **functions.mk**: Contains internal build logic and logging functions [Makefile:6]().

### Using make.sh Script
The `make.sh` script is a high-level wrapper that simplifies complex build tasks, especially for cross-compilation.

| Command | Action |
|---------|--------|
| `./make.sh` | Standard build using default `make` [make.sh:119](). |
| `./make.sh debug` | Enables ASAN, debug symbols, and `CAPSTONE_DEBUG` [make.sh:120-125](). |
| `./make.sh nix32` | Builds for 32-bit Linux using `-m32` [make.sh:128](). |
| `./make.sh cross-win64` | Cross-compiles for Windows via `x86_64-w64-mingw32-` [make.sh:130](). |
| `./make.sh osx-kernel` | Builds for macOS kernel extensions (no shared libs) [make.sh:141-146](). |

Sources: [make.sh:1-156](), [Makefile:41-76]()

## Building with CMake

CMake is the recommended build system for Windows (MSVC) and complex cross-compilation environments.

### CMake Configuration Flow

```mermaid
flowchart TD
    subgraph "Input Space"
        CML["CMakeLists.txt"]
        OPTS["-DCAPSTONE_BUILD_DIET=ON\n-DCAPSTONE_X86_SUPPORT=OFF"]
    end

    subgraph "Code Entity Space"
        DEF_DIET["#define CAPSTONE_DIET"]
        DEF_X86["#define CAPSTONE_HAS_X86"]
        CS_OPEN["cs_open()"]
    end

    CML -- "cmake -B build" --> OPTS
    OPTS -- "Generates" --> DEF_DIET
    DEF_DIET -- "Affects" --> CS_OPEN
    DEF_X86 -- "Toggles" --> CS_OPEN
```

Sources: [CMakeLists.txt:142-161](), [cs.c:83-127]()

### Platform-Specific CMake Options
- **macOS**: `CAPSTONE_BUILD_MACOS_THIN` disables the default `x86_64;arm64` universal binary build [CMakeLists.txt:73, 105-107]().
- **Windows**: `CAPSTONE_BUILD_STATIC_MSVC_RUNTIME` controls whether to link the MSVC runtime statically [CMakeLists.txt:72]().

## Special Build Modes

### DIET Mode
When `CAPSTONE_DIET` is defined, the engine omits instruction mnemonics, operand strings, and semantic details (regs_read/write, groups) to save up to 50% binary size [config.mk:22-32](). In this mode, `cs_insn` fields exist but remain empty [config.mk:28-30]().

### X86_REDUCE
Specifically for X86, this mode removes "non-critical" instruction sets including FPU, MMX, SSE, 3DNow, AVX, FMA, XOP, and TSX [config.mk:36-50](). This is intended for environments like OS kernels where these instructions are unused [config.mk:38-39]().

### macOS Kernel Support
Building with `CAPSTONE_HAS_OSXKERNEL` enables embedding into macOS kernel extensions. It forces the use of `kern_os_*` functions for memory management and adds specific compiler flags like `-mkernel` and `-fno-builtin` [Makefile:68-76](), [config.mk:78-83]().

## Library Configuration at Runtime

While the build system defines what is *available*, the `cs_option` API configures the engine's behavior at runtime.

| Option | Code Entity | Description |
|--------|-------------|-------------|
| `CS_OPT_DETAIL` | `cs_struct->detail_opt` | Enables collection of instruction details [cs_priv.h:102](). |
| `CS_OPT_MEM` | `cs_mem_malloc` etc. | Overrides default memory allocators [cs_priv.h:138-142](). |
| `CS_OPT_SKIPDATA` | `cs_struct->skipdata` | Skips non-instruction data during disassembly [cs_priv.h:116](). |

Sources: [include/capstone/capstone.h:236-241](), [cs_priv.h:85-124]()

## Cross-Compilation

### Android
The `make.sh` script supports Android NDK standalone toolchains. It requires the `$NDK` environment variable and supports `arm` and `arm64` targets [make.sh:11-49]().

### iOS
The `build_iOS` function in `make.sh` uses `xcrun` to find the SDK path and clang. It defaults to building for `armv7`, `armv7s`, and `arm64` [make.sh:52-66]().

Sources: [make.sh:11-66](), [Makefile:25-35]()

---

# Page: Supported CPU Architectures

# Supported CPU Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [arch/AArch64/AArch64Module.c](arch/AArch64/AArch64Module.c)
- [arch/ARM/ARMModule.c](arch/ARM/ARMModule.c)
- [arch/Mips/MipsModule.c](arch/Mips/MipsModule.c)
- [arch/PowerPC/PPCModule.c](arch/PowerPC/PPCModule.c)
- [arch/Sparc/SparcModule.c](arch/Sparc/SparcModule.c)
- [arch/SystemZ/SystemZModule.c](arch/SystemZ/SystemZModule.c)
- [arch/X86/X86Module.c](arch/X86/X86Module.c)
- [arch/XCore/XCoreModule.c](arch/XCore/XCoreModule.c)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [include/platform.h](include/platform.h)
- [pkgconfig.mk](pkgconfig.mk)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



This document provides a comprehensive overview of the CPU architectures supported by the Capstone Disassembly Engine. It details which architectures are available, how they are implemented within the codebase, and their specific features. For information about the general architecture and design of Capstone, see [Architecture and Design](#1.1).

## Supported Architectures Overview

Capstone supports a wide range of CPU architectures, making it one of the most versatile disassembly engines available. The following table lists all architectures currently supported in version 6.0.0:

| Architecture | API Enum Value | Module Location | Description |
|--------------|---------------|-----------------|-------------|
| ARM | `CS_ARCH_ARM` | `arch/ARM` | 32-bit ARM (including Thumb, Thumb-2, Cortex-M) |
| AArch64 | `CS_ARCH_AARCH64` | `arch/AArch64` | 64-bit ARM (v8 and above, SME, SVE2) |
| MIPS | `CS_ARCH_MIPS` | `arch/Mips` | MIPS32, MIPS64, microMIPS, NanoMips |
| x86 | `CS_ARCH_X86` | `arch/X86` | x86 16/32/64-bit (Intel, AT&T, MASM syntax) |
| PowerPC | `CS_ARCH_PPC` | `arch/PowerPC` | PowerPC 32/64, QPX, SPE, PS, AIX |
| Sparc | `CS_ARCH_SPARC` | `arch/Sparc` | Sun SPARC (v9) |
| SystemZ | `CS_ARCH_SYSTEMZ` | `arch/SystemZ` | IBM SystemZ (Arch 8 to 14) |
| XCore | `CS_ARCH_XCORE` | `arch/XCore` | XMOS XCore |
| M68K | `CS_ARCH_M68K` | `arch/M68K` | Motorola 68000 series, ColdFire |
| TMS320C64x | `CS_ARCH_TMS320C64X` | `arch/TMS320C64x` | TI TMS320C64x DSP |
| M680X | `CS_ARCH_M680X` | `arch/M680X` | Motorola 680X series (6800-6811, HCS08, RS08, HCS12X) |
| EVM | `CS_ARCH_EVM` | `arch/EVM` | Ethereum Virtual Machine |
| MOS65XX | `CS_ARCH_MOS65XX` | `arch/MOS65XX` | MOS Technology 65xx series (6502, 65C02, W65C02, 65816) |
| WASM | `CS_ARCH_WASM` | `arch/WASM` | WebAssembly |
| BPF | `CS_ARCH_BPF` | `arch/BPF` | Berkeley Packet Filter (Classic and Extended) |
| RISCV | `CS_ARCH_RISCV` | `arch/RISCV` | RISC-V (32/64, C, FD, V, Bitmanip, etc.) |
| SH | `CS_ARCH_SH` | `arch/SH` | SuperH (SH2, SH2A, SH3, SH4, SH4A) |
| TriCore | `CS_ARCH_TRICORE` | `arch/TriCore` | Infineon TriCore (1.1 to 1.8) |
| Alpha | `CS_ARCH_ALPHA` | `arch/Alpha` | DEC Alpha |
| HPPA | `CS_ARCH_HPPA` | `arch/HPPA` | HP PA-RISC (1.1, 2.0, 2.0W) |
| LoongArch | `CS_ARCH_LOONGARCH` | `arch/LoongArch` | LoongArch (32/64) |
| Xtensa | `CS_ARCH_XTENSA` | `arch/Xtensa` | Tensilica Xtensa |
| ARC | `CS_ARCH_ARC` | `arch/ARC` | Synopsys ARC |

Sources: [include/capstone/capstone.h:93-127](), [CMakeLists.txt:109-110](), [cs.c:59-81](), [bindings/python/capstone/__init__.py:19-41]()

## Architecture Implementation Structure

Capstone v6 introduces the `Auto-Sync` mechanism, moving modules closer to LLVM backends to ensure correctness and easier updates. Each architecture follows a consistent pattern involving initialization, decoding, and mapping.

### Architecture Module Organization

The following diagram bridges the high-level architecture concepts to the specific code entities found in the modules.

**Architecture Module Internal Pipeline**
```mermaid
graph TD
    subgraph "Capstone Engine Core (cs.c)"
        CS_STRUCT["struct cs_struct"]
    end

    subgraph "Architecture Module (e.g., arch/X86/)"
        INIT["X86_global_init()"]
        DISASM["X86_getInstruction()"]
        PRINTER["X86_Intel_printInst() / X86_ATT_printInst()"]
        MAP["X86_get_insn_id()"]
        REG_ACCESS["X86_reg_access()"]
    end

    subgraph "LLVM-Derived Logic"
        MCINST["MCInst Structure"]
        TABLEGEN[".inc files (Generated Tables)"]
    end
    
    CS_STRUCT -- calls --> INIT
    INIT -- assigns --> DISASM
    INIT -- assigns --> PRINTER
    INIT -- assigns --> REG_ACCESS
    
    DISASM -- populates --> MCINST
    MCINST -- used by --> PRINTER
    PRINTER -- uses --> TABLEGEN
    MAP -- translates via --> TABLEGEN
```

Sources: [arch/X86/X86Module.c:13-44](), [arch/Mips/MipsModule.c:13-36](), [cs_priv.h:85-124](), [docs/cs_v6_release_guide.md:3-7]()

### Architecture Registration and Configuration

Each architecture is registered in the core engine via a `cs_arch_config` structure in `cs.c`. This configuration determines the entry points for initialization and option handling.

**Architecture Registration Data Flow**
```mermaid
flowchart TD
    subgraph "cs.c Registration"
        CONFIG_X86["CS_ARCH_CONFIG_X86"]
        CONFIG_ARM["CS_ARCH_CONFIG_ARM"]
        CONFIG_MIPS["CS_ARCH_CONFIG_MIPS"]
    end

    subgraph "cs_struct initialization"
        OPEN["cs_open()"]
        INIT_FUNC["arch_init() pointer"]
        OPT_FUNC["arch_option() pointer"]
    end

    CONFIG_X86 -- defines --> X86_INIT["X86_global_init"]
    CONFIG_X86 -- defines --> X86_OPT["X86_option"]
    
    OPEN -- looks up --> CONFIG_X86
    OPEN -- calls --> X86_INIT
    X86_INIT -- populates --> INIT_FUNC
    X86_INIT -- populates --> OPT_FUNC
```

Sources: [cs.c:83-91](), [cs.c:93-127](), [cs.c:121-127](), [arch/X86/X86Module.c:13-44]()

## Architecture Support Compilation

Capstone is highly configurable. Users can disable architectures at compile-time to reduce the binary footprint, which is critical for embedded or kernel-mode deployments.

### Architecture Selection Process

The build system (CMake or Makefile) defines preprocessor macros that conditionally include architecture modules.

*   **CMake**: Uses `CAPSTONE_<ARCH>_SUPPORT` options (e.g., `CAPSTONE_X86_SUPPORT`). [CMakeLists.txt:132-136]()
*   **Macros**: If enabled, `CAPSTONE_HAS_<ARCH>` is defined (e.g., `CAPSTONE_HAS_X86`). [arch/X86/X86Module.c:4]()

Sources: [CMakeLists.txt:109-110](), [CMakeLists.txt:154-161](), [cs.c:59-81]()

## Architecture-Specific Features (v6 Highlights)

### x86 Architecture
*   **Modes**: 16, 32, 64-bit. [include/capstone/capstone.h:147-149]()
*   **Syntax**: Supports `CS_OPT_SYNTAX_INTEL`, `CS_OPT_SYNTAX_ATT`, and `CS_OPT_SYNTAX_MASM`. [arch/X86/X86Module.c:59-92]()
*   **Optimizations**: LUT tables for faster decoding. [ChangeLog:38]()

### ARM & AArch64
*   **ARM**: Supports Thumb, Thumb-2, and Cortex-M. [include/capstone/capstone.h:151-153]()
*   **AArch64**: Updated to LLVM-18. Supports SME, SVE2 extensions, and Apple proprietary instructions (AMX). [docs/cs_v6_release_guide.md:119-123](), [cstool/cstool.c:140-144]()

### RISC-V
*   **Auto-Sync**: Refactored for v6 based on LLVM-18. [docs/cs_v6_release_guide.md:65]()
*   **Extensions**: Comprehensive support for C, FD, V, Zfinx, Zba, Zbb, Zbc, Zbs, and Bitmanip. [include/capstone/capstone.h:215-240](), [cstool/cstool.c:150-205]()

### MIPS
*   **NanoMips**: Support added in v6. [docs/cs_v6_release_guide.md:145]()
*   **Variants**: microMIPS, MIPS16, and various ISAs from MIPS I to MIPS64 r6. [cs.c:107-120]()

### M680X
*   **Expansion**: Extended support for RS08 and HCS12X. [ChangeLog:18](), [ChangeLog:37]()

## Architecture Runtime Detection

The API allows querying for architecture support at runtime. This is useful when the library is compiled with a subset of architectures.

```c
// Example query
if (cs_support(CS_ARCH_X86)) {
    // X86 support is compiled in
}
```

Sources: [include/capstone/capstone.h:126](), [bindings/python/capstone/__init__.py:11]()

## Architecture Mode Compatibility

Initialization requires a valid combination of architecture and mode. Capstone uses a `arch_disallowed_mode_mask` to validate these combinations during `cs_open()`.

*   **X86**: Disallows ARM-specific modes like Thumb. [cs.c:121-127]()
*   **ARM**: Disallows X86-specific modes like 64-bit (which uses AArch64 enum instead). [cs.c:93-99]()

Sources: [cs.c:83-91](), [cs.c:93-127]()

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Mapping.c](Mapping.c)
- [Mapping.h](Mapping.h)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cs_simple_types.h](cs_simple_types.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



The Core API of Capstone provides the fundamental interface for initializing the disassembly engine, configuring options, disassembling machine code, and accessing the results. This page covers the essential functions and data structures that form the foundation of Capstone's functionality, regardless of the target architecture.

For information about architecture-specific features and options, see [Architecture-Specific Modules](#3).

## Overview of the Core API

Capstone's Core API is designed to provide a consistent and straightforward interface for disassembling machine code across multiple architectures. The API follows a simple pattern of initialization, configuration, disassembly, and cleanup.

### Engine Workflow
```mermaid
flowchart TD
    A["Initialize Engine (cs_open)"] --> B["Configure Options (cs_option)"]
    B --> C["Disassemble Code (cs_disasm)"]
    C --> D["Process Results"]
    D --> E["Cleanup (cs_close)"]
```
Sources: [include/capstone/capstone.h:90-91](), [cs.c:804-886]()

### API Component Hierarchy
```mermaid
graph TD
    subgraph "Handle Space"
        H["csh (uintptr_t)"]
    end

    subgraph "Function Space"
        H -->|"Init"| F1["cs_open()"]
        H -->|"Config"| F2["cs_option()"]
        H -->|"Action"| F3["cs_disasm()"]
        H -->|"Action"| F4["cs_disasm_iter()"]
        H -->|"Cleanup"| F5["cs_close()"]
    end

    subgraph "Data Entity Space"
        F3 -->|"Allocates"| I["cs_insn"]
        I -->|"Optional"| D["cs_detail"]
        D -->|"Arch Union"| U["cs_x86 / cs_arm / etc"]
    end
```
Sources: [include/capstone/capstone.h:90-127](), [cs_priv.h:85-124](), [cs.c:1208-1451]()

## API Initialization and Cleanup

### Creating a Capstone Handle

All operations in Capstone begin with creating a handle using the `cs_open()` function. This handle represents the internal state of the engine for a specific architecture and mode.

```c
cs_err cs_open(cs_arch arch, cs_mode mode, csh *handle);
```

Parameters:
- `arch`: The desired architecture (e.g., `CS_ARCH_X86`, `CS_ARCH_ARM`). [include/capstone/capstone.h:93-127]()
- `mode`: The mode of operation (e.g., `CS_MODE_32`, `CS_MODE_64`, `CS_MODE_THUMB`). [include/capstone/capstone.h:144-201]()
- `handle`: Pointer to a `csh` variable to receive the handle.

Return value:
- `CS_ERR_OK` on success, or an error code otherwise. [include/capstone/capstone.h:242-257]()

Sources: [cs.c:804-851](), [include/capstone/capstone.h:90-201]()

### Releasing Resources

When finished with disassembly operations, resources should be released using `cs_close()` to avoid memory leaks.

```c
cs_err cs_close(csh *handle);
```

Sources: [cs.c:853-886]()

## Disassembly Operations

### Disassembling Code

The primary function for disassembly is `cs_disasm()`. It allocates an array of `cs_insn` structures that must later be freed with `cs_free()`. For details on the streaming alternative, see [Basic Usage](#2.1).

```c
size_t cs_disasm(csh handle, const uint8_t *code, size_t code_size, 
                 uint64_t address, size_t count, cs_insn **insn);
```

Sources: [cs.c:1208-1451]()

### Instruction Pipeline
```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "cs_disasm"
    participant Arch as "Arch Module (e.g. X86Module)"
    participant Mapping as "Mapping.c"
    
    App->>API: code, address, count
    API->>Arch: Decode bytes
    Arch->>Mapping: map_cs_id()
    Mapping-->>Arch: Capstone Instruction ID
    Arch->>API: MCInst (Internal)
    API->>App: cs_insn array
```
Sources: [cs.c:912-964](), [Mapping.c:109-111](), [cs_priv.h:61-83]()

### Instruction Structure

The result of disassembly is an array of `cs_insn` structures, containing basic instruction data.

```c
typedef struct cs_insn {
    unsigned int id;          // Instruction ID (arch-specific)
    uint64_t address;         // Address of instruction
    uint16_t size;            // Size of instruction in bytes
    uint8_t bytes[24];        // Machine bytes
    char mnemonic[32];        // Instruction mnemonic
    char op_str[160];         // Operand string
    cs_detail *detail;        // Optional detailed information
} cs_insn;
```
Sources: [include/capstone/capstone.h:459-493]()

## Configuration Options

### Setting Options

Capstone is configured using `cs_option()`. Some options (like `CS_OPT_MEM`) can be set globally by passing a handle of `0`.

```c
cs_err cs_option(csh handle, cs_opt_type type, size_t value);
```
Sources: [cs.c:1046-1172]()

### Common Options

| Option Type | Description | Values |
|-------------|-------------|----------------|
| `CS_OPT_SYNTAX` | Assembly syntax | `CS_OPT_SYNTAX_INTEL`, `CS_OPT_SYNTAX_ATT`, etc. |
| `CS_OPT_DETAIL` | Enable detailed info | `CS_OPT_ON`, `CS_OPT_OFF` |
| `CS_OPT_MODE` | Change mode at runtime | `CS_MODE_THUMB`, etc. |
| `CS_OPT_SKIPDATA` | Skip unknown bytes | `CS_OPT_ON`, `CS_OPT_OFF` |

Sources: [include/capstone/capstone.h:219-241](), [cs.c:1046-1172]()

## Memory Management

### Custom Allocators

By default, Capstone uses system `malloc`/`free`. In constrained environments (like kernel mode), users can provide custom allocators via `CS_OPT_MEM`.

For details, see [Memory Management](#2.4).

Sources: [cs.c:479-515](), [include/capstone/capstone.h:236-238]()

## Error Handling

### Error Codes and Information

Capstone uses `cs_err` to signal issues. You can retrieve the last error for a handle or convert a code to a human-readable string.

- `cs_errno(handle)`: Returns the last error code. [cs.c:752-755]()
- `cs_strerror(code)`: Returns a string description. [cs.c:757-801]()

Sources: [include/capstone/capstone.h:242-257](), [cs.c:752-801]()

## Utility Functions

### Version and Support

- `cs_version(major, minor)`: Returns the library version. [cs.c:526-535]()
- `cs_support(query)`: Checks if an architecture or feature (like `CS_SUPPORT_DIET`) was compiled in. [cs.c:711-750]()

Sources: [cs.c:526-750]()

## Architecture Support

Capstone supports a wide range of architectures defined in the `cs_arch` enum.

| Architecture | Macro | Module Location |
|--------------|-------|-----------------|
| X86 | `CS_ARCH_X86` | `arch/X86/` |
| ARM | `CS_ARCH_ARM` | `arch/ARM/` |
| AArch64 | `CS_ARCH_AARCH64` | `arch/AArch64/` |
| RISC-V | `CS_ARCH_RISCV` | `arch/RISCV/` |
| PowerPC | `CS_ARCH_PPC` | `arch/PowerPC/` |

Sources: [include/capstone/capstone.h:93-127](), [cs.c:59-82](), [CMakeLists.txt:109-110]()

## Thread Safety

Capstone is designed to be thread-safe as long as:
1. Each thread uses its own `csh` handle. [cs.c]()
2. Global configuration (like `CS_OPT_MEM`) is performed before spawning threads. [cs.c:1054-1064]()

Sources: [cs.c]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [SStream.c](SStream.c)
- [SStream.h](SStream.h)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/cstool_arm.c](cstool/cstool_arm.c)
- [cstool/cstool_m68k.c](cstool/cstool_m68k.c)
- [cstool/cstool_mips.c](cstool/cstool_mips.c)
- [cstool/cstool_sparc.c](cstool/cstool_sparc.c)
- [cstool/cstool_systemz.c](cstool/cstool_systemz.c)
- [cstool/cstool_x86.c](cstool/cstool_x86.c)
- [cstool/cstool_xcore.c](cstool/cstool_xcore.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [tests/unit/include/unit_test.h](tests/unit/include/unit_test.h)
- [tests/unit/sstream.c](tests/unit/sstream.c)

</details>



This page provides a comprehensive guide to the basic usage patterns of the Capstone Disassembly Engine. It covers initialization, disassembly patterns (including the choice between `cs_disasm` and `cs_disasm_iter`), handling disassembled instructions, and proper cleanup.

## Core Workflow

The basic workflow when using Capstone follows these steps:

```mermaid
flowchart TD
    A["Initialize Library (cs_open)"] --> B["Configure Options (cs_option)"]
    B --> C["Disassemble Code (cs_disasm OR cs_disasm_iter)"]
    C --> D["Process Disassembled Instructions (cs_insn)"]
    D --> E["Free Resources (cs_free)"]
    E --> F["Close Handle (cs_close)"]
```

Sources: [cs.c:804-851](), [cs.c:1047-1172](), [cs.c:1208-1246](), [cs.c:854-886]()

## Initialization

To use Capstone, you first need to initialize the library by creating a handle of type `csh` [include/capstone/capstone.h:90-90]().

```c
csh handle;
cs_err err = cs_open(CS_ARCH_X86, CS_MODE_64, &handle);
if (err != CS_ERR_OK) {
    // Handle error using cs_strerror(err)
}
```

The `cs_open()` function takes three parameters:
- **Architecture**: `cs_arch` enum (e.g., `CS_ARCH_X86`, `CS_ARCH_ARM`) [include/capstone/capstone.h:93-127]().
- **Mode**: `cs_mode` bitmask (e.g., `CS_MODE_64`, `CS_MODE_THUMB`) [include/capstone/capstone.h:144-238]().
- **Handle**: A pointer to a `csh` variable to store the engine instance.

### Supported Architectures and Modes

Capstone supports a wide array of architectures. Initialization involves selecting the base architecture and then refining it with mode bits.

| Architecture Enum | Description | Common Modes |
|-------------------|-------------|--------------|
| `CS_ARCH_ARM` | ARM 32-bit | `CS_MODE_ARM`, `CS_MODE_THUMB`, `CS_MODE_MCLASS` |
| `CS_ARCH_AARCH64` | ARM 64-bit | `CS_MODE_LITTLE_ENDIAN`, `CS_MODE_APPLE_PROPRIETARY` |
| `CS_ARCH_MIPS` | MIPS | `CS_MODE_MIPS32`, `CS_MODE_MIPS64`, `CS_MODE_MICRO` |
| `CS_ARCH_X86` | x86 (Intel/AMD) | `CS_MODE_16`, `CS_MODE_32`, `CS_MODE_64` |
| `CS_ARCH_PPC` | PowerPC | `CS_MODE_32`, `CS_MODE_64`, `CS_MODE_BOOKE` |
| `CS_ARCH_RISCV` | RISC-V | `CS_MODE_RISCV32`, `CS_MODE_RISCV64`, `CS_MODE_RISCV_C` |
| `CS_ARCH_SYSTEMZ` | SystemZ | `CS_MODE_BIG_ENDIAN` |

Sources: [include/capstone/capstone.h:93-127](), [include/capstone/capstone.h:144-238](), [cs.c:93-275]()

## Configuring Options

After initialization, behavior is tuned via `cs_option()`. This function modifies the internal `cs_struct` configuration [cs_priv.h:85-124]().

```c
// Turn on detailed mode to populate cs_detail structure
cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON);

// Change assembly syntax (e.g., Intel vs AT&T for x86)
cs_option(handle, CS_OPT_SYNTAX, CS_OPT_SYNTAX_INTEL);
```

### Common Options Reference

| Option Type (`cs_opt_type`) | Value (`cs_opt_value`) | Description |
|-----------------------------|------------------------|-------------|
| `CS_OPT_DETAIL` | `CS_OPT_ON` / `CS_OPT_OFF` | Populates instruction details like operands. |
| `CS_OPT_SYNTAX` | `CS_OPT_SYNTAX_INTEL`, `CS_OPT_SYNTAX_ATT`, etc. | Sets the output string format. |
| `CS_OPT_SKIPDATA` | `CS_OPT_ON` / `CS_OPT_OFF` | Enables skipping non-code bytes. |
| `CS_OPT_UNSIGNED` | `CS_OPT_ON` / `CS_OPT_OFF` | Forces printing immediate values as unsigned. |

Sources: [include/capstone/capstone.h:444-490](), [cs.c:1047-1172]()

## Disassembly Patterns

Capstone offers two primary patterns for disassembling code: the high-level "Bulk" API and the low-level "Iterative" API.

### 1. Bulk Disassembly (`cs_disasm`)
The `cs_disasm()` function is the simplest way to disassemble a block of code. It allocates an array of `cs_insn` structures for you.

```c
cs_insn *insn;
size_t count = cs_disasm(handle, code, code_size, address, 0, &insn);
if (count > 0) {
    // Process instructions...
    cs_free(insn, count); // Must free the array
}
```
**Pros**: Easy to use, handles memory allocation automatically.
**Cons**: Requires a single large allocation for all instructions; less efficient for very large streams.

Sources: [cs.c:1208-1246]()

### 2. Iterative Disassembly (`cs_disasm_iter`)
For more control or memory-constrained environments, `cs_disasm_iter()` disassembles one instruction at a time into a pre-allocated buffer.

```c
cs_insn *insn = cs_malloc(handle); // Allocate a single instruction buffer
const uint8_t *code_ptr = code;
size_t code_size_remaining = code_size;
uint64_t address_ptr = address;

while (cs_disasm_iter(handle, &code_ptr, &code_size_remaining, &address_ptr, insn)) {
    // Process single instruction in 'insn'
}
cs_free(insn, 1);
```
**Pros**: Constant memory usage; allows stopping disassembly based on instruction logic (e.g., reaching a `RET`).
**Cons**: Requires manual loop and pointer management.

Sources: [cs.c:1248-1300]()

## The Disassembly Pipeline

This diagram shows how data flows from raw bytes to the human-readable `cs_insn` structure.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CS as "cs_struct (Handle)"
    participant Arch as "Arch Module (e.g. X86Module)"
    participant Dec as "MC Disassembler"
    participant Print as "InstPrinter / SStream"
    
    App->>CS: cs_disasm(handle, code, ...)
    CS->>Arch: arch_disallowed_mode_mask check
    Arch->>Dec: Decode bytes to MCInst
    Dec-->>Arch: MCInst (internal IDs)
    Arch->>Print: SStream_Init() & Printer_t()
    Print-->>CS: Mnemonic & OpStr strings
    CS->>App: Array of cs_insn
```

Sources: [cs.c:913-965](), [cs_priv.h:85-124](), [SStream.c:62-71]()

## Handling Disassembled Instructions

The result of disassembly is the `cs_insn` structure [include/capstone/capstone.h:1020-1038]().

| Field | Description |
|-------|-------------|
| `id` | Internal instruction ID (e.g., `X86_INS_MOV`). |
| `address` | Virtual address of the instruction. |
| `size` | Size of the instruction in bytes. |
| `bytes[24]` | Raw machine code. |
| `mnemonic[32]` | Human-readable opcode (e.g., "mov"). |
| `op_str[160]` | Human-readable operands (e.g., "rax, 1"). |
| `detail` | Pointer to `cs_detail` (if `CS_OPT_DETAIL` is ON). |

### Example: Printing Instructions
```c
for (size_t i = 0; i < count; i++) {
    printf("0x%"PRIx64":\t%s\t%s\n", 
           insn[i].address, insn[i].mnemonic, insn[i].op_str);
}
```

Sources: [include/capstone/capstone.h:1020-1038](), [cstool/cstool.c:309-366]()

## Memory Management

Capstone manages internal state in the `cs_struct`. Users can override the default `malloc`/`free` behavior using `CS_OPT_MEM` for kernel-mode or embedded deployments [cs.c:479-524]().

### Bulk vs. Iterative Memory Flow

```mermaid
graph LR
    subgraph "Bulk Pattern (cs_disasm)"
    B1["Alloc Array"] --> B2["Fill Instructions"] --> B3["User Processes"] --> B4["cs_free()"]
    end
    
    subgraph "Iterative Pattern (cs_disasm_iter)"
    I1["Alloc Single Buffer"] --> I2["Fill One"] --> I3["User Processes"] --> I4["Repeat/Update Pointers"] --> I5["cs_free()"]
    end
```

Sources: [cs.c:1208-1300](), [include/capstone/capstone.h:240-255]()

## Error Handling

Most API functions return `cs_err`. It is critical to check these, especially during initialization and option setting.

| Error Code | Meaning |
|------------|---------|
| `CS_ERR_OK` | Success. |
| `CS_ERR_MEM` | Allocation failed. |
| `CS_ERR_ARCH` | Unsupported architecture. |
| `CS_ERR_HANDLE` | Invalid `csh` handle. |
| `CS_ERR_MODE` | Mode incompatible with architecture. |

Sources: [cs.c:752-801](), [include/capstone/capstone.h:507-529]()

## Cleaning Up

To prevent memory leaks, resources must be released in reverse order of allocation.

1.  **Free Instructions**: Use `cs_free(insn, count)` for results from `cs_disasm` [cs.c:854-867]().
2.  **Close Handle**: Use `cs_close(&handle)` to destroy the engine instance and associated architecture-specific data [cs.c:869-886]().

Sources: [cs.c:854-886]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [arch/HPPA/HPPAInstPrinter.c](arch/HPPA/HPPAInstPrinter.c)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/cstool_powerpc.c](cstool/cstool_powerpc.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [include/capstone/cs_operand.h](include/capstone/cs_operand.h)
- [include/capstone/ppc.h](include/capstone/ppc.h)
- [suite/auto-sync/src/autosync/cpptranslator/Configurator.py](suite/auto-sync/src/autosync/cpptranslator/Configurator.py)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



## Purpose and Scope

This document provides a comprehensive reference to the Capstone Disassembly Engine's public API. It covers the core functions, data structures, options, and constants required to integrate Capstone into applications. The API enables disassembling machine code across multiple architectures with a consistent interface.

For basic usage examples, see [Basic Usage](#2.1). For details on extended information provided by Detail Mode, see [Detail Mode](#2.3). For information about memory management configuration, see [Memory Management](#2.4).

## Core API Data Types

The Capstone API uses several fundamental data types to manage the disassembly lifecycle and represent instruction data.

### System Mapping: Data Entities
This diagram bridges the natural language concepts of "Instructions" and "Handles" to the specific C structures used in the codebase.

```mermaid
classDiagram
    class "csh" {
        <<typedef>>
        uintptr_t handle
    }
    class "cs_insn" {
        unsigned int id
        uint64_t alias_id
        uint64_t address
        uint16_t size
        uint8_t bytes[24]
        char mnemonic[CS_MNEMONIC_SIZE]
        char op_str[160]
        cs_detail* detail
    }
    class "cs_detail" {
        uint16_t regs_read[20]
        uint8_t regs_read_count
        uint16_t regs_write[47]
        uint8_t regs_write_count
        uint8_t groups[16]
        uint8_t groups_count
        bool writeback
        union arch_specific_detail
    }
    class "cs_struct" {
        cs_arch arch
        cs_mode mode
        Printer_t printer
        Disasm_t disasm
        cs_err errnum
        insn_map* insn_map
    }
    "csh" ..> "cs_struct" : Points to internal
    "cs_insn" --> "cs_detail" : contains pointer to
```
Sources: [include/capstone/capstone.h:90-90](), [include/capstone/capstone.h:460-498](), [include/capstone/capstone.h:408-457](), [cs_priv.h:85-124]()

### Key Data Types

| Type | Description |
|------|-------------|
| `csh` | Handle type (opaque `uintptr_t`) used with all API functions. |
| `cs_insn` | Structure containing disassembled instruction information (mnemonic, operands, address). |
| `cs_detail` | Structure containing detailed metadata (registers, groups) enabled via `CS_OPT_DETAIL`. |
| `cs_err` | Error code enumeration for reporting success or failure. |
| `cs_struct` | The internal structure representing the engine state for a handle. |

Sources: [include/capstone/capstone.h:90-90](), [include/capstone/capstone.h:460-498](), [cs_priv.h:85-124]()

## Core API Functions

### Initialization and Lifecycle
The lifecycle of a Capstone engine instance involves opening a handle, configuring it, and eventually closing it to free memory.

```mermaid
flowchart LR
    A["Application"] --> B["cs_open()"]
    B --> C["cs_option()"]
    C --> D["cs_disasm()"]
    D --> E["cs_free()"]
    E --> F["cs_close()"]
    
    subgraph "Internal cs_open Logic"
        B --> B1["Check arch registration"]
        B1 --> B2["cs_mem_calloc(cs_struct)"]
        B2 --> B3["arch_init()"]
    end
```
Sources: [cs.c:804-851](), [cs.c:853-886]()

#### cs_open
`cs_err cs_open(cs_arch arch, cs_mode mode, csh *handle);`
Initializes the engine for a specific architecture and mode. It allocates a `cs_struct` and assigns the architecture-specific disassembly and printing functions.
Sources: [cs.c:804-851]()

#### cs_close
`cs_err cs_close(csh *handle);`
Closes the handle and releases the internal `cs_struct`. Note that this does not free instruction arrays allocated by `cs_disasm`.
Sources: [cs.c:853-886]()

### Disassembly Functions

#### cs_disasm
`size_t cs_disasm(csh handle, const uint8_t *code, size_t code_len, uint64_t address, size_t count, cs_insn **insn);`
The primary disassembly function. It allocates an array of `cs_insn` structures. The caller is responsible for freeing this memory using `cs_free()`.
Sources: [cs.c:1209-1260]()

#### cs_disasm_iter
`bool cs_disasm_iter(csh handle, const uint8_t **code, size_t *size, uint64_t *address, cs_insn *insn);`
A memory-efficient alternative that disassembles one instruction at a time into a caller-provided buffer. It updates the `code`, `size`, and `address` pointers automatically.
Sources: [cs.c:1284-1335]()

#### cs_free
`void cs_free(cs_insn *insn, size_t count);`
Frees the memory allocated by `cs_disasm`.
Sources: [cs.c:1262-1273]()

### Option Management

#### cs_option
`cs_err cs_option(csh handle, cs_opt_type type, size_t value);`
Configures the engine at runtime. 

| Option Type | Description |
|-------------|-------------|
| `CS_OPT_SYNTAX` | Sets assembly syntax (e.g., `CS_OPT_SYNTAX_INTEL`, `CS_OPT_SYNTAX_ATT`). |
| `CS_OPT_DETAIL` | Enables (`CS_OPT_ON`) or disables (`CS_OPT_OFF`) detailed metadata. |
| `CS_OPT_MODE` | Dynamically changes the architecture mode (e.g., switching ARM to Thumb). |
| `CS_OPT_SKIPDATA` | Enables skipping of non-instruction data bytes. |

Sources: [cs.c:1047-1172](), [include/capstone/capstone.h:269-281]()

## Architecture and Mode Support

Capstone v6 introduces "Auto-Sync" modules derived from LLVM backends, expanding architecture and extension support significantly.

### System Mapping: Architecture Registration
This diagram shows how architecture-specific modules (e.g., `X86Module`, `ARMModule`) are registered into the core engine.

```mermaid
flowchart TD
    subgraph "cs.c Registration"
        A["cs_arch_configs[]"]
        A --> B1["CS_ARCH_CONFIG_X86"]
        A --> B2["CS_ARCH_CONFIG_ARM"]
        A --> B3["CS_ARCH_CONFIG_PPC"]
    end

    subgraph "X86 Module"
        B1 --> C1["X86_global_init"]
        B1 --> C2["X86_option"]
    end

    subgraph "ARM Module"
        B2 --> D1["ARM_global_init"]
        B2 --> D2["ARM_option"]
    end
```
Sources: [cs.c:93-127](), [cs.c:59-81]()

### Architecture Enumeration (cs_arch)
Selected architectures available in `cs_open`:
* `CS_ARCH_X86`: x86 16/32/64-bit.
* `CS_ARCH_ARM` / `CS_ARCH_AARCH64`: ARM and ARM64.
* `CS_ARCH_RISCV`: RISC-V 32/64.
* `CS_ARCH_TRICORE`: TriCore.
* `CS_ARCH_LOONGARCH`: LoongArch.
Sources: [include/capstone/capstone.h:93-127]()

## Utility and Query Functions

#### cs_support
`bool cs_support(int query);`
Checks if the current build of Capstone supports a specific architecture or feature (like `CS_SUPPORT_DIET` or `CS_SUPPORT_X86_REDUCE`).
Sources: [cs.c:712-750]()

#### cs_version
`unsigned int cs_version(int *major, int *minor);`
Returns the library version. The return value is `(major << 8) | minor`.
Sources: [cs.c:526-535]()

#### cs_reg_name / cs_insn_name
`const char *cs_reg_name(csh handle, unsigned int reg_id);`
`const char *cs_insn_name(csh handle, unsigned int insn_id);`
Translates internal numeric IDs to human-readable strings.
Sources: [cs.c:537-554](), [cs.c:575-592]()

## Memory Management Customization

Capstone allows overriding default memory allocation functions, which is critical for kernel-mode or embedded environments where `malloc` is unavailable.

#### CS_OPT_MEM
Users provide a `cs_opt_mem` structure containing function pointers for `malloc`, `calloc`, `realloc`, `free`, and `vsnprintf`.
Sources: [include/capstone/capstone.h:240-255](), [cs.c:1054-1064]()

```c
typedef struct cs_opt_mem {
	cs_malloc_t malloc;
	cs_calloc_t calloc;
	cs_realloc_t realloc;
	cs_free_t free;
	cs_vsnprintf_t vsnprintf;
} cs_opt_mem;
```
Sources: [include/capstone/capstone.h:249-255]()

## Error Handling

All core functions return `cs_err`. Use `cs_strerror` to convert these to strings.

| Error Code | Meaning |
|------------|---------|
| `CS_ERR_OK` | Success. |
| `CS_ERR_MEM` | Memory allocation failed. |
| `CS_ERR_ARCH` | Unsupported architecture. |
| `CS_ERR_HANDLE` | Invalid handle (csh). |
| `CS_ERR_DIET` | Requested information was removed in DIET build. |

Sources: [include/capstone/capstone.h:767-800](), [cs.c:764-801]()

---

# Page: Detail Mode

# Detail Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Mapping.c](Mapping.c)
- [Mapping.h](Mapping.h)
- [arch/X86/X86MappingInsn.inc](arch/X86/X86MappingInsn.inc)
- [arch/X86/X86MappingInsnOp.inc](arch/X86/X86MappingInsnOp.inc)
- [arch/X86/X86MappingInsnOp_reduce.inc](arch/X86/X86MappingInsnOp_reduce.inc)
- [arch/X86/X86MappingInsn_reduce.inc](arch/X86/X86MappingInsn_reduce.inc)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cs_simple_types.h](cs_simple_types.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [tests/details/x86.yaml](tests/details/x86.yaml)

</details>



Detail Mode is a core feature of the Capstone disassembly engine that provides extended information about disassembled instructions. When enabled, this mode exposes additional data such as implicit registers accessed, instruction groups, and architecture-specific details (operands, flags, prefixes) that are not available in the default basic mode.

## Overview and Purpose

By default, Capstone provides basic disassembly information including the instruction ID, address, size, bytes, mnemonic, and operand string. Detail Mode enhances this by exposing low-level instruction characteristics crucial for binary analysis, reverse engineering, and vulnerability research.

### Data Flow from LLVM to Detail Structure

The following diagram bridges the internal LLVM-derived entities to the public `cs_detail` structure.

**Mapping LLVM Entities to Capstone Details**
```mermaid
flowchart TD
    subgraph "Internal Engine Space"
        MCI["MCInst (Internal representation)"]
        IMAP["insn_map (Internal Mapping)"]
        LUT["x86_insn_lut / x86_insn_reg_lut"]
    end

    subgraph "Public API Space"
        CSD["cs_detail"]
        OPS["Architecture Operands (e.g., cs_x86_op)"]
        REGS["Implicit Registers (regs_read/regs_write)"]
        GRPS["Instruction Groups"]
    end

    MCI -->|"post_printer()"| CSD
    IMAP -->|"Mapping.c"| REGS
    IMAP -->|"Mapping.c"| GRPS
    LUT -->|"X86-specific lookup"| REGS
    MCI -->|"Arch-specific mapping"| OPS
```
Sources: [cs_priv.h:61-83](), [cs_priv.h:107-115](), [cs.c:913-964]()

## Enabling Detail Mode

Detail Mode is **disabled by default** to optimize performance and memory usage. It is controlled via the `cs_option()` API using the `CS_OPT_DETAIL` type.

```c
cs_err cs_option(csh handle, cs_opt_type type, size_t value);
```

### Option Values
*   `CS_OPT_ON`: Enables full instruction details.
*   `CS_OPT_OFF`: Disables details (default).
*   `CS_OPT_DETAIL_REAL`: Provides real instruction details even for alias instructions (added in v6).

Example of enabling Detail Mode:
```c
csh handle;
cs_open(CS_ARCH_X86, CS_MODE_64, &handle);
cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON);
```
Sources: [include/capstone/capstone.h:269-281](), [cs.c:1069-1080](), [bindings/python/capstone/__init__.py:230-231]()

## The cs_detail Structure

When Detail Mode is enabled, the `cs_detail` structure is populated for each disassembled instruction. This structure contains both common metadata and architecture-specific unions.

### Structure Definition and Hierarchy
```mermaid
classDiagram
    class cs_insn {
        unsigned int id
        uint64_t address
        uint16_t size
        uint8_t bytes[24]
        char mnemonic[CS_MNEMONIC_SIZE]
        char op_str[160]
        cs_detail* detail
    }
    
    class cs_detail {
        uint16_t regs_read[20]
        uint8_t regs_read_count
        uint16_t regs_write[40]
        uint8_t regs_write_count
        uint8_t groups[16]
        uint8_t groups_count
        bool writeback
        union arch
    }
    
    cs_insn --> cs_detail : detail pointer
    
    class arch {
        cs_x86 x86
        cs_arm arm
        cs_aarch64 aarch64
        cs_mips mips
        cs_ppc ppc
        cs_riscv riscv
    }
    
    cs_detail --> arch : contains architecture specific union
```
Sources: [include/capstone/capstone.h:459-494](), [cs_priv.h:85-124]()

### Common Fields
| Field | Description |
|-------|-------------|
| `regs_read` | Array of register IDs implicitly read by the instruction (e.g., `EFLAGS` in `ADC`). |
| `regs_write` | Array of register IDs implicitly modified (e.g., `STACK` pointer in `PUSH`). |
| `groups` | Array of architecture-independent and dependent groups (e.g., `CS_GRP_JUMP`, `X86_GRP_AVX`). |
| `writeback` | Boolean indicating if the instruction performs address writeback. |

Sources: [include/capstone/capstone.h:408-420](), [arch/X86/X86MappingInsn.inc:63-67]()

## Architecture-Specific Details

Each architecture provides a rich set of metadata within the `cs_detail` union.

### X86 Details (`cs_x86`)
In X86, the detail mode exposes:
*   **Prefixes**: Up to 4 bytes of instruction prefixes [tests/details/x86.yaml:15]().
*   **Encoding**: Offsets and sizes for ModR/M, SIB, Displacement, and Immediates [tests/details/x86.yaml:19-23]().
*   **Flags**: Detailed EFLAGS/FPU status word updates (Modified, Tested, Undefined, Reset, Set) [arch/X86/X86MappingInsnOp.inc:6-14]().
*   **Operands**: Precise access types (`CS_AC_READ`, `CS_AC_WRITE`, `CS_AC_READ_WRITE`) [tests/details/x86.yaml:29-35]().

### Auto-Sync Modules (ARM, AArch64, RISC-V, etc.)
With the v6 release, modules updated via the **Auto-Sync** mechanism (based on LLVM 16-18) provide significantly more detail:
*   **AArch64**: Detailed system operands, SME/SVE extension details, and exact floating-point immediates [docs/cs_v6_release_guide.md:117-123]().
*   **PPC/SystemZ**: Instruction encoding formats loosely following ISA formats [docs/cs_v6_release_guide.md:97-104]().
*   **SystemZ**: Address mode specifications for memory operands and bit-width for immediates [docs/cs_v6_release_guide.md:134-141]().

Sources: [docs/cs_v6_release_guide.md:3-7](), [docs/cs_v6_release_guide.md:33-44](), [arch/X86/X86MappingInsnOp.inc:1-50]()

## Internal Implementation and Pipeline

The population of `cs_detail` occurs during the disassembly pipeline after the initial byte decoding.

**Disassembly Detail Pipeline**
```mermaid
sequenceDiagram
    participant API as "cs_disasm()"
    participant Internal as "cs_disasm_iter()"
    participant Decoder as "Arch-specific Decoder (e.g., X86_getInstruction)"
    participant Mapping as "Mapping.c / fill_insn()"

    API->>Internal: Loop over code
    Internal->>Decoder: Decode bytes to MCInst
    Decoder-->>Internal: Return MCInst
    Internal->>Mapping: fill_insn(handle, cs_insn, MCInst)
    Note over Mapping: Check handle->detail_opt
    alt Detail Mode ON
        Mapping->>Mapping: Populate regs_read/write from insn_map
        Mapping->>Mapping: Populate groups from insn_map
        Mapping->>Mapping: Call post_printer() for arch-specific ops
    else Detail Mode OFF
        Mapping->>Mapping: Skip metadata population
    end
    Mapping-->>API: Return cs_insn[]
```
Sources: [cs.c:913-964](), [cs_priv.h:17-20](), [cs_priv.h:85-124]()

## Performance and Memory Impact

Detail Mode has significant implications for resource-constrained environments:
*   **Memory Allocation**: The `cs_detail` structure is quite large (several hundred bytes). In the default configuration, `cs_disasm` allocates memory for these structures for every instruction [cs.c:44-50]().
*   **DIET Mode**: If Capstone is compiled with `CAPSTONE_BUILD_DIET=ON`, most detailed information (mnemonics, groups, register names) is removed to minimize the binary footprint. `cs_support(CS_SUPPORT_DIET)` can be used to check this at runtime [CMakeLists.txt:142-144](), [include/capstone/capstone.h:129-132]().
*   **Kernel Mode**: For OS kernel or firmware deployments, `INSN_CACHE_SIZE` is reduced (e.g., from 32 to 8) to mitigate stack size issues when processing details [cs.c:44-50]().

Sources: [cs.c:44-50](), [CMakeLists.txt:74](), [include/capstone/capstone.h:132-137]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [contrib/cs_driver/cs_driver/cs_driver.c](contrib/cs_driver/cs_driver/cs_driver.c)
- [contrib/windows_kernel/libc.cpp](contrib/windows_kernel/libc.cpp)
- [contrib/windows_kernel/libc.h](contrib/windows_kernel/libc.h)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [windows/winkernel_mm.c](windows/winkernel_mm.c)
- [windows/winkernel_mm.h](windows/winkernel_mm.h)

</details>



This document describes how Capstone manages memory, including the default system memory allocation and how users can customize memory management for their specific needs. The memory management system in Capstone is designed to be flexible, allowing both standard system memory allocation and custom memory management implementations.

## Core Memory Management Concepts

Capstone provides two approaches to memory management:

1.  **System Dynamic Memory Management**: Uses standard system functions like `malloc`, `calloc`, `realloc`, and `free` (default).
2.  **Custom Memory Management**: Allows users to provide their own memory management functions via `CS_OPT_MEM`.

Memory management must be set up before any other Capstone API is called, even before initializing the library with `cs_open()`. If any memory-dependent function is called before setup, Capstone returns `CS_ERR_MEMSETUP` [include/capstone/capstone.h:251]().

### Code Entity Mapping: Memory API to Internal Pointers

The following diagram bridges the public `cs_opt_mem` structure to the internal global function pointers used throughout the engine.

```mermaid
graph LR
    subgraph "Public API Space"
        CS_OPT_MEM["CS_OPT_MEM (Option Type)"]
        cs_opt_mem["struct cs_opt_mem"]
    end

    subgraph "Internal Engine Space (cs.c)"
        cs_mem_malloc["cs_mem_malloc"]
        cs_mem_calloc["cs_mem_calloc"]
        cs_mem_realloc["cs_mem_realloc"]
        cs_mem_free["cs_mem_free"]
        cs_vsnprintf["cs_vsnprintf"]
    end

    cs_opt_mem -- "malloc" --> cs_mem_malloc
    cs_opt_mem -- "calloc" --> cs_mem_calloc
    cs_opt_mem -- "realloc" --> cs_mem_realloc
    cs_opt_mem -- "free" --> cs_mem_free
    cs_opt_mem -- "vsnprintf" --> cs_vsnprintf
```
Sources: [cs_priv.h:138-142](), [include/capstone/capstone.h:236-241]()

## Memory Management Configuration

### System-provided Dynamic Memory

By default, Capstone uses system-provided memory management functions. This is enabled via the `CAPSTONE_USE_SYS_DYN_MEM` definition, typically set in the build system [CMakeLists.txt:147-149]().

The implementation varies across different platforms:

*   **Standard Platforms**: Uses standard C library functions (`malloc`, `calloc`, `realloc`, `free`, `vsnprintf`) [cs.c:9-12]().
*   **Windows Kernel**: Uses Windows-specific kernel memory functions defined in `winkernel_mm.c` [windows/winkernel_mm.c:19-131]().
*   **OS X Kernel**: Uses `libkern` functions [cs.c:5-7]().

### Custom Memory Management

Capstone allows users to provide their own memory management functions through the `CS_OPT_MEM` option. This is essential for kernel-mode deployments or embedded systems where `malloc` is unavailable.

The function pointers are defined as follows:
*   `cs_malloc_t`: `void* (*)(size_t size)`
*   `cs_calloc_t`: `void* (*)(size_t nmemb, size_t size)`
*   `cs_realloc_t`: `void* (*)(void *ptr, size_t size)`
*   `cs_free_t`: `void (*)(void *ptr)`
*   `cs_vsnprintf_t`: `int (*)(char *str, size_t size, const char *format, va_list ap)`

Sources: [include/capstone/capstone.h:240-255](), [cs_priv.h:138-142]()

## Setting Up Memory Management

To set up custom memory management, call `cs_option()` with the `CS_OPT_MEM` option type. This is the only Capstone API that can be called with a `NULL` handle (handle `0`).

```mermaid
sequenceDiagram
    participant App as Application
    participant CS as Capstone (cs.c)
    
    App->>CS: cs_option(0, CS_OPT_MEM, &mem_struct)
    Note over CS: Updates global pointers:<br/>cs_mem_malloc, cs_mem_free, etc.
    CS-->>App: CS_ERR_OK
    
    App->>CS: cs_open(arch, mode, &handle)
    Note over CS: cs_open calls cs_mem_calloc(1, sizeof(cs_struct))
    alt Pointers Valid
        CS-->>App: CS_ERR_OK
    else Pointers NULL
        CS-->>App: CS_ERR_MEMSETUP
    end
```
Sources: [cs.c:804-811](), [cs.c:1054-1064]()

## Windows Kernel-Mode Deployment

For Windows drivers, Capstone provides a dedicated implementation in `windows/winkernel_mm.c`. It uses `ExAllocatePoolWithTag` with the tag `'kwsC'` (`CS_WINKERNEL_POOL_TAG`) [windows/winkernel_mm.c:9-10]().

Key characteristics of the Windows Kernel implementation:
*   **Non-Paged Pool**: Allocations use `NonPagedPool` for stability across IRQLs [windows/winkernel_mm.c:48]().
*   **Memory Alignment**: Uses `MEMORY_ALLOCATION_ALIGNMENT` [windows/winkernel_mm.c:14]().
*   **Safe String Formatting**: `cs_winkernel_vsnprintf` handles the return value differences of kernel-mode `_vsnprintf` [windows/winkernel_mm.c:102-131]().

Sources: [windows/winkernel_mm.c:1-131](), [cs.c:21-23]()

## Memory Allocation in Capstone

### Handle Allocation
When `cs_open()` is called, a handle structure `cs_struct` is allocated using `cs_mem_calloc` [cs.c:820](). This structure maintains the state for the lifetime of the handle, including:
*   Architecture-specific modules (e.g., `X86_global_init`) [cs.c:85]().
*   Instruction caches [cs_priv.h:106]().
*   Custom mnemonic lists [cs_priv.h:121-122]().

### Instruction Disassembly
During `cs_disasm()`, Capstone allocates memory for the array of `cs_insn` structures returned to the user.
*   **Instruction Cache**: Internal caching uses `INSN_CACHE_SIZE`. This is reduced from 32 to 8 for kernel/firmware builds to save stack space [cs.c:44-50]().

### Memory Cleanup
The `cs_close()` function frees all associated memory, including the `printer_info`, `mnem_list`, `insn_cache`, and the `cs_struct` handle itself [cs.c:853-885]().

## Diet Mode and Memory Usage

Capstone provides a **Diet Mode** (`CAPSTONE_DIET`) to reduce memory usage. This is particularly effective for embedded systems.
*   **Reduced Structures**: Omit instruction mnemonics and operand strings.
*   **Smaller Cache**: Reduces `INSN_CACHE_SIZE` to 8 [cs.c:49]().
*   **No Printing**: Disables instruction printing logic to save binary space [cs.c:55-57]().

Sources: [CMakeLists.txt:142-144](), [cs.c:44-50](), [docs/cs_v6_release_guide.md:75-78]()

## Best Practices for Custom Allocators

1.  **Thread Safety**: Capstone's global memory pointers are shared. Custom allocators must be thread-safe if multiple handles are opened across threads.
2.  **Zero-Length Allocations**: Capstone's internal logic expects `malloc(0)` to behave safely or be avoided. The Windows Kernel implementation explicitly asserts on zero-length allocations [windows/winkernel_mm.c:33]().
3.  **Handle Cleanup**: Always call `cs_free()` on instructions returned by `cs_disasm()` and `cs_close()` on the handle to prevent leaks.

Sources: [cs.c:853-885](), [windows/winkernel_mm.c:33]()

---

# Page: Architecture-Specific Modules

# Architecture-Specific Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCInstrDesc.c](MCInstrDesc.c)
- [MCInstrDesc.h](MCInstrDesc.h)
- [MCRegisterInfo.c](MCRegisterInfo.c)
- [MCRegisterInfo.h](MCRegisterInfo.h)
- [arch/AArch64/AArch64Module.c](arch/AArch64/AArch64Module.c)
- [arch/ARM/ARMGenAsmWriter.inc](arch/ARM/ARMGenAsmWriter.inc)
- [arch/ARM/ARMGenDisassemblerTables.inc](arch/ARM/ARMGenDisassemblerTables.inc)
- [arch/ARM/ARMGenInstrInfo.inc](arch/ARM/ARMGenInstrInfo.inc)
- [arch/ARM/ARMGenRegisterInfo.inc](arch/ARM/ARMGenRegisterInfo.inc)
- [arch/ARM/ARMGenSubtargetInfo.inc](arch/ARM/ARMGenSubtargetInfo.inc)
- [arch/ARM/ARMModule.c](arch/ARM/ARMModule.c)
- [arch/Mips/MipsModule.c](arch/Mips/MipsModule.c)
- [arch/PowerPC/PPCModule.c](arch/PowerPC/PPCModule.c)
- [arch/Sparc/SparcModule.c](arch/Sparc/SparcModule.c)
- [arch/SystemZ/SystemZModule.c](arch/SystemZ/SystemZModule.c)
- [arch/X86/X86GenRegisterInfo.inc](arch/X86/X86GenRegisterInfo.inc)
- [arch/X86/X86Module.c](arch/X86/X86Module.c)
- [arch/XCore/XCoreModule.c](arch/XCore/XCoreModule.c)

</details>



This document provides a high-level overview of how the Capstone Disassembly Engine handles different CPU architectures. Capstone's modular design enables support for a wide range of architectures while maintaining a consistent API. This page explains the common module pattern, the role of LLVM-generated components, and the core data structures used across all architectures.

## Architecture Module Overview

Capstone's architecture-specific modules are located in the `arch/` directory. Each supported architecture follows a standardized structural pattern involving a Disassembler, an Instruction Printer, and a Mapping layer.

```mermaid
graph TD
    A["Capstone Handle (cs_struct)"] --> B["Architecture Module"]
    
    subgraph Module_Components ["Standard Module Pattern"]
        B --> C["Disassembler (Disasm)"]
        B --> D["Instruction Printer (InstPrinter)"]
        B --> E["Mapping Component"]
    end

    subgraph LLVM_Source ["Auto-Sync Source (.inc files)"]
        F["GenDisassemblerTables.inc"] -.-> C
        G["GenAsmWriter.inc"] -.-> D
        H["GenRegisterInfo.inc"] -.-> E
        I["GenInstrInfo.inc"] -.-> E
    end

    C --> J["MCInst (Internal Representation)"]
    J --> D
    J --> E
    E --> K["cs_insn (Public API)"]
```

Sources: [arch/X86/X86Module.c:13-31](), [arch/ARM/ARMModule.c:13-35](), [arch/Mips/MipsModule.c:13-30]()

## The Common Module Pattern

Every architecture module in Capstone (e.g., X86, ARM, MIPS) implements a standard interface to plug into the core engine. This is primarily managed through a "Global Init" function that populates the `cs_struct` with architecture-specific function pointers.

### 1. The Module Entry Point
Each architecture defines a `global_init` function (e.g., `X86_global_init`, `ARM_global_init`) which sets up the dispatch table for the handle.

| Field | Purpose | Example Entity |
|-------|---------|----------------|
| `ud->disasm` | Main decoding logic | `X86_getInstruction` |
| `ud->printer` | Assembly string generation | `ARM_printer` |
| `ud->insn_id` | Map internal opcode to public ID | `Mips_get_insn_id` |
| `ud->reg_name` | String lookup for registers | `AArch64_reg_name` |

Sources: [arch/X86/X86Module.c:13-31](), [arch/AArch64/AArch64Module.c:12-34](), [arch/Sparc/SparcModule.c:11-31]()

### 2. LLVM-Generated Components (.inc files)
Capstone leverages LLVM's TableGen backend to generate massive lookup tables for instruction decoding and printing. These are included as `.inc` files:
*   **`GenDisassemblerTables.inc`**: Contains the state machines for the `MCD_OPC_Decode` logic used to parse raw bytes. [arch/ARM/ARMGenDisassemblerTables.inc:35-126]()
*   **`GenAsmWriter.inc`**: Contains large string buffers (`AsmStrs`) and logic to map opcodes to mnemonics. [arch/ARM/ARMGenAsmWriter.inc:21-180]()
*   **`GenRegisterInfo.inc`**: Defines the register enums and register classes (e.g., `X86_GR32`, `ARM_GPR`). [arch/X86/X86GenRegisterInfo.inc:15-294]()
*   **`GenInstrInfo.inc`**: Provides metadata about instructions, such as implicit registers and operand constraints. [arch/ARM/ARMGenInstrInfo.inc:17-252]()

## Core Internal Structures

The interaction between the disassembler and the printer is mediated by LLVM-derived structures that abstract the hardware details.

### MCInst and MCOperand
`MCInst` is the central "Machine Code Instruction" structure. It holds the internal opcode and an array of `MCOperand` objects representing registers, immediates, or memory references.
Sources: [arch/ARM/ARMGenDisassemblerTables.inc:14-16](), [MCInstrDesc.h:79-96]()

### MCRegisterInfo (MRI)
The `MCRegisterInfo` structure stores the register hierarchy (sub-registers, super-registers) and names. It is initialized during `global_init` using architecture-specific MRI init functions.
Sources: [MCRegisterInfo.c:28-50](), [arch/X86/X86Module.c:15-20]()

```mermaid
graph LR
    subgraph Code_Entities ["Code Entity Space"]
        RI["MCRegisterInfo struct"]
        RD["MCRegisterDesc struct"]
        RC["MCRegisterClass struct"]
    end

    subgraph Logic ["Logic Space"]
        Init["MCRegisterInfo_InitMCRegisterInfo()"]
        Match["MCRegisterInfo_getMatchingSuperReg()"]
        Sub["MCRegisterInfo_getSubReg()"]
    end

    Init -- "populates" --> RI
    RI -- "contains" --> RD
    RI -- "contains" --> RC
    Match -- "queries" --> RI
    Sub -- "queries" --> RI
```

Sources: [MCRegisterInfo.c:28-50](), [MCRegisterInfo.c:86-110](), [MCRegisterInfo.c:112-130]()

## Supported Architecture Groups

For detailed technical implementation of specific architectures, refer to the following child pages:

*   **[X86 Architecture](#3.1)**: Covers the multi-stage decoding pipeline, Intel/AT&T syntax printers, and EFLAGS metadata.
*   **[ARM and AArch64 Architectures](#3.2)**: Covers 32/64-bit ARM, Thumb mode, SME/SVE extensions, and complex addressing modes.
*   **[MIPS Architecture](#3.3)**: Covers MIPS32/64, microMIPS, and MIPS16 variants.
*   **[PowerPC Architecture](#3.4)**: Covers branch predication, Altivec/VSX, and AIX syntax.
*   **[Other Architectures](#3.5)**: Overview of RISC-V, SystemZ, Sparc, TriCore, BPF, WASM, and others.

## Configuration and Options
Architecture modules handle handle-specific configurations via an `option` function. This is where features like syntax (Intel vs AT&T) or modes (32-bit vs 64-bit) are toggled.

```c
// Example from arch/X86/X86Module.c
case CS_OPT_SYNTAX:
    switch (value) {
        case CS_OPT_SYNTAX_INTEL:
            handle->printer = X86_Intel_printInst;
            break;
        case CS_OPT_SYNTAX_ATT:
            handle->printer = X86_ATT_printInst;
            break;
    }
```
Sources: [arch/X86/X86Module.c:59-92](), [arch/PowerPC/PPCModule.c:33-50]()

---

# Page: X86 Architecture

# X86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCInst.c](MCInst.c)
- [MCInst.h](MCInst.h)
- [arch/Mips/MipsDisassembler.h](arch/Mips/MipsDisassembler.h)
- [arch/X86/X86ATTInstPrinter.c](arch/X86/X86ATTInstPrinter.c)
- [arch/X86/X86Disassembler.c](arch/X86/X86Disassembler.c)
- [arch/X86/X86Disassembler.h](arch/X86/X86Disassembler.h)
- [arch/X86/X86DisassemblerDecoder.c](arch/X86/X86DisassemblerDecoder.c)
- [arch/X86/X86DisassemblerDecoder.h](arch/X86/X86DisassemblerDecoder.h)
- [arch/X86/X86DisassemblerDecoderCommon.h](arch/X86/X86DisassemblerDecoderCommon.h)
- [arch/X86/X86GenAsmWriter.inc](arch/X86/X86GenAsmWriter.inc)
- [arch/X86/X86GenAsmWriter1.inc](arch/X86/X86GenAsmWriter1.inc)
- [arch/X86/X86GenAsmWriter1_reduce.inc](arch/X86/X86GenAsmWriter1_reduce.inc)
- [arch/X86/X86GenAsmWriter_reduce.inc](arch/X86/X86GenAsmWriter_reduce.inc)
- [arch/X86/X86GenDisassemblerTables.inc](arch/X86/X86GenDisassemblerTables.inc)
- [arch/X86/X86GenDisassemblerTables_reduce.inc](arch/X86/X86GenDisassemblerTables_reduce.inc)
- [arch/X86/X86GenInstrInfo.inc](arch/X86/X86GenInstrInfo.inc)
- [arch/X86/X86GenInstrInfo_reduce.inc](arch/X86/X86GenInstrInfo_reduce.inc)
- [arch/X86/X86ImmSize.inc](arch/X86/X86ImmSize.inc)
- [arch/X86/X86IntelInstPrinter.c](arch/X86/X86IntelInstPrinter.c)
- [arch/X86/X86Mapping.c](arch/X86/X86Mapping.c)
- [arch/X86/X86Mapping.h](arch/X86/X86Mapping.h)
- [arch/X86/X86MappingInsn.inc](arch/X86/X86MappingInsn.inc)
- [arch/X86/X86MappingInsnOp.inc](arch/X86/X86MappingInsnOp.inc)
- [arch/X86/X86MappingInsnOp_reduce.inc](arch/X86/X86MappingInsnOp_reduce.inc)
- [arch/X86/X86MappingInsn_reduce.inc](arch/X86/X86MappingInsn_reduce.inc)
- [tests/details/x86.yaml](tests/details/x86.yaml)

</details>



This page documents the implementation of X86 architecture support in the Capstone Disassembly Engine. It covers the internal representation, disassembly process, and output formatting for x86 and x86-64 instructions. For information about using the X86 architecture in the Capstone API, see the main API documentation.

## Overview

The X86 architecture module in Capstone supports disassembling x86 machine code in 16-bit, 32-bit, and 64-bit modes. It handles complex instruction encoding details including prefixes, multiple addressing modes, and various operand types. The module can produce output in both Intel and AT&T assembly syntax formats.

### Architecture Diagram

```mermaid
graph TD
    subgraph "X86 Architecture Module"
        Decoder["X86 Decoder (X86DisassemblerDecoder.c)"]
        Disasm["X86 Disassembler (X86Disassembler.c)"]
        Mapping["X86 Mapping (X86Mapping.c)"]
        IntelPrinter["Intel Syntax Printer (X86IntelInstPrinter.c)"]
        ATTPrinter["AT&T Syntax Printer (X86ATTInstPrinter.c)"]
    end

    InputBytes["Machine Code Bytes"] --> Decoder
    Decoder --> Disasm
    Disasm --> |"MCInst"| IntelPrinter
    Disasm --> |"MCInst"| ATTPrinter
    Mapping --> Disasm
    Mapping --> IntelPrinter
    Mapping --> ATTPrinter
    IntelPrinter --> |"Intel Syntax"| ASMOutput["Assembly Output"]
    ATTPrinter --> |"AT&T Syntax"| ASMOutput
```

Sources: [arch/X86/X86DisassemblerDecoder.c:15-74](), [arch/X86/X86Disassembler.c:14-74](), [arch/X86/X86IntelInstPrinter.c:14-18](), [arch/X86/X86ATTInstPrinter.c:14-18](), [arch/X86/X86Mapping.c:15-18]()

## Disassembly Process

The X86 disassembly process follows a multi-stage pipeline to convert raw machine code bytes into human-readable assembly.

```mermaid
flowchart TD
    A["Raw Machine Code"] --> B["Read Prefixes"]
    B --> C["Determine Context (contextForAttrs)"]
    C --> D["Read Opcode"]
    D --> E["Determine Opcode Type"]
    E --> F["ModRM Required? (modRMRequired)"]
    F -->|"Yes"| G["Read ModRM Byte"]
    F -->|"No"| H["Lookup Instruction (decode)"]
    G --> H
    H --> I["Extract Operands"]
    I --> J["Generate MCInst"]
    J --> K["Apply Intel/AT&T Formatting"]
    K --> L["Assembly Output"]
```

Sources: [arch/X86/X86DisassemblerDecoder.c:404-597](), [arch/X86/X86DisassemblerDecoder.c:156-256](), [arch/X86/X86Disassembler.c:701-754]()

### Instruction Context

The disassembly begins by determining the instruction context based on attributes such as mode (16-bit, 32-bit, or 64-bit), address size, operand size, and mandatory prefixes. The `contextForAttrs` function [arch/X86/X86DisassemblerDecoder.c:77-80]() maps an attribute mask to an `InstructionContext`.

```mermaid
graph TD
    A["Instruction Bytes"] --> B["Read Prefix Bytes"]
    B --> C{"Prefix Type?"}
    C -->|"REX (0x40-0x4F)"| D["64-bit Mode"]
    C -->|"Operand Size (0x66)"| E["Change Operand Size"]
    C -->|"Address Size (0x67)"| F["Change Address Size"]
    C -->|"Segment Override"| G["Set Segment"]
    C -->|"Repeat (0xF2/0xF3)"| H["Set Repeat Prefix"]
    C -->|"Lock (0xF0)"| I["Set Lock Prefix"]
    D --> J["Determine Instruction Context (contextForAttrs)"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K["Lookup in Context Table (CONTEXTS_SYM)"]
```

Sources: [arch/X86/X86DisassemblerDecoder.c:77-80](), [arch/X86/X86DisassemblerDecoder.c:351-393](), [arch/X86/X86DisassemblerDecoder.c:404-597]()

## Instruction Representation

Each X86 instruction is internally represented through several data structures that capture its opcode, operands, and other characteristics.

### Internal Instruction Structure

```mermaid
classDiagram
    class InternalInstruction {
        +uint8_t prefixPresent[15]
        +uint8_t opcodeType
        +uint8_t opcode
        +uint8_t modRM
        +uint8_t sib
        +uint8_t hasModRMExtension
        +uint8_t rex
        +uint8_t vex[3]
        +uint32_t operandSize
        +uint32_t addressSize
        +OperandSpecifier operands[X86_MAX_OPERANDS]
        +InstructionContext instructionContext
        +int8_t displacementOffset
        +int8_t displacementSize
        +int8_t immediateOffset
        +int8_t immediateSize
    }
    
    class MCInst {
        +unsigned OpcodePub
        +unsigned Opcode
        +uint8_t size
        +MCOperand Operands[MAX_MC_OPS]
        +bool has_imm
        +uint8_t op1_size
        +cs_insn* flat_insn
        +uint64_t address
        +cs_struct* csh
        +uint8_t x86opsize
        +uint8_t x86_prefix[4]
        +uint8_t imm_size
        +int8_t tied_op_idx[MAX_MC_OPS]
    }
    
    class MCOperand {
        +enum MachineOperandType Kind
        +uint64_t RegVal
        +int64_t ImmVal
        +double FPImmVal
    }
    
    InternalInstruction --> MCInst : translatedTo
    MCInst "1" *-- "many" MCOperand
```

Sources: [arch/X86/X86DisassemblerDecoderCommon.h:117-151](), [MCInst.h:32-51](), [MCInst.h:101-120]()

### Instruction Mapping

The X86 module uses extensive tables to map from internal instruction representations to public API identifiers. The primary structure for this mapping is the `insn_map_x86` struct, defined in [arch/X86/X86Mapping.h:11-22](). This structure is populated by the auto-generated `X86MappingInsn.inc` [arch/X86/X86MappingInsn.inc:6-349]() (or `X86MappingInsn_reduce.inc` [arch/X86/X86MappingInsn_reduce.inc:6-349]() for reduced builds).

```c
typedef struct insn_map_x86 {
    unsigned short id;          // Internal ID
    unsigned short mapid;       // Public ID (X86_INS_*)
    unsigned char is64bit;      // 64-bit only instruction
    uint16_t regs_use[12];      // Implicit registers used
    uint16_t regs_mod[20];      // Implicit registers modified
    unsigned char groups[8];    // Instruction groups
    bool branch;                // Branch instruction flag
    bool indirect_branch;       // Indirect branch flag
} insn_map_x86;
```

Sources: [arch/X86/X86Mapping.h:11-22](), [arch/X86/X86MappingInsn.inc:6-349](), [arch/X86/X86MappingInsn_reduce.inc:6-349]()

## Register Mapping

The X86 module maps between internal register identifiers and their external representation. This mapping handles the various register sizes (8-bit, 16-bit, 32-bit, 64-bit) and special register types. The `X86Mapping.c` file contains the `sib_base_map` [arch/X86/X86Mapping.c:34-38](), `sib_index_map` [arch/X86/X86Mapping.c:52-56](), and `segment_map` [arch/X86/X86Mapping.c:58-61]() arrays for SIB and segment register mapping, along with `reg_name_maps` [arch/X86/X86Mapping.c:79-80]() for register names.

```mermaid
graph TD
    subgraph "Register Mapping System"
        RegID["Internal Register ID (e.g., X86_REG_EAX)"] --> MapFunc["x86_map_register()"]
        MapFunc --> X86Reg["X86_REG_ Enumeration"]
        X86Reg --> RegName["Register Name String (reg_name_maps)"]
        X86Reg --> RegSize["Register Size"]
    end
    
    subgraph "Special Register Maps"
        SIB["SIB Byte"] --> SIBBase["x86_map_sib_base()"]
        SIB --> SIBIndex["x86_map_sib_index()"]
        SegOver["Segment Override"] --> SegMap["x86_map_segment()"]
        
        SIBBase --> X86Reg
        SIBIndex --> X86Reg
        SegMap --> X86Reg
    end
```

Sources: [arch/X86/X86Mapping.c:34-38](), [arch/X86/X86Mapping.c:52-56](), [arch/X86/X86Mapping.c:58-61](), [arch/X86/X86Mapping.c:79-80](), [arch/X86/X86Mapping.c:63-66](), [arch/X86/X86Mapping.c:68-71](), [arch/X86/X86Mapping.c:73-76]()

### Register Size Tables

The `arch_masks` array [arch/X86/X86Mapping.c:22-31]() in `X86Mapping.c` provides masks for different architectural register sizes (16-bit, 32-bit, 64-bit). The `X86Mapping.c` also contains extensive tables like `reg_8` [arch/X86/X86Mapping.c:340-357](), `reg_16` [arch/X86/X86Mapping.c:359-376](), `reg_32` [arch/X86/X86Mapping.c:378-395](), and `reg_64` [arch/X86/X86Mapping.c:397-414]() to map registers to their corresponding sizes.

| Register Type | 32-bit Mode Size | 64-bit Mode Size |
|---------------|------------------|-------------------|
| General Purpose (AX, BX, etc.) | 2 bytes | 2 bytes |
| Extended (EAX, EBX, etc.) | 4 bytes | 4 bytes |
| 64-bit (RAX, RBX, etc.) | 8 bytes | 8 bytes |
| XMM | 16 bytes | 16 bytes |
| YMM | 32 bytes | 32 bytes |
| ZMM | 64 bytes | 64 bytes |
| Segment | 2 bytes | 2 bytes |
| Control/Debug | 4/8 bytes | 8 bytes |

Sources: [arch/X86/X86Mapping.c:22-31](), [arch/X86/X86Mapping.c:340-587](), [arch/X86/X86Mapping.c:590-837]()

## Operand Handling

The X86 architecture has complex operand handling that supports registers, immediates, memory references, and various addressing modes.

### Operand Types 

```mermaid
graph TD
    subgraph "X86 Operand Types"
        Reg["Register Operand (MCOperand_isReg)"]
        Imm["Immediate Operand (MCOperand_isImm)"]
        Mem["Memory Operand"]
    end
    
    subgraph "Memory Operand Components"
        Base["Base Register"]
        Index["Index Register"]
        Scale["Scale (1,2,4,8)"]
        Disp["Displacement"]
        Seg["Segment Override"]
        
        Base --> MemRef["Memory Reference"]
        Index --> MemRef
        Scale --> MemRef
        Disp --> MemRef
        Seg --> MemRef
    end
    
    Mem --> MemRef
```

Sources: [arch/X86/X86IntelInstPrinter.c:590-645](), [arch/X86/X86Disassembler.c:163-203](), [MCInst.h:55-65]()

### Operand Extraction

Operands are extracted from the instruction bytes based on the instruction's encoding fields. The `X86DisassemblerDecoder.c` file contains the logic for decoding ModR/M and SIB bytes to determine memory operands [arch/X86/X86DisassemblerDecoder.c:1041-1288](). The `X86Disassembler.c` file translates these decoded operands into `MCOperand` structures [arch/X86/X86Disassembler.c:590-695]().

```mermaid
flowchart TD
    A["Instruction Specification"] --> B{"Operand Encoding"}
    B -->|"Register"| C["Extract from ModRM.reg/rm or Opcode"]
    B -->|"Immediate"| D["Extract from Immediate field"]
    B -->|"Memory"| E["Construct Memory Reference"]
    
    E --> F["Base from ModRM or SIB"]
    E --> G["Index from SIB"]
    E --> H["Scale from SIB"]
    E --> I["Displacement"]
    E --> J["Segment Override"]
```

Sources: [arch/X86/X86DisassemblerDecoder.c:1041-1288](), [arch/X86/X86Disassembler.c:590-695]()

## Assembly Syntax Output

Capstone supports both Intel and AT&T syntax for X86 assembly output.

### Syntax Differences

| Feature | Intel Syntax | AT&T Syntax |
|---------|-------------|-------------|
| Operand Order | destination, source | source, destination |
| Register Names | no prefix (eax) | prefixed with % (%eax) |
| Immediate Values | no prefix (100) | prefixed with $ ($100) |
| Memory References | `[base + index*scale + disp]` | `disp(base, index, scale)` |
| Size Specification | prefixes memory (`byte ptr [eax]`) | suffixes instruction (`movb`) |

Sources: [arch/X86/X86IntelInstPrinter.c:701-757](), [arch/X86/X86ATTInstPrinter.c:702-829]()

### Instruction Printing Process

The `printInstruction` function, auto-generated in `X86GenAsmWriter.inc` [arch/X86/X86GenAsmWriter.inc:14-15]() (or `X86GenAsmWriter1.inc` [arch/X86/X86GenAsmWriter1.inc:14-15]() for AT&T), is responsible for printing the instruction mnemonic and operands based on the selected syntax. The `X86IntelInstPrinter.c` and `X86ATTInstPrinter.c` files implement the specific formatting rules for each syntax.

```mermaid
flowchart TD
    A["MCInst Instruction"] --> B["Determine Syntax Mode"]
    B -->|"Intel (X86IntelInstPrinter.c)"| C["Intel Formatter"]
    B -->|"AT&T (X86ATTInstPrinter.c)"| D["AT&T Formatter"]
    
    C --> E["Format Mnemonic"]
    C --> F["Format Operands (dst, src)"]
    C --> G["Apply Memory Size Prefix (printi8mem, printi16mem, etc.)"]
    
    D --> H["Format Mnemonic with Size Suffix"]
    D --> I["Format Operands (src, dst)"]
    D --> J["Apply Register/Immediate Prefixes"]
    
    G --> K["Final Assembly String"]
    J --> K
```

Sources: [arch/X86/X86IntelInstPrinter.c:701-757](), [arch/X86/X86ATTInstPrinter.c:702-829](), [arch/X86/X86GenAsmWriter.inc:14-15](), [arch/X86/X86GenAsmWriter1.inc:14-15](), [arch/X86/X86IntelInstPrinter.c:152-200](), [arch/X86/X86ATTInstPrinter.c:134-177]()

## X86-Specific Features

### Prefix Handling

The X86 architecture supports various instruction prefixes that modify instruction behavior. These are detected and processed during the initial decoding phase in `X86DisassemblerDecoder.c` [arch/X86/X86DisassemblerDecoder.c:351-393]().

```mermaid
graph TD
    subgraph "X86 Instruction Prefixes"
        REX["REX (64-bit mode)"]
        VEX["VEX (AVX)"]
        EVEX["EVEX (AVX-512)"]
        OpSize["Operand Size (0x66)"]
        AddrSize["Address Size (0x67)"]
        SegOver["Segment Override"]
        LOCK["LOCK (0xF0)"]
        REP["REP/REPNE (0xF3/0xF2)"]
    end
    
    REX --> ModBehavior["Modifies Instruction Behavior"]
    VEX --> ModBehavior
    EVEX --> ModBehavior
    OpSize --> ModBehavior
    AddrSize --> ModBehavior
    SegOver --> ModBehavior
    LOCK --> ModBehavior
    REP --> ModBehavior
```

Sources: [arch/X86/X86DisassemblerDecoder.c:351-393](), [arch/X86/X86DisassemblerDecoder.c:404-597]()

### x86-64 Mode Extensions

The 64-bit mode introduces several extensions to the x86 architecture. The `X86DisassemblerDecoder.c` handles the detection of 64-bit mode and REX prefixes [arch/X86/X86DisassemblerDecoder.c:343-349](). Register mapping in `X86Mapping.c` includes 64-bit registers [arch/X86/X86Mapping.c:590-837]().

| Feature | Description |
|---------|-------------|
| REX Prefixes | 0x40-0x4F prefixes to access extended registers |
| 64-bit Registers | RAX, RBX, RCX, etc. |
| Additional GPRs | R8-R15 |
| RIP-relative Addressing | Addressing relative to instruction pointer |
| 64-bit Operand Size | Support for 64-bit operations |

Sources: [arch/X86/X86DisassemblerDecoder.c:343-349](), [arch/X86/X86Mapping.c:590-837]()

## Usage in Capstone

The X86 architecture is accessed through the Capstone API by specifying the architecture as `CS_ARCH_X86` and the mode as `CS_MODE_16`, `CS_MODE_32`, or `CS_MODE_64`.

The disassembly results include architecture-specific details in the `cs_x86` structure, including:

- Operands (registers, immediates, memory)
- Implicit read/write registers (determined by `X86MappingInsnOp.inc` [arch/X86/X86MappingInsnOp.inc:6-349]() and `X86Mapping.c`'s `X86_get_op_access` [arch/X86/X86Mapping.c:1013-1066]())
- Instruction prefixes
- Accessed EFLAGS (also from `X86MappingInsnOp.inc` [arch/X86/X86MappingInsnOp.inc:6-349]())
- AVX condition code (for vector instructions)

This information enables detailed analysis of X86 instructions beyond just the assembly representation.

Sources: [arch/X86/X86Mapping.c:1013-1066](), [arch/X86/X86Disassembler.c:701-754](), [arch/X86/X86MappingInsnOp.inc:6-349]()

---

# Page: ARM and AArch64 Architectures

# ARM and AArch64 Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCInstrDesc.c](MCInstrDesc.c)
- [MCInstrDesc.h](MCInstrDesc.h)
- [MCRegisterInfo.c](MCRegisterInfo.c)
- [MCRegisterInfo.h](MCRegisterInfo.h)
- [arch/AArch64/AArch64AddressingModes.h](arch/AArch64/AArch64AddressingModes.h)
- [arch/AArch64/AArch64BaseInfo.c](arch/AArch64/AArch64BaseInfo.c)
- [arch/AArch64/AArch64BaseInfo.h](arch/AArch64/AArch64BaseInfo.h)
- [arch/AArch64/AArch64Disassembler.c](arch/AArch64/AArch64Disassembler.c)
- [arch/AArch64/AArch64GenAsmWriter.inc](arch/AArch64/AArch64GenAsmWriter.inc)
- [arch/AArch64/AArch64GenDisassemblerTables.inc](arch/AArch64/AArch64GenDisassemblerTables.inc)
- [arch/AArch64/AArch64GenInstrInfo.inc](arch/AArch64/AArch64GenInstrInfo.inc)
- [arch/AArch64/AArch64GenRegisterInfo.inc](arch/AArch64/AArch64GenRegisterInfo.inc)
- [arch/AArch64/AArch64GenSubtargetInfo.inc](arch/AArch64/AArch64GenSubtargetInfo.inc)
- [arch/AArch64/AArch64InstPrinter.c](arch/AArch64/AArch64InstPrinter.c)
- [arch/AArch64/AArch64InstPrinter.h](arch/AArch64/AArch64InstPrinter.h)
- [arch/AArch64/AArch64Mapping.c](arch/AArch64/AArch64Mapping.c)
- [arch/AArch64/AArch64Mapping.h](arch/AArch64/AArch64Mapping.h)
- [arch/ARM/ARMAddressingModes.h](arch/ARM/ARMAddressingModes.h)
- [arch/ARM/ARMBaseInfo.h](arch/ARM/ARMBaseInfo.h)
- [arch/ARM/ARMDisassembler.c](arch/ARM/ARMDisassembler.c)
- [arch/ARM/ARMGenAsmWriter.inc](arch/ARM/ARMGenAsmWriter.inc)
- [arch/ARM/ARMGenCSMappingInsn.inc](arch/ARM/ARMGenCSMappingInsn.inc)
- [arch/ARM/ARMGenCSMappingInsnName.inc](arch/ARM/ARMGenCSMappingInsnName.inc)
- [arch/ARM/ARMGenCSMappingInsnOp.inc](arch/ARM/ARMGenCSMappingInsnOp.inc)
- [arch/ARM/ARMGenDisassemblerTables.inc](arch/ARM/ARMGenDisassemblerTables.inc)
- [arch/ARM/ARMGenInstrInfo.inc](arch/ARM/ARMGenInstrInfo.inc)
- [arch/ARM/ARMGenRegisterInfo.inc](arch/ARM/ARMGenRegisterInfo.inc)
- [arch/ARM/ARMGenSubtargetInfo.inc](arch/ARM/ARMGenSubtargetInfo.inc)
- [arch/ARM/ARMInstPrinter.c](arch/ARM/ARMInstPrinter.c)
- [arch/ARM/ARMInstPrinter.h](arch/ARM/ARMInstPrinter.h)
- [arch/ARM/ARMMapping.c](arch/ARM/ARMMapping.c)
- [arch/ARM/ARMMapping.h](arch/ARM/ARMMapping.h)
- [arch/HPPA/HPPADisassembler.c](arch/HPPA/HPPADisassembler.c)
- [arch/HPPA/HPPAMapping.c](arch/HPPA/HPPAMapping.c)
- [arch/Mips/MipsDisassembler.c](arch/Mips/MipsDisassembler.c)
- [arch/Mips/MipsMapping.h](arch/Mips/MipsMapping.h)
- [arch/PowerPC/PPCDisassembler.c](arch/PowerPC/PPCDisassembler.c)
- [arch/RISCV/RISCVInstPrinter.h](arch/RISCV/RISCVInstPrinter.h)
- [arch/Sparc/SparcDisassembler.c](arch/Sparc/SparcDisassembler.c)
- [arch/SystemZ/SystemZDisassembler.c](arch/SystemZ/SystemZDisassembler.c)
- [arch/SystemZ/SystemZMapping.h](arch/SystemZ/SystemZMapping.h)
- [arch/X86/X86GenRegisterInfo.inc](arch/X86/X86GenRegisterInfo.inc)
- [arch/XCore/XCoreDisassembler.c](arch/XCore/XCoreDisassembler.c)
- [bindings/python/capstone/aarch64_const.py](bindings/python/capstone/aarch64_const.py)
- [bindings/python/capstone/hppa.py](bindings/python/capstone/hppa.py)
- [bindings/python/tests/test_riscv_sysreg.py](bindings/python/tests/test_riscv_sysreg.py)
- [cstool/cstool_hppa.c](cstool/cstool_hppa.c)
- [include/capstone/aarch64.h](include/capstone/aarch64.h)
- [include/capstone/arm.h](include/capstone/arm.h)
- [include/capstone/arm64.h](include/capstone/arm64.h)
- [include/capstone/systemz_compatibility.h](include/capstone/systemz_compatibility.h)
- [suite/auto-sync/inc_patches/ARM/01_LDM_reg_lists_write_attribute.patch](suite/auto-sync/inc_patches/ARM/01_LDM_reg_lists_write_attribute.patch)
- [suite/auto-sync/inc_patches/ARM/04_tPOP_reg_lists_write_attribute.patch](suite/auto-sync/inc_patches/ARM/04_tPOP_reg_lists_write_attribute.patch)
- [suite/auto-sync/src/autosync/HeaderPatcher.py](suite/auto-sync/src/autosync/HeaderPatcher.py)
- [suite/auto-sync/src/autosync/IncGenerator.py](suite/auto-sync/src/autosync/IncGenerator.py)
- [suite/cstest/include/test_detail_hppa.h](suite/cstest/include/test_detail_hppa.h)
- [suite/cstest/src/test_detail_hppa.c](suite/cstest/src/test_detail_hppa.c)
- [tests/MC/HPPA/alu11.s.yaml](tests/MC/HPPA/alu11.s.yaml)
- [tests/MC/HPPA/arith_imm11.s.yaml](tests/MC/HPPA/arith_imm11.s.yaml)
- [tests/MC/HPPA/assist20.s.yaml](tests/MC/HPPA/assist20.s.yaml)
- [tests/details/arm.yaml](tests/details/arm.yaml)
- [tests/unit/riscv_sysreg.c](tests/unit/riscv_sysreg.c)

</details>



This page documents how Capstone implements support for the ARM (32-bit) and AArch64 (64-bit) architectures. It covers the internal representation, disassembly process, and key components for handling both architectures. For general information about using the API for these architectures, see [Core API](#2).

## Architecture Overview

Capstone supports both the traditional 32-bit ARM instruction set (including ARM, Thumb, and Thumb2 modes) and the 64-bit ARM architecture (AArch64/ARMv8). These architectures have significant differences in instruction encoding, register sets, addressing modes, and other features, requiring separate implementation modules in Capstone.

```mermaid
graph TD
    A["Capstone Engine Core"] --> B["ARM Module"]
    A --> C["AArch64 Module"]
    
    B --> D["ARM Disassembler (ARMDisassembler.c)"]
    B --> E["ARM Instruction Printer (ARMInstPrinter.c)"]
    B --> F["ARM Mapping (ARMMapping.c)"]
    
    C --> G["AArch64 Disassembler (AArch64Disassembler.c)"]
    C --> H["AArch64 Instruction Printer (AArch64InstPrinter.c)"]
    C --> I["AArch64 Mapping (AArch64Mapping.c)"]
    
    D --> J["ARM Instruction Details (cs_arm)"]
    G --> K["AArch64 Instruction Details (cs_aarch64)"]
```

### Key Architectural Differences

| Feature | ARM (32-bit) | AArch64 (64-bit) |
|---------|-------------|-----------------|
| Instruction Sets | ARM, Thumb, Thumb2 | A64 |
| General Registers | 16 registers (r0-r15) | 31 registers (x0-x30) + xzr/sp |
| Register Width | 32-bit | 64-bit (x-registers), 32-bit (w-registers) |
| PC Access | r15 is PC | PC not directly accessible as register |
| Condition Codes | Most instructions can be conditionally executed | Limited to conditional branches and select instructions |
| Addressing Modes | Complex with many variants | Simplified, more regular |
| Vector/SIMD | NEON, VFP | Advanced SIMD (improved NEON), SVE, SME |

Sources: [include/capstone/arm.h:23-81](), [arch/ARM/ARMMapping.c:42-62](), [arch/AArch64/AArch64Mapping.c:159-167]()

## Disassembly Process

The disassembly process is similar for both architectures but with architecture-specific details at each stage. Here's how an instruction gets processed from machine code to human-readable assembly:

```mermaid
flowchart TD
    A["Raw Machine Code"] --> B["Decode Using Disassembler Tables (ARMGenInstrInfo.inc, AArch64GenInstrInfo.inc)"]
    B --> C["Create MCInst Structure"]
    C --> D["Extract Operands"]
    D --> E["Fill Architecture-Specific Details"]
    E --> F["Apply Instruction Printer (ARMInstPrinter.c, AArch64InstPrinter.c)"]
    F --> G["Generate Assembly Text"]
    
    subgraph "Detail Extraction"
        H["Register Information (MCRegisterInfo.c)"]
        I["Operand Types"]
        J["Addressing Modes (ARMAddressingModes.h, AArch64AddressingModes.h)"]
        K["Condition Codes (ARM only)"]
        L["Vector Information"]
    end
    
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
```

Sources: [arch/ARM/ARMMapping.c:666-681](), [arch/AArch64/AArch64Mapping.c:98-105](), [arch/ARM/ARMGenInstrInfo.inc](), [arch/AArch64/AArch64GenInstrInfo.inc](), [MCRegisterInfo.c](), [arch/ARM/ARMAddressingModes.h](), [arch/AArch64/AArch64AddressingModes.h]()

## Instruction Representation

Both architectures use the `MCInst` structure to represent instructions internally, but with architecture-specific details contained in their respective detail structures (`cs_arm` and `cs_aarch64`).

### ARM Instruction Details

The `cs_arm` structure contains ARM-specific information:

```c
typedef struct cs_arm {
    bool usermode;                  // User-mode registers being used
    int vector_size;                // Size of vector data
    arm_vectordata_type vector_data;// Vector data type
    arm_cpsmode_type cps_mode;      // CPS mode
    arm_cpsflag_type cps_flag;      // CPS flag
    arm_cc cc;                      // Condition code
    bool update_flags;              // Does instruction update flags
    bool writeback;                 // Memory addressing with writeback
    bool mem_barrier;               // Memory barrier instruction
    arm_op_count op_count;          // Number of operands
    cs_arm_op operands[36];         // Operands
    bool post_index;                // Post-indexed addressing
} cs_arm;
```

Sources: [include/capstone/arm.h:865-928]()

### AArch64 Instruction Details

The `cs_aarch64` structure has details specific to 64-bit ARM:

```c
typedef struct cs_aarch64 {
    aarch64_cc cc;                  // Condition code
    bool update_flags;              // Does instruction update flags
    bool writeback;                 // Memory addressing with writeback
    bool post_index;                // Post-indexed addressing
    arm_op_count op_count;          // Number of operands
    cs_aarch64_op operands[8];      // Operands
} cs_aarch64;
```

Sources: [include/capstone/aarch64.h:1000-1050]()

## Operand Handling

Both architectures have complex operand handling with significant differences in implementation.

### Operand Types

ARM and AArch64 share similar operand types, but with architecture-specific details:

| Type | Description | ARM | AArch64 |
|------|-------------|-----|---------|
| REG | Register operand | r0-r15, NEON/VFP | x0-x30, w0-w30, v0-v31 |
| IMM | Immediate value | ✓ | ✓ |
| MEM | Memory operand | Complex addressing modes | Simplified modes |
| PRED | Predicate operand | Condition codes | SVE predicate registers |
| SYSREG | System register | CPSR, SPSR, etc. | System registers |
| FP | Floating-point value | ✓ | ✓ |
| SME | SME matrix operand | N/A | `AARCH64_OP_SME` [arch/AArch64/AArch64Mapping.c:114-124]() |

### ARM Addressing Modes

ARM has numerous addressing modes with complex variants. The `ARMAddressingModes.h` file defines various shift operations and addressing mode types. For example, `ARM_AM_ShiftOpc` defines shift types like `lsl`, `lsr`, `asr`, `ror`, `rrx` [arch/ARM/ARMAddressingModes.h:23-30](). The `printRegImmShift` function [arch/ARM/ARMInstPrinter.c:75-94]() is responsible for printing register-immediate shifts.

1. **Register direct**: `r0`
2. **Immediate offset**: `[r0, #8]`
3. **Register offset**: `[r0, r1]`
4. **Scaled register offset**: `[r0, r1, LSL #2]`
5. **Pre-indexed**: `[r0, #8]!`
6. **Post-indexed**: `[r0], #8`

Functions like `printAddrMode2Operand` [arch/ARM/ARMInstPrinter.c:257-333]() and `printAddrMode3Operand` [arch/ARM/ARMInstPrinter.c:335-380]() handle the printing of these complex addressing modes.

### AArch64 Addressing Modes

AArch64 simplified the addressing modes. The `AArch64AddressingModes.h` file defines various addressing mode types and shift operations.

1. **Base register**: `[x0]`
2. **Base plus offset**: `[x0, #16]`
3. **Pre-indexed**: `[x0, #16]!`
4. **Post-indexed**: `[x0], #16`
5. **Base plus scaled register**: `[x0, x1, LSL #3]`

Functions like `printAddrModeImm12` [arch/AArch64/AArch64InstPrinter.c:1075-1147]() and `printAddrModeIndexed` [arch/AArch64/AArch64InstPrinter.c:1149-1200]() are used to print these addressing modes.

Sources: [arch/ARM/ARMInstPrinter.c:257-333](), [arch/AArch64/AArch64InstPrinter.c:1075-1147](), [arch/ARM/ARMAddressingModes.h:23-30](), [arch/AArch64/AArch64AddressingModes.h]()

## Instruction Printing

The instruction printing process converts the internal representation (`MCInst`) to human-readable assembly text. Each architecture has its own printer component that handles architecture-specific syntax.

### ARM Instruction Printer

The ARM instruction printer (`ARMInstPrinter.c`) handles:

1. Printing the basic instruction mnemonic using `getMnemonic` [arch/ARM/ARMGenAsmWriter.inc:19-20]().
2. Handling predicated execution (condition codes) via `printPredicateOperand` [arch/ARM/ARMInstPrinter.c:97-107]().
3. Processing complex addressing modes using functions like `printAddrMode2Operand` [arch/ARM/ARMInstPrinter.c:257-333]() and `printAddrMode3Operand` [arch/ARM/ARMInstPrinter.c:335-380]().
4. Supporting different register naming conventions through `getRegisterName` [arch/ARM/ARMInstPrinter.c:59]().
5. Handling special instructions like NEON/VFP.
6. Alias handling is managed by `map_set_alias_id` [arch/ARM/ARMMapping.c:666]() and `printCustomAliasOperand` [arch/ARM/ARMInstPrinter.c:55-58]().

```mermaid
graph TD
    A["ARM_printer (ARMInstPrinter.c)"] --> B["ARM_LLVM_printInstruction"]
    B --> C["getMnemonic (ARMGenAsmWriter.inc)"]
    B --> D["printOperand Functions"]
    A --> E["map_set_alias_id (ARMMapping.c)"]
    A --> F["ARM_add_not_defined_ops (ARMMapping.c)"]
    A --> G["ARM_post_index_detection (ARMMapping.c)"]
    A --> H["ARM_add_cs_groups (ARMMapping.c)"]
    
    D --> I["printRegisterList (ARMInstPrinter.c)"]
    D --> J["printAddrMode2Operand (ARMInstPrinter.c)"]
    D --> K["printAddrMode3Operand (ARMInstPrinter.c)"]
    D --> L["printThumbAddrModeRROperand (ARMInstPrinter.c)"]
    D --> M["printCustomAliasOperand (ARMInstPrinter.c)"]
```

Sources: [arch/ARM/ARMInstPrinter.c:666-680](), [arch/ARM/ARMInstPrinter.c:97-107](), [arch/ARM/ARMInstPrinter.c:257-333](), [arch/ARM/ARMInstPrinter.c:335-380](), [arch/ARM/ARMInstPrinter.c:59](), [arch/ARM/ARMMapping.c:666](), [arch/ARM/ARMInstPrinter.c:55-58](), [arch/ARM/ARMGenAsmWriter.inc:19-20]()

### AArch64 Instruction Printer

The AArch64 instruction printer (`AArch64InstPrinter.c`) processes:

1. Base instruction mnemonics using `getMnemonic` [arch/AArch64/AArch64GenAsmWriter.inc:19-20]().
2. Special alias forms of instructions, such as `sxtb`, `sxth`, `sxtw` for `SBFM/UBFM` instructions [arch/AArch64/AArch64InstPrinter.c:134-223](). The `printInst` function [arch/AArch64/AArch64InstPrinter.c:98-603]() handles alias detection and printing.
3. Vector register arrangements and VAS specifiers. The `AArch64_add_vas` function [arch/AArch64/AArch64Mapping.c:176-258]() adds vector arrangement specifiers to operands.
4. System register access.
5. Addressing mode variants using functions like `printAddrModeImm12` [arch/AArch64/AArch64InstPrinter.c:1075-1147]().
6. SME/SVE extensions are handled by specific print functions like `printMatrixTile` [arch/AArch64/AArch64InstPrinter.c:1700-1710]() and `printVectorList` [arch/AArch64/AArch64InstPrinter.c:1712-1722]().

```mermaid
graph TD
    A["AArch64_printer (AArch64InstPrinter.c)"] --> B["AArch64_LLVM_printInstruction"]
    B --> C["getMnemonic (AArch64GenAsmWriter.inc)"]
    B --> D["printOperand Functions"]
    A --> E["printInst (AArch64InstPrinter.c)"]
    E --> F["printSysAlias (AArch64InstPrinter.c)"]
    E --> G["printSyspAlias (AArch64InstPrinter.c)"]
    E --> H["printRangePrefetchAlias (AArch64InstPrinter.c)"]
    A --> I["AArch64_add_vas (AArch64Mapping.c)"]
    
    D --> J["printAddrModeImm12 (AArch64InstPrinter.c)"]
    D --> K["printAddrModeIndexed (AArch64InstPrinter.c)"]
    D --> L["printMatrixTile (AArch64InstPrinter.c)"]
    D --> M["printVectorList (AArch64InstPrinter.c)"]
```

Sources: [arch/AArch64/AArch64InstPrinter.c:98-603](), [arch/AArch64/AArch64GenAsmWriter.inc:19-20](), [arch/AArch64/AArch64InstPrinter.c:134-223](), [arch/AArch64/AArch64Mapping.c:176-258](), [arch/AArch64/AArch64InstPrinter.c:1075-1147](), [arch/AArch64/AArch64InstPrinter.c:1700-1710](), [arch/AArch64/AArch64InstPrinter.c:1712-1722]()

## Register Handling

Both architectures have specialized register handling with support for register aliases and special register types.

### ARM Registers

ARM registers include:

1. General purpose registers (r0-r15).
2. Special names for specific registers, which are handled by `get_custom_reg_alias` [arch/ARM/ARMMapping.c:37-55]() and `patch_cs_reg_alias` [arch/ARM/ARMMapping.c:97-152]():
   - `r9` → `sb`
   - `r10` → `sl`
   - `r11` → `fp`
   - `r12` → `ip`
   - `r13` → `sp` (Stack Pointer)
   - `r14` → `lr` (Link Register)
   - `r15` → `pc` (Program Counter)
3. NEON/VFP registers (d0-d31, q0-q15).
4. System registers (CPSR, SPSR, etc.), looked up by `ARMSysReg_lookupMClassSysRegByEncoding` [arch/ARM/ARMMapping.c:70-72]().
5. Banked registers, looked up by `ARMBankedReg_lookupBankedRegByEncoding` [arch/ARM/ARMMapping.c:73-75]().

```c
static const char *get_custom_reg_alias(unsigned reg)
{
    switch (reg) {
    case ARM_REG_R9:  return "sb";
    case ARM_REG_R10: return "sl";
    case ARM_REG_R11: return "fp";
    case ARM_REG_R12: return "ip";
    case ARM_REG_R13: return "sp";
    case ARM_REG_R14: return "lr";
    case ARM_REG_R15: return "pc";
    }
    return NULL;
}
```

Sources: [arch/ARM/ARMMapping.c:44-62](), [arch/ARM/ARMMapping.c:37-55](), [arch/ARM/ARMMapping.c:97-152](), [arch/ARM/ARMMapping.c:70-72](), [arch/ARM/ARMMapping.c:73-75]()

### AArch64 Registers

AArch64 registers include:

1. 64-bit general purpose registers (x0-x30).
2. 32-bit variants of GP registers (w0-w30).
3. Zero register (xzr/wzr).
4. Stack pointer (sp).
5. Vector/SIMD registers (v0-v31).
6. Predicate registers (p0-p15) for SVE.
7. Special names for `x29` and `x30` handled by `get_custom_reg_alias` [arch/AArch64/AArch64Mapping.c:162-168]().
8. SME registers like `ZA` and `ZAB0` are mapped to vector layouts by `sme_reg_to_vas` [arch/AArch64/AArch64Mapping.c:53-96]().

```c
static const char *get_custom_reg_alias(unsigned reg)
{
    switch (reg) {
    case AARCH64_REG_X29: return "fp";
    case AARCH64_REG_X30: return "lr";
    }
    return NULL;
}
```

Sources: [arch/AArch64/AArch64Mapping.c:159-168](), [arch/AArch64/AArch64Mapping.c:162-168](), [arch/AArch64/AArch64Mapping.c:53-96]()

## Condition Codes and Predication

A significant difference between ARM and AArch64 is in how they handle conditional execution.

### ARM Condition Codes

In ARM, most instructions can be conditionally executed based on condition codes. These are defined in `ARMCC_CondCodes` [include/capstone/arm.h:23-44](). The `ARMCondCodeToString` function [include/capstone/arm.h:176-211]() converts these codes to their string representations.

```c
typedef enum CondCodes {
  ARMCC_EQ, // Equal
  ARMCC_NE, // Not equal
  ARMCC_HS, // Carry set
  ARMCC_LO, // Carry clear
  // ... more conditions
  ARMCC_AL, // Always (unconditional)
} ARMCC_CondCodes;
```

Sources: [include/capstone/arm.h:23-81](), [include/capstone/arm.h:23-44](), [include/capstone/arm.h:176-211]()

### AArch64 Conditional Execution

AArch64 limits conditional execution to:
1. Conditional branches.
2. Conditional select instructions.
3. Conditional compare instructions.

The condition codes are defined in `AArch64CC_CondCode` [include/capstone/aarch64.h:78-94](). The `ARM64CC_getCondCodeName` function [include/capstone/arm64.h:103-140]() provides string names for these codes.

Sources: [include/capstone/aarch64.h:78-94](), [include/capstone/arm64.h:103-140]()

## Extensions and Special Features

Both architectures support various extensions and special features that Capstone handles.

### ARM Extensions

1. **NEON**: Advanced SIMD extension for ARM.
2. **VFP**: Vector Floating Point extension.
3. **Security Extensions**: TrustZone, etc.
4. **DSP Extensions**: For digital signal processing.
5. **Thumb and Thumb2**: Compressed instruction sets. The `ARM_getFeatureBits` function [arch/ARM/ARMDisassembler.c:60-63]() checks for `ARM_ModeThumb` to determine instruction size.

### AArch64 Extensions

1. **Advanced SIMD**: Enhanced NEON for AArch64.
2. **SVE/SVE2**: Scalable Vector Extension. SVE predicate registers are handled by `DecodePPRRegisterClass` [arch/AArch64/AArch64Disassembler.c:164-167]() and related functions.
3. **SME**: Scalable Matrix Extension. SME matrix operands are set up by `setup_sme_operand` [arch/AArch64/AArch64Mapping.c:109-124]().
4. **MTE**: Memory Tagging Extension.
5. **TM**: Transactional Memory Extension.
6. **RME**: Realm Management Extension.

Sources: [arch/ARM/ARMGenSubtargetInfo.inc](), [arch/ARM/ARMDisassembler.c:60-63](), [arch/AArch64/AArch64Disassembler.c:164-167](), [arch/AArch64/AArch64Mapping.c:109-124]()

## Implementation-Specific Details

### ARM-Specific Details

The ARM implementation has to handle several complexities:

1.  **Mode switching**: Between ARM and Thumb modes. This affects instruction size and PC offset calculations, as seen in `printOperandAddr` [arch/ARM/ARMInstPrinter.c:169-170]().
2.  **IT blocks**: Thumb2 "If-Then" blocks for conditional execution. `ARM_PredBlockMask` [include/capstone/arm.h:128-145]() defines the masks for these blocks.
3.  **Shifted operands**: Complex shift operations on registers. `translateShiftImm` [arch/ARM/ARMInstPrinter.c:64-71]() converts shift immediates.
4.  **Banked registers**: Different register sets for different processor modes. `ARMBankedReg_lookupBankedRegByEncoding` [arch/ARM/ARMMapping.c:73-75]() is used for this.
5.  **Instruction groups**: `ARM_add_cs_groups` [arch/ARM/ARMMapping.c:191-216]() adds groups like `ARM_GRP_RET` for `POP` instructions that update PC, and `ARM_GRP_JUMP` for direct PC writes.

### AArch64-Specific Details

AArch64 implementation focuses on:

1.  **System registers**: Complex naming and encoding. `AArch64GenSystemOperands.inc` [arch/AArch64/AArch64InstPrinter.c:46]() is included for system operand definitions.
2.  **Vector arrangements**: Different element sizes and arrangements. `AArch64_add_vas` [arch/AArch64/AArch64Mapping.c:176-258]() handles the parsing and addition of vector arrangement specifiers (VAS).
3.  **Instruction aliases**: Many instructions have preferred alias forms, handled by `printInst` [arch/AArch64/AArch64InstPrinter.c:98-603]() and the `AArch64GenCSAliasMnemMap.inc` [arch/AArch64/AArch64Mapping.c:140]() file.
4.  **SVE operations**: Scalable vector extension features, including predicate registers and vector length specific operations. `setup_pred_operand` [arch/AArch64/AArch64Mapping.c:126-132]() sets up predicate operands.
5.  **SME operations**: Scalable Matrix Extension features, including matrix tile registers. `setup_sme_operand` [arch/AArch64/AArch64Mapping.c:109-124]() sets up SME operands.

Sources: [arch/ARM/ARMMapping.c:294-432](), [arch/AArch64/AArch64Mapping.c:391-601](), [arch/ARM/ARMInstPrinter.c:169-170](), [include/capstone/arm.h:128-145](), [arch/ARM/ARMInstPrinter.c:64-71](), [arch/ARM/ARMMapping.c:73-75](), [arch/ARM/ARMMapping.c:191-216](), [arch/AArch64/AArch64InstPrinter.c:46](), [arch/AArch64/AArch64Mapping.c:176-258](), [arch/AArch64/AArch64InstPrinter.c:98-603](), [arch/AArch64/AArch64Mapping.c:140](), [arch/AArch64/AArch64Mapping.c:126-132](), [arch/AArch64/AArch64Mapping.c:109-124]()

## Mapping Layer

The mapping layer (`ARMMapping.c` and `AArch64Mapping.c`) is crucial for bridging the gap between LLVM's internal representation and Capstone's public API. It handles:

1.  **Instruction ID mapping**: Translating LLVM instruction IDs to Capstone's `ARM_INS_` or `AARCH64_INS_` enums. This is done via `arm_insns` [arch/ARM/ARMMapping.c:85]() and `aarch64_insns` [arch/AArch64/AArch64Mapping.c:135](), which include generated mapping tables (`ARMGenCSMappingInsn.inc`, `AArch64GenCSMappingInsn.inc`).
2.  **Register information**: Providing register names and details. `ARM_reg_name` [arch/ARM/ARMMapping.c:57-83]() and `getRegName` [arch/AArch64/AArch64InstPrinter.c:93-96]() are key functions.
3.  **Instruction groups**: Assigning instructions to logical groups (e.g., `ARM_GRP_CALL`, `ARM_GRP_JUMP`). `ARM_add_cs_groups` [arch/ARM/ARMMapping.c:191-216]() and `AArch64_add_cs_groups` [arch/AArch64/AArch64Mapping.c:391-601]() perform this.
4.  **Alias mnemonics**: Mapping internal LLVM mnemonics to common assembly aliases. This is done using `insn_alias_mnem_map` [arch/ARM/ARMMapping.c:25-34]() and [arch/AArch64/AArch64Mapping.c:139-160]().
5.  **Detail mode population**: Filling the `cs_arm` and `cs_aarch64` detail structures with operand information, access types, and other metadata. Functions like `ARM_add_cs_detail_0` [arch/ARM/ARMInstPrinter.c:99]() and `AArch64_add_cs_detail_0` [arch/AArch64/AArch64InstPrinter.c:605]() are used extensively.

```mermaid
graph TD
    A["LLVM MCInst"] --> B["Mapping Layer (ARMMapping.c / AArch64Mapping.c)"]
    B --> C["Instruction ID Mapping (ARMGenCSMappingInsn.inc / AArch64GenCSMappingInsn.inc)"]
    B --> D["Register Name Resolution (ARM_reg_name / getRegName)"]
    B --> E["Instruction Group Assignment (ARM_add_cs_groups / AArch64_add_cs_groups)"]
    B --> F["Alias Mnemonic Handling (insn_alias_mnem_map)"]
    B --> G["Detail Mode Population (ARM_add_cs_detail_X / AArch64_add_cs_detail_X)"]
    G --> H["cs_arm / cs_aarch64 (Detail Structures)"]
    B --> I["Capstone cs_insn"]
```

Sources: [arch/ARM/ARMMapping.c:85](), [arch/AArch64/AArch64Mapping.c:135](), [arch/ARM/ARMGenCSMappingInsn.inc](), [arch/AArch64/AArch64GenCSMappingInsn.inc](), [arch/ARM/ARMMapping.c:57-83](), [arch/AArch64/AArch64InstPrinter.c:93-96](), [arch/ARM/ARMMapping.c:191-216](), [arch/AArch64/AArch64Mapping.c:391-601](), [arch/ARM/ARMMapping.c:25-34](), [arch/AArch64/AArch64Mapping.c:139-160](), [arch/ARM/ARMInstPrinter.c:99](), [arch/AArch64/AArch64InstPrinter.c:605]()

## Conclusion

The Capstone engine's support for ARM and AArch64 architectures is comprehensive, handling the significant differences between these architectures while providing a unified API for users. The implementation carefully accounts for the unique features of each architecture including register sets, addressing modes, instruction encodings, and special extensions.

Sources: [arch/ARM/ARMInstPrinter.c](), [arch/AArch64/AArch64InstPrinter.c](), [arch/ARM/ARMMapping.c](), [arch/AArch64/AArch64Mapping.c]()

---

# Page: MIPS Architecture

# MIPS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/AArch64/AArch64Disassembler.c](arch/AArch64/AArch64Disassembler.c)
- [arch/ARM/ARMDisassembler.c](arch/ARM/ARMDisassembler.c)
- [arch/Mips/MipsDisassembler.c](arch/Mips/MipsDisassembler.c)
- [arch/Mips/MipsGenAsmWriter.inc](arch/Mips/MipsGenAsmWriter.inc)
- [arch/Mips/MipsGenDisassemblerTables.inc](arch/Mips/MipsGenDisassemblerTables.inc)
- [arch/Mips/MipsGenInstrInfo.inc](arch/Mips/MipsGenInstrInfo.inc)
- [arch/Mips/MipsGenRegisterInfo.inc](arch/Mips/MipsGenRegisterInfo.inc)
- [arch/Mips/MipsGenSubtargetInfo.inc](arch/Mips/MipsGenSubtargetInfo.inc)
- [arch/Mips/MipsInstPrinter.c](arch/Mips/MipsInstPrinter.c)
- [arch/Mips/MipsMapping.c](arch/Mips/MipsMapping.c)
- [arch/PowerPC/PPCDisassembler.c](arch/PowerPC/PPCDisassembler.c)
- [arch/Sparc/SparcDisassembler.c](arch/Sparc/SparcDisassembler.c)
- [arch/Sparc/SparcGenRegisterInfo.inc](arch/Sparc/SparcGenRegisterInfo.inc)
- [arch/Sparc/SparcMapping.c](arch/Sparc/SparcMapping.c)
- [arch/Sparc/SparcMapping.h](arch/Sparc/SparcMapping.h)
- [arch/SystemZ/SystemZDisassembler.c](arch/SystemZ/SystemZDisassembler.c)
- [arch/SystemZ/SystemZGenRegisterInfo.inc](arch/SystemZ/SystemZGenRegisterInfo.inc)
- [arch/SystemZ/SystemZMapping.c](arch/SystemZ/SystemZMapping.c)
- [arch/TMS320C64x/TMS320C64xGenRegisterInfo.inc](arch/TMS320C64x/TMS320C64xGenRegisterInfo.inc)
- [arch/XCore/XCoreDisassembler.c](arch/XCore/XCoreDisassembler.c)
- [arch/XCore/XCoreMapping.c](arch/XCore/XCoreMapping.c)
- [arch/XCore/XCoreMapping.h](arch/XCore/XCoreMapping.h)
- [include/capstone/mips.h](include/capstone/mips.h)
- [include/capstone/xtensa.h](include/capstone/xtensa.h)
- [suite/cstest/include/test_detail_mips.h](suite/cstest/include/test_detail_mips.h)
- [suite/cstest/src/test_detail_mips.c](suite/cstest/src/test_detail_mips.c)
- [tests/details/mips.yaml](tests/details/mips.yaml)

</details>



This document provides a comprehensive overview of the MIPS architecture support in the Capstone Disassembly Engine. It covers the implementation details, supported MIPS variants, instruction handling, and the integration with the Capstone framework.

## 1. Overview of MIPS Support

Capstone provides robust support for disassembling MIPS instructions across multiple MIPS architecture variants. The MIPS architecture module in Capstone is designed to handle the complexities of various MIPS instruction sets while providing a consistent API interface.

### System Architecture and Code Entities
The following diagram bridges the natural language concepts of the MIPS module to the specific code entities implemented in the `arch/Mips` directory.

Title: MIPS Module Code Structure
```mermaid
graph TD
    subgraph "Capstone Core"
        CORE["cs_struct"]
    end

    subgraph "MIPS Architecture Module"
        DIS["MipsDisassembler.c"]
        PRN["MipsInstPrinter.c"]
        MAP["MipsMapping.c"]
        GEN["MipsGen*.inc"]
    end

    CORE -->|"Mips_getInstruction"| DIS
    CORE -->|"Mips_printer"| PRN
    DIS -->|"Mips_set_instr_map_data"| MAP
    PRN -->|"Mips_LLVM_printInst"| PRN
    
    DIS -.->|"Auto-generated tables"| GEN
    PRN -.->|"Mnemonic tables"| GEN
    MAP -.->|"Mapping tables"| GEN
```

Sources: [arch/Mips/MipsDisassembler.c:1-40](), [arch/Mips/MipsMapping.c:1-20](), [arch/Mips/MipsInstPrinter.c:1-40]()

## 2. Supported MIPS Variants

Capstone supports a wide range of MIPS instruction set architectures, allowing users to disassemble MIPS code from various generations of MIPS processors.

### 2.1 MIPS ISA Versions

The following table shows the supported MIPS ISA versions and their corresponding Capstone mode flags:

| MIPS ISA | Capstone Mode | Description |
|----------|---------------|-------------|
| MIPS1    | `CS_MODE_MIPS1` | Original MIPS architecture |
| MIPS2    | `CS_MODE_MIPS2` | MIPS II with enhanced FPU |
| MIPS3    | `CS_MODE_MIPS3` | MIPS III with 64-bit support |
| MIPS32   | `CS_MODE_MIPS32` | 32-bit MIPS architecture |
| MIPS64   | `CS_MODE_MIPS64` | 64-bit MIPS architecture |
| microMIPS | `CS_MODE_MICRO` | Compressed instruction set |
| nanoMIPS | `CS_MODE_NANOMIPS` | Reduced and compressed instruction set |
| MIPS16   | `CS_MODE_MIPS16` | 16-bit MIPS instruction set |

Sources: [arch/Mips/MipsDisassembler.c:54-182](), [include/capstone/mips.h:583-632]()

### 2.2 Feature Detection Logic

The MIPS module uses feature bits to determine which instructions can be disassembled based on the selected CPU mode. This is implemented in the `Mips_getFeatureBits` function, which maps `CS_MODE_*` flags to internal LLVM feature bits.

Title: MIPS Feature Bit Mapping Logic
```mermaid
flowchart TD
    MODE["cs_struct->mode"] --> FUNC["Mips_getFeatureBits(mode, feature)"]
    FUNC --> SWITCH{"switch(feature)"}
    
    SWITCH -->|"Mips_FeatureGP64Bit"| GP64["Check CS_MODE_MIPS3 | CS_MODE_MIPS64 | ..."]
    SWITCH -->|"Mips_FeatureMips16"| M16["Check CS_MODE_MIPS16"]
    SWITCH -->|"Mips_FeatureMicroMips"| MICRO["Check CS_MODE_MICRO"]
    SWITCH -->|"Mips_FeatureNanoMips"| NANO["Check CS_MODE_NANOMIPS"]
    
    GP64 --> RET["Return bool"]
    M16 --> RET
    MICRO --> RET
    NANO --> RET
```

Sources: [arch/Mips/MipsDisassembler.c:54-182]()

## 3. MIPS Disassembly Process

The disassembly of MIPS instructions follows a structured process from raw binary data to human-readable assembly language.

### 3.1 Disassembly Workflow

The entry point for MIPS disassembly is `Mips_getInstruction`, which orchestrates the decoding and mapping phases.

1.  **Initialization**: `Mips_init_cs_detail` clears the instruction detail structure [arch/Mips/MipsMapping.c:230-241]().
2.  **Decoding**: `Mips_LLVM_getInstruction` is called to populate the `MCInst` structure using auto-generated decoder tables like `DecoderTable16` [arch/Mips/MipsGenDisassemblerTables.inc:35]() or `DecoderTable32`.
3.  **Mapping**: `Mips_set_instr_map_data` fills in Capstone-specific metadata (groups, implicit registers) [arch/Mips/MipsMapping.c:172-189]().

Sources: [arch/Mips/MipsMapping.c:191-210](), [arch/Mips/MipsGenDisassemblerTables.inc:35-55]()

## 4. MIPS Register Mapping and Operands

MIPS has a diverse set of registers across different instruction set variants. Capstone provides a comprehensive mapping of these registers via `MipsGenRegisterInfo.inc`.

### 4.1 Register Categories
Registers are defined in `include/capstone/mips.h` and mapped in `arch/Mips/MipsMapping.c`.

*   **GPRs**: General purpose registers (e.g., `MIPS_REG_ZERO`, `MIPS_REG_V0`, `MIPS_REG_SP`) [include/capstone/mips.h:31-62]().
*   **FPRs**: Floating-point registers (e.g., `MIPS_REG_F0` to `MIPS_REG_F31`) [include/capstone/mips.h:188-219]().
*   **Special**: `PC`, `HI`, `LO`, and MSA vector registers [include/capstone/mips.h:48-56]().

Sources: [include/capstone/mips.h:31-284](), [arch/Mips/MipsMapping.c:28-43]()

## 5. MIPS Instruction Printing

The MIPS instruction printer converts the `MCInst` representation to assembly syntax.

### 5.1 Patching and Details
MIPS disassembly often requires "patching" to ensure the `cs_detail` structure accurately reflects the assembly string, especially for legacy or compressed ISAs.

*   **Division Patching**: For MIPS r2-r5, instructions like `ddiv` are patched to include `$zero` as a write destination in the detail structure if not explicitly present in the `MCInst` [arch/Mips/MipsInstPrinter.c:160-176]().
*   **MIPS16/microMIPS Patching**: Instructions like `AddiuSpImm16` are patched to explicitly show the `SP` register in the operands list [arch/Mips/MipsInstPrinter.c:205-217]().

Sources: [arch/Mips/MipsInstPrinter.c:151-231]()

### 5.2 Syntax Options
The printer respects syntax options such as `CS_OPT_SYNTAX_NO_DOLLAR`. If set, the printer removes the `$` prefix from register names [arch/Mips/MipsInstPrinter.c:131-140]().

Sources: [arch/Mips/MipsInstPrinter.c:115-123](), [arch/Mips/MipsInstPrinter.c:131-140]()

## 6. Mapping Layer

The mapping layer bridges LLVM-style `MCInst` opcodes to Capstone `MIPS_INS_*` IDs and provides semantic information.

### 6.1 Instruction Metadata
`Mips_set_instr_map_data` performs the following:
*   Maps the LLVM opcode to a Capstone ID using `mips_insns` table [arch/Mips/MipsMapping.c:185]().
*   Identifies implicit reads/writes [arch/Mips/MipsMapping.c:186-187]().
*   Assigns instruction groups (e.g., `MIPS_GRP_JUMP`, `MIPS_GRP_BRANCH_RELATIVE`) [arch/Mips/MipsMapping.c:188]().

### 6.2 Register Access
The `Mips_reg_access` function determines which registers are read or written by an instruction, combining implicit registers from the mapping table with explicit register operands found in the `cs_mips` detail structure [arch/Mips/MipsMapping.c:116-170]().

Sources: [arch/Mips/MipsMapping.c:116-189](), [arch/Mips/MipsMapping.c:50-110]()

## 7. Memory and Operand Detail
For MIPS, memory operands typically consist of a base register and a displacement (offset). This is captured in the `mips_op_mem` structure [include/capstone/mips.h:633-636]().

The mapping of memory operands is handled in functions like `Mips_set_detail_op_mem_reg` and `Mips_set_detail_op_mem_disp` [arch/Mips/MipsMapping.c:247-259]().

Sources: [arch/Mips/MipsMapping.c:247-259](), [include/capstone/mips.h:633-659]()

---

# Page: PowerPC Architecture

# PowerPC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/AArch64/AArch64Disassembler.c](arch/AArch64/AArch64Disassembler.c)
- [arch/ARM/ARMDisassembler.c](arch/ARM/ARMDisassembler.c)
- [arch/Mips/MipsDisassembler.c](arch/Mips/MipsDisassembler.c)
- [arch/PowerPC/PPCDisassembler.c](arch/PowerPC/PPCDisassembler.c)
- [arch/PowerPC/PPCGenAsmWriter.inc](arch/PowerPC/PPCGenAsmWriter.inc)
- [arch/PowerPC/PPCGenCSMappingInsn.inc](arch/PowerPC/PPCGenCSMappingInsn.inc)
- [arch/PowerPC/PPCGenCSMappingInsnName.inc](arch/PowerPC/PPCGenCSMappingInsnName.inc)
- [arch/PowerPC/PPCGenCSMappingInsnOp.inc](arch/PowerPC/PPCGenCSMappingInsnOp.inc)
- [arch/PowerPC/PPCGenCSOpGroup.inc](arch/PowerPC/PPCGenCSOpGroup.inc)
- [arch/PowerPC/PPCGenDisassemblerTables.inc](arch/PowerPC/PPCGenDisassemblerTables.inc)
- [arch/PowerPC/PPCGenInstrInfo.inc](arch/PowerPC/PPCGenInstrInfo.inc)
- [arch/PowerPC/PPCGenRegisterInfo.inc](arch/PowerPC/PPCGenRegisterInfo.inc)
- [arch/PowerPC/PPCGenSubtargetInfo.inc](arch/PowerPC/PPCGenSubtargetInfo.inc)
- [arch/PowerPC/PPCInstPrinter.c](arch/PowerPC/PPCInstPrinter.c)
- [arch/PowerPC/PPCMapping.c](arch/PowerPC/PPCMapping.c)
- [arch/PowerPC/PPCMapping.h](arch/PowerPC/PPCMapping.h)
- [arch/PowerPC/PPCPredicates.h](arch/PowerPC/PPCPredicates.h)
- [arch/Sparc/SparcDisassembler.c](arch/Sparc/SparcDisassembler.c)
- [arch/SystemZ/SystemZDisassembler.c](arch/SystemZ/SystemZDisassembler.c)
- [arch/XCore/XCoreDisassembler.c](arch/XCore/XCoreDisassembler.c)
- [bindings/java/capstone/Ppc_const.java](bindings/java/capstone/Ppc_const.java)
- [bindings/java/capstone/Sysz_const.java](bindings/java/capstone/Sysz_const.java)
- [bindings/ocaml/ppc_const.ml](bindings/ocaml/ppc_const.ml)
- [bindings/ocaml/sysz_const.ml](bindings/ocaml/sysz_const.ml)
- [bindings/python/capstone/ppc_const.py](bindings/python/capstone/ppc_const.py)
- [bindings/python/capstone/sysz_const.py](bindings/python/capstone/sysz_const.py)
- [tests/details/ppc.yaml](tests/details/ppc.yaml)

</details>



This page documents the PowerPC architecture support in the Capstone Disassembly Engine. It explains how Capstone handles PowerPC instructions, the architecture-specific features, and how the disassembly process works specifically for PowerPC.

For general information about the Capstone core API, see [Core API](#2). For information about other supported architectures, see [Architecture-Specific Modules](#3).

## Overview

The PowerPC architecture module in Capstone provides disassembly support for various PowerPC processor variants, including traditional 32-bit PowerPC and 64-bit PowerPC (Power ISA), with special features for different generations from Power7 through Power10. The module includes support for standard instructions, AltiVec vector instructions, VSX (Vector-Scalar Extension) instructions, and other PowerPC-specific features.

### Key Features

- Support for 32-bit and 64-bit PowerPC instruction sets
- Support for multiple PowerPC generations (Power7, Power8, Power9, Power10)
- Special handling for branch prediction and condition registers
- Various syntax options including AIX, percent-prefixed register names
- Detailed instruction information including implicit operands and register access

## PowerPC Architecture Components

```mermaid
graph TD
    A["PowerPC Disassembly Module"] --> B["Instruction Decoder"]
    A --> C["Instruction Printer"]
    A --> D["Feature Detection"]
    A --> E["Register & Instruction Mapping"]

    B --> B1["Instruction Tables<br/>(PPCGenDisassemblerTables.inc)"]
    B --> B2["PPC_getInstruction()"]
    
    C --> C1["Print Methods<br/>(PPCInstPrinter.c)"]
    C --> C2["Assembly Writer Tables<br/>(PPCGenAsmWriter.inc)"]
    
    D --> D1["Feature Tables<br/>(PPCGenSubtargetInfo.inc)"]
    D --> D2["PPC_getFeatureBits()"]
    
    E --> E1["Register Definitions<br/>(PPCGenRegisterInfo.inc)"]
    E --> E2["Instruction Info<br/>(PPCGenInstrInfo.inc)"]
    E --> E3["Mapping Functions<br/>(PPCMapping.c)"]
    
    F["Public API Interface<br/>(ppc.h)"] --> A
```

Sources: [arch/PowerPC/PPCMapping.c:113-123](), [arch/PowerPC/PPCMapping.c:125-130](), [arch/PowerPC/PPCMapping.c:133-136]()

## Disassembly Process Flow

The following diagram illustrates the flow of PowerPC instruction disassembly within Capstone:

```mermaid
flowchart TD
    A["Raw Machine Code"] --> B["PPC_getInstruction()"]
    B --> C["Decode Instruction<br/>Using Generated Tables"]
    C --> D["Create MCInst<br/>Internal Representation"]
    D --> E["PPC_init_cs_detail()"]
    E --> F["PPC_set_instr_map_data()"]
    F --> G["PPC_printer()"]
    G --> H["Print Instructions<br/>and Operands"]
    H --> I["Formatted Assembly Output"]
    
    subgraph "Detail Extraction"
        F --> F1["map_cs_id()"]
        F --> F2["map_implicit_reads()"]
        F --> F3["map_implicit_writes()"]
        F --> F4["map_groups()"]
        F --> F5["PPC_add_branch_predicates()"]
        F --> F6["PPC_check_updates_cr0()"]
    end
```

Sources: [arch/PowerPC/PPCMapping.c:202-217](), [arch/PowerPC/PPCMapping.c:219-284]()

## PowerPC Instruction Set Support

The PowerPC architecture module in Capstone supports various generations of PowerPC processors through feature flags. Each generation has its own set of features that build upon previous generations.

### Processor Generation Features

```mermaid
graph TD
    A["Base PowerPC Features"] --> B["Power7 Features"]
    B --> C["Power8 Features"]
    C --> D["Power9 Features"]
    D --> E["Power10 Features"]
    E --> F["Future PowerPC Features"]
    
    B --> B1["Altivec<br/>VSX<br/>64-bit<br/>MFOCRF<br/>FRSQRTE<br/>FRES<br/>etc."]
    
    C --> C1["P8Altivec<br/>P8Vector<br/>P8Crypto<br/>HTM<br/>DirectMove<br/>PartwordAtomic<br/>QuadwordAtomic"]
    
    D --> D1["P9Altivec<br/>P9Vector<br/>PPCPreRASched<br/>PPCPostRASched<br/>VectorsUseTwoUnits"]
    
    E --> E1["P10Vector<br/>MMA<br/>PrefixInstrs<br/>PCRelativeMemops<br/>PairedVectorMemops<br/>Fusion Instructions"]
```

Sources: [arch/PowerPC/PPCMapping.c:19-96]()

### Feature Detection

Capstone determines the available features based on the processor mode specified by the user. The `PPC_getFeatureBits()` function checks if a particular feature is available in the selected mode:

```
Function: PPC_getFeatureBits(unsigned int mode, unsigned int feature)
- Checks if a specific feature is available based on the processor mode
- Returns true if the feature is available, false otherwise
- Special handling for QPX, SPE, BookE, PS, and AIX-specific features
- For processor generations, checks hierarchically (e.g., Power9 includes all Power8 features)
```

Sources: [arch/PowerPC/PPCMapping.c:98-110]()

## Instruction Representation and Printing

### Instruction Printer Components

```mermaid
graph TD
    A["PPC_LLVM_printInst()<br/>(Main Printing Function)"] --> B["printAliasInstr()<br/>(Handle Instruction Aliases)"]
    A --> C["printInstruction()<br/>(Default Instruction Printing)"]
    
    B --> B1["Simplified Mnemonics<br/>(slwi/srwi for rlwinm, etc.)"]
    B --> B2["Branch Instruction Aliases"]
    
    C --> D["Operand Printing Functions"]
    
    D --> D1["printOperand()<br/>(General Operands)"]
    D --> D2["printMemRegImm()<br/>(Memory + Immediate)"]
    D --> D3["printMemRegReg()<br/>(Memory + Register)"]
    D4["printS16ImmOperand()<br/>(16-bit Signed Immediate)"]
    D5["printBranchOperand()<br/>(Branch Targets)"]
    D6["printPredicateOperand()<br/>(Branch Conditions)"]
    D7["Other Specialized Printers<br/>(Various Immediate Types)"]

    D --> D4
    D --> D5
    D --> D6
    D --> D7
```

Sources: [arch/PowerPC/PPCInstPrinter.c:114-145](), [arch/PowerPC/PPCInstPrinter.c:147-240]()

### Branch Instruction Handling

The PowerPC architecture has a sophisticated branch prediction mechanism that Capstone captures in its disassembly. Branch instructions use condition codes, and can test both the condition register (CR) and the count register (CTR).

```mermaid
graph TD
    A["Branch Instruction"] --> B["Branch Opcode<br/>(bc, bca, bcl, etc.)"]
    A --> C["Branch Operands"]
    
    C --> C1["Branch Condition (BO field)"]
    C --> C2["Condition Register Bit (BI field)"]
    C --> C3["Branch Target"]
    
    C1 --> D["Predicate Information<br/>(PPC_get_branch_pred)"]
    D --> D1["CR Predicate<br/>(eq, gt, lt, etc.)"]
    D --> D2["CTR Predicate<br/>(decrement & test)"]
    D --> D3["Hint Field<br/>(likely/unlikely taken)"]
    
    C2 --> E["CR Field and Bit<br/>(CR0-CR7, LT, GT, EQ, UN)"]
```

Sources: [bindings/python/capstone/ppc_const.py:50-66](), [bindings/java/capstone/Ppc_const.java:52-67](), [arch/PowerPC/PPCMapping.c:219-284]()

## PowerPC Register System

PowerPC has several register sets, which Capstone represents through its register enumeration. These include general-purpose registers (GPRs), floating-point registers (FPRs), vector registers (VRs), and various special-purpose registers.

### Register Types

| Register Category | Prefix | Examples | Description |
|------------------|--------|----------|-------------|
| General Purpose | R | R0-R31 | 32/64-bit integer registers |
| Floating Point | F | F0-F31 | 64-bit floating-point registers |
| Vector | V | V0-V31 | 128-bit vector registers (AltiVec) |
| VSX | VS | VSX32-VSX63 | Vector-Scalar Extension registers |
| Condition Register | CR | CR0-CR7 | Condition register fields |
| Condition Register Bits | CR[x][y] | CR0LT, CR1EQ | Individual condition bits |
| Special Purpose | - | LR, CTR, XER | Link register, Count register, etc. |

Sources: [bindings/python/capstone/ppc_const.py:76-870](), [bindings/java/capstone/Ppc_const.java:78-871]()

### Register Detail Access

When disassembling instructions in detail mode, Capstone provides access to all registers involved in the instruction, including:

1. Explicitly read/written registers (visible in instruction operands)
2. Implicitly read/written registers (used by the instruction but not shown in assembly)
3. Special case for CR0 updates (PowerPC arithmetic instructions often update CR0 implicitly)

```mermaid
graph TD
    A["Instruction Detail"] --> B["Explicit Operands<br/>(cs_ppc_op array)"]
    A --> C["Implicit Registers<br/>(regs_read/regs_write)"]
    A --> D["Branch Condition<br/>(cs_ppc.bc)"]
    A --> E["CR0 Update Flag<br/>(cs_ppc.update_cr0)"]
    
    B --> B1["Register Operands<br/>(PPC_OP_REG)"]
    B --> B2["Immediate Operands<br/>(PPC_OP_IMM)"]
    B --> B3["Memory Operands<br/>(PPC_OP_MEM)"]
    
    D --> D1["Predicate<br/>(pred_cr, pred_ctr)"]
    D --> D2["CR Field & Bit<br/>(crX, crX_bit)"]
    D --> D3["Hint<br/>(hint)"]
    D --> D4["Branch Handler<br/>(bh)"]
```

Sources: [arch/PowerPC/PPCMapping.c:202-217](), [arch/PowerPC/PPCMapping.c:249-250]()

## Memory Operand Handling

PowerPC has several addressing modes for memory operations. The primary one is base+displacement, where a register contains a base address and an immediate value provides an offset.

```
Examples of memory operands:
- 16(r1)     // 16-bit displacement
- 0(r5)      // Zero displacement
- -8(r3)     // Negative displacement
- (r4)       // Equivalent to 0(r4)
```

Capstone represents these in the `cs_ppc_op` structure with type `PPC_OP_MEM`, which contains:
- `base`: The base register
- `disp`: The displacement value
- `offset`: Only used in certain instructions (optional index register)

Sources: [arch/PowerPC/PPCInstPrinter.c:487-512]()

## Syntax Options

Capstone supports several syntax options for PowerPC disassembly:

| Syntax Option | Description | Example |
|---------------|-------------|---------|
| `CS_OPT_SYNTAX_DEFAULT` | Default PowerPC syntax | `add r3, r4, r5` |
| `CS_OPT_SYNTAX_NOREGNAME` | Omit register prefix | `add 3, 4, 5` |
| `CS_OPT_SYNTAX_PERCENT` | Use percent prefix for registers | `add %r3, %r4, %r5` |
| `CS_OPT_SYNTAX_MODERN_AIX_AS` | Use AIX assembler syntax | Affects how certain instructions are formatted |

The percent-prefix option only applies to certain register types, determined by the `showRegistersWithPercentPrefix()` function.

Sources: [arch/PowerPC/PPCInstPrinter.c:64-83](), [arch/PowerPC/PPCInstPrinter.c:107-112]()

## Programming Interface

The PowerPC architecture in Capstone exposes its functionality through the public API defined in `ppc.h`, which includes:

1. `ppc_reg` enumeration for register IDs
2. `ppc_op_type` enumeration for operand types
3. `ppc_pred` enumeration for branch predicates
4. `cs_ppc` structure for PowerPC-specific details
5. Helper functions for handling branch predicates and their hints

To use the PowerPC disassembler, applications must:

1. Initialize Capstone with `CS_ARCH_PPC` and the appropriate mode flag
2. Set desired options using `cs_option()`
3. Call `cs_disasm()` to disassemble the code
4. Access PowerPC-specific details through the `detail->ppc` structure

Sources: [bindings/python/capstone/ppc_const.py:3-75](), [bindings/java/capstone/Ppc_const.java:3-77]()

## PowerPC Mode Flags

The PowerPC architecture supports several mode flags that can be combined:

| Mode Flag | Description |
|-----------|-------------|
| `CS_MODE_32` | 32-bit PowerPC |
| `CS_MODE_64` | 64-bit PowerPC (PowerPC64) |
| `CS_MODE_QPX` | Quad Processing Extension |
| `CS_MODE_SPE` | Signal Processing Engine |
| `CS_MODE_BOOKE` | Book-E extension |
| `CS_MODE_PS` | Paired Single extension |
| `CS_MODE_MODERN_AIX_AS` | Modern AIX assembler syntax |
| `CS_MODE_PWR7/8/9/10` | Specific PowerPC generations |

These flags determine which instructions are available for disassembly and how they are interpreted.

Sources: [arch/PowerPC/PPCMapping.c:340-366]()

## Feature Inheritance between PowerPC Generations

In Capstone, newer PowerPC generations inherit all features from previous generations. This hierarchical feature inheritance is implemented in the `PPC_getFeatureBits()` function:

```mermaid
graph BT
    A["Base PowerPC"] --> B["Power7"]
    B --> C["Power8"]
    C --> D["Power9"]
    D --> E["Power10"]
    E --> F["Future PowerPC"]
    
    subgraph "Power7 Features"
        B1["Altivec"]
        B2["VSX"]
        B3["64-bit"]
        B4["MFOCRF"]
        B5["Several others..."]
    end
    
    subgraph "Power8 Additions"
        C1["P8Altivec"]
        C2["P8Vector"]
        C3["P8Crypto"]
        C4["HTM"]
        C5["DirectMove"]
    end
    
    subgraph "Power9 Additions"
        D1["P9Altivec"]
        D2["P9Vector"]
        D3["PreRASched"]
        D4["PostRASched"]
    end
    
    subgraph "Power10 Additions"
        E1["P10Vector"]
        E2["MMA"]
        E3["PrefixInstrs"]
        E4["PCRelativeMemops"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
```

Sources: [arch/PowerPC/PPCMapping.c:19-96](), [arch/PowerPC/PPCMapping.c:98-110]()

## Conclusion

The PowerPC architecture support in Capstone provides comprehensive disassembly capabilities for various PowerPC processor generations. Through its well-structured components, it handles the complexities of PowerPC instructions, including branch prediction, register conventions, and multiple addressing modes. The modular design allows for feature inheritance across processor generations while maintaining a consistent API for users.

---

# Page: Other Architectures

# Other Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/ARC/ARCGenDisassemblerTables.inc](arch/ARC/ARCGenDisassemblerTables.inc)
- [arch/Alpha/AlphaDisassembler.c](arch/Alpha/AlphaDisassembler.c)
- [arch/Alpha/AlphaGenAsmWriter.inc](arch/Alpha/AlphaGenAsmWriter.inc)
- [arch/Alpha/AlphaGenCSMappingInsn.inc](arch/Alpha/AlphaGenCSMappingInsn.inc)
- [arch/Alpha/AlphaGenCSMappingInsnName.inc](arch/Alpha/AlphaGenCSMappingInsnName.inc)
- [arch/Alpha/AlphaGenCSMappingInsnOp.inc](arch/Alpha/AlphaGenCSMappingInsnOp.inc)
- [arch/Alpha/AlphaGenCSOpGroup.inc](arch/Alpha/AlphaGenCSOpGroup.inc)
- [arch/Alpha/AlphaGenInstrInfo.inc](arch/Alpha/AlphaGenInstrInfo.inc)
- [arch/Alpha/AlphaGenRegisterInfo.inc](arch/Alpha/AlphaGenRegisterInfo.inc)
- [arch/Alpha/AlphaGenSubtargetInfo.inc](arch/Alpha/AlphaGenSubtargetInfo.inc)
- [arch/Alpha/AlphaInstPrinter.c](arch/Alpha/AlphaInstPrinter.c)
- [arch/Alpha/AlphaLinkage.h](arch/Alpha/AlphaLinkage.h)
- [arch/Alpha/AlphaMapping.c](arch/Alpha/AlphaMapping.c)
- [arch/BPF/BPFDisassembler.c](arch/BPF/BPFDisassembler.c)
- [arch/BPF/BPFMapping.c](arch/BPF/BPFMapping.c)
- [arch/EVM/EVMDisassembler.c](arch/EVM/EVMDisassembler.c)
- [arch/EVM/EVMMapping.c](arch/EVM/EVMMapping.c)
- [arch/EVM/EVMMappingInsn.inc](arch/EVM/EVMMappingInsn.inc)
- [arch/LoongArch/LoongArchGenCSMappingInsnOp.inc](arch/LoongArch/LoongArchGenCSMappingInsnOp.inc)
- [arch/LoongArch/LoongArchGenCSOpGroup.inc](arch/LoongArch/LoongArchGenCSOpGroup.inc)
- [arch/LoongArch/LoongArchInstPrinter.c](arch/LoongArch/LoongArchInstPrinter.c)
- [arch/LoongArch/LoongArchInstPrinter.h](arch/LoongArch/LoongArchInstPrinter.h)
- [arch/LoongArch/LoongArchMapping.c](arch/LoongArch/LoongArchMapping.c)
- [arch/LoongArch/LoongArchMapping.h](arch/LoongArch/LoongArchMapping.h)
- [arch/M680X/M680XDisassembler.c](arch/M680X/M680XDisassembler.c)
- [arch/M680X/M680XDisassemblerInternals.h](arch/M680X/M680XDisassemblerInternals.h)
- [arch/M680X/M680XInstPrinter.c](arch/M680X/M680XInstPrinter.c)
- [arch/M680X/M680XModule.c](arch/M680X/M680XModule.c)
- [arch/M680X/insn_props.inc](arch/M680X/insn_props.inc)
- [arch/M68K/M68KDisassembler.c](arch/M68K/M68KDisassembler.c)
- [arch/M68K/M68KDisassembler.h](arch/M68K/M68KDisassembler.h)
- [arch/M68K/M68KInstPrinter.c](arch/M68K/M68KInstPrinter.c)
- [arch/M68K/M68KInstPrinter.h](arch/M68K/M68KInstPrinter.h)
- [arch/MOS65XX/MOS65XXDisassembler.c](arch/MOS65XX/MOS65XXDisassembler.c)
- [arch/MOS65XX/MOS65XXModule.c](arch/MOS65XX/MOS65XXModule.c)
- [arch/RISCV/RISCVDisassembler.c](arch/RISCV/RISCVDisassembler.c)
- [arch/RISCV/RISCVInstPrinter.c](arch/RISCV/RISCVInstPrinter.c)
- [arch/RISCV/RISCVMapping.c](arch/RISCV/RISCVMapping.c)
- [arch/RISCV/RISCVMapping.h](arch/RISCV/RISCVMapping.h)
- [arch/RISCV/RISCVModule.c](arch/RISCV/RISCVModule.c)
- [arch/SH/SHDisassembler.c](arch/SH/SHDisassembler.c)
- [arch/SH/SHDisassembler.h](arch/SH/SHDisassembler.h)
- [arch/SH/SHInsnTable.inc](arch/SH/SHInsnTable.inc)
- [arch/SH/SHInstPrinter.h](arch/SH/SHInstPrinter.h)
- [arch/SH/SHModule.c](arch/SH/SHModule.c)
- [arch/SH/SHModule.h](arch/SH/SHModule.h)
- [arch/SH/mktable.rb](arch/SH/mktable.rb)
- [arch/Sparc/SparcGenAsmWriter.inc](arch/Sparc/SparcGenAsmWriter.inc)
- [arch/Sparc/SparcGenCSMappingInsn.inc](arch/Sparc/SparcGenCSMappingInsn.inc)
- [arch/Sparc/SparcGenCSMappingInsnName.inc](arch/Sparc/SparcGenCSMappingInsnName.inc)
- [arch/Sparc/SparcGenCSMappingInsnOp.inc](arch/Sparc/SparcGenCSMappingInsnOp.inc)
- [arch/Sparc/SparcGenDisassemblerTables.inc](arch/Sparc/SparcGenDisassemblerTables.inc)
- [arch/Sparc/SparcGenInstrInfo.inc](arch/Sparc/SparcGenInstrInfo.inc)
- [arch/Sparc/SparcInstPrinter.c](arch/Sparc/SparcInstPrinter.c)
- [arch/Sparc/SparcInstPrinter.h](arch/Sparc/SparcInstPrinter.h)
- [arch/SystemZ/SystemZGenAsmWriter.inc](arch/SystemZ/SystemZGenAsmWriter.inc)
- [arch/SystemZ/SystemZGenDisassemblerTables.inc](arch/SystemZ/SystemZGenDisassemblerTables.inc)
- [arch/SystemZ/SystemZGenInstrInfo.inc](arch/SystemZ/SystemZGenInstrInfo.inc)
- [arch/SystemZ/SystemZInstPrinter.c](arch/SystemZ/SystemZInstPrinter.c)
- [arch/TMS320C64x/TMS320C64xDisassembler.c](arch/TMS320C64x/TMS320C64xDisassembler.c)
- [arch/TMS320C64x/TMS320C64xGenAsmWriter.inc](arch/TMS320C64x/TMS320C64xGenAsmWriter.inc)
- [arch/TMS320C64x/TMS320C64xInstPrinter.c](arch/TMS320C64x/TMS320C64xInstPrinter.c)
- [arch/TMS320C64x/TMS320C64xMapping.c](arch/TMS320C64x/TMS320C64xMapping.c)
- [arch/TMS320C64x/TMS320C64xModule.c](arch/TMS320C64x/TMS320C64xModule.c)
- [arch/TriCore/TriCoreDisassembler.c](arch/TriCore/TriCoreDisassembler.c)
- [arch/TriCore/TriCoreDisassembler.h](arch/TriCore/TriCoreDisassembler.h)
- [arch/TriCore/TriCoreGenAsmWriter.inc](arch/TriCore/TriCoreGenAsmWriter.inc)
- [arch/TriCore/TriCoreGenCSFeatureName.inc](arch/TriCore/TriCoreGenCSFeatureName.inc)
- [arch/TriCore/TriCoreGenCSMappingInsn.inc](arch/TriCore/TriCoreGenCSMappingInsn.inc)
- [arch/TriCore/TriCoreGenCSMappingInsnName.inc](arch/TriCore/TriCoreGenCSMappingInsnName.inc)
- [arch/TriCore/TriCoreGenCSMappingInsnOp.inc](arch/TriCore/TriCoreGenCSMappingInsnOp.inc)
- [arch/TriCore/TriCoreGenDisassemblerTables.inc](arch/TriCore/TriCoreGenDisassemblerTables.inc)
- [arch/TriCore/TriCoreGenInstrInfo.inc](arch/TriCore/TriCoreGenInstrInfo.inc)
- [arch/TriCore/TriCoreGenRegisterInfo.inc](arch/TriCore/TriCoreGenRegisterInfo.inc)
- [arch/TriCore/TriCoreInstPrinter.c](arch/TriCore/TriCoreInstPrinter.c)
- [arch/TriCore/TriCoreMapping.c](arch/TriCore/TriCoreMapping.c)
- [arch/TriCore/TriCoreMapping.h](arch/TriCore/TriCoreMapping.h)
- [arch/TriCore/TriCoreModule.c](arch/TriCore/TriCoreModule.c)
- [arch/WASM/WASMDisassembler.c](arch/WASM/WASMDisassembler.c)
- [arch/WASM/WASMInstPrinter.c](arch/WASM/WASMInstPrinter.c)
- [arch/XCore/XCoreGenAsmWriter.inc](arch/XCore/XCoreGenAsmWriter.inc)
- [arch/XCore/XCoreGenDisassemblerTables.inc](arch/XCore/XCoreGenDisassemblerTables.inc)
- [arch/XCore/XCoreGenInstrInfo.inc](arch/XCore/XCoreGenInstrInfo.inc)
- [arch/XCore/XCoreGenRegisterInfo.inc](arch/XCore/XCoreGenRegisterInfo.inc)
- [arch/XCore/XCoreInstPrinter.c](arch/XCore/XCoreInstPrinter.c)
- [arch/Xtensa/XtensaDisassembler.c](arch/Xtensa/XtensaDisassembler.c)
- [arch/Xtensa/XtensaInstPrinter.c](arch/Xtensa/XtensaInstPrinter.c)
- [arch/Xtensa/XtensaMapping.c](arch/Xtensa/XtensaMapping.c)
- [bindings/java/capstone/Evm_const.java](bindings/java/capstone/Evm_const.java)
- [bindings/ocaml/evm_const.ml](bindings/ocaml/evm_const.ml)
- [bindings/python/capstone/bpf_const.py](bindings/python/capstone/bpf_const.py)
- [bindings/python/capstone/evm_const.py](bindings/python/capstone/evm_const.py)
- [bindings/python/capstone/loongarch_const.py](bindings/python/capstone/loongarch_const.py)
- [bindings/python/capstone/m680x_const.py](bindings/python/capstone/m680x_const.py)
- [bindings/python/capstone/m68k.py](bindings/python/capstone/m68k.py)
- [bindings/python/cstest_py/src/cstest_py/details.py](bindings/python/cstest_py/src/cstest_py/details.py)
- [bindings/python/tests/test_all.py](bindings/python/tests/test_all.py)
- [bindings/python/tests/test_riscv_reg_access.py](bindings/python/tests/test_riscv_reg_access.py)
- [cstool/cstool_mos65xx.c](cstool/cstool_mos65xx.c)
- [cstool/cstool_tricore.c](cstool/cstool_tricore.c)
- [include/capstone/alpha.h](include/capstone/alpha.h)
- [include/capstone/bpf.h](include/capstone/bpf.h)
- [include/capstone/evm.h](include/capstone/evm.h)
- [include/capstone/loongarch.h](include/capstone/loongarch.h)
- [include/capstone/m680x.h](include/capstone/m680x.h)
- [include/capstone/m68k.h](include/capstone/m68k.h)
- [include/capstone/mos65xx.h](include/capstone/mos65xx.h)
- [include/capstone/sparc.h](include/capstone/sparc.h)
- [include/capstone/systemz.h](include/capstone/systemz.h)
- [include/capstone/tms320c64x.h](include/capstone/tms320c64x.h)
- [include/capstone/tricore.h](include/capstone/tricore.h)
- [include/capstone/wasm.h](include/capstone/wasm.h)
- [include/capstone/xcore.h](include/capstone/xcore.h)
- [suite/MC/BPF/classic-all.cs](suite/MC/BPF/classic-all.cs)
- [suite/MC/BPF/classic-be.cs](suite/MC/BPF/classic-be.cs)
- [suite/MC/BPF/extended-all.cs](suite/MC/BPF/extended-all.cs)
- [suite/MC/BPF/extended-be.cs](suite/MC/BPF/extended-be.cs)
- [suite/cstest/CMakeLists.txt](suite/cstest/CMakeLists.txt)
- [suite/cstest/include/test_detail_m68k.h](suite/cstest/include/test_detail_m68k.h)
- [suite/cstest/src/test_detail_m68k.c](suite/cstest/src/test_detail_m68k.c)
- [tests/MC/Xtensa/arith.s.yaml](tests/MC/Xtensa/arith.s.yaml)
- [tests/MC/Xtensa/branch.s.yaml](tests/MC/Xtensa/branch.s.yaml)
- [tests/MC/Xtensa/mac16.s.yaml](tests/MC/Xtensa/mac16.s.yaml)
- [tests/details/evm.yaml](tests/details/evm.yaml)
- [tests/details/loongarch.yaml](tests/details/loongarch.yaml)
- [tests/details/m68k.yaml](tests/details/m68k.yaml)
- [tests/details/riscv.yaml](tests/details/riscv.yaml)
- [tests/details/sparc.yaml](tests/details/sparc.yaml)
- [tests/details/tms320c64x.yaml](tests/details/tms320c64x.yaml)
- [tests/integration/CMakeLists.txt](tests/integration/CMakeLists.txt)
- [tests/integration/test_litbase.c](tests/integration/test_litbase.c)
- [tests/integration/test_poc.c](tests/integration/test_poc.c)
- [tests/issues/fuzzing.yaml](tests/issues/fuzzing.yaml)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/riscv_reg_access.c](tests/unit/riscv_reg_access.c)
- [tests/unit/wasm_brtable_size.c](tests/unit/wasm_brtable_size.c)

</details>



This page documents the additional CPU architectures supported by Capstone beyond the primary ones (X86, ARM, AArch64, MIPS, and PowerPC). Specifically, we'll cover the Motorola 68K (M68K), Siemens TriCore, RISC-V, SPARC, SystemZ, M680X, LoongArch, Alpha, BPF, EVM, WASM, Xtensa, SH, TMS320C64x, MOS65XX, XCore, HPPA, and ARC architectures, detailing their implementation, data structures, and usage patterns within the Capstone framework. For information about the primary architectures, refer to [X86 Architecture](#3.1), [ARM and AArch64 Architectures](#3.2), [PowerPC Architecture](#3.4), and [PowerPC Architecture](#3.4).

## Motorola 68K (M68K) Architecture Support

The M68K backend in Capstone provides disassembly support for the Motorola 68000 series of CISC processors, which were popular in systems like early Macintosh computers, Amiga, and many embedded applications.

### Architecture Overview

The M68K implementation in Capstone is based on the MUSASHI emulation engine and supports various flavors of the architecture including 68000, 68010, 68020, 68030, and 68040.

```mermaid
graph TD
    A["M68K Backend"] --> B["Disassembler\n(M68KDisassembler.c)"]
    A --> C["Instruction Printer\n(M68KInstPrinter.c)"]
    B --> D["m68k_info structure"]
    B --> E["Instruction Decoder"]
    E --> F["Instruction Table"]
    E --> G["Operand Extractor"]
    C --> H["Assembly Formatter"]
    C --> I["Operand Printer"]
    D --> J["MCInst Builder"]
    J --> K["cs_m68k Extension"]
```

Sources: [arch/M68K/M68KDisassembler.c:32-37](), [arch/M68K/M68KInstPrinter.c:8-19]()

### M68K Data Structures

The M68K backend uses several key data structures to represent instructions and their operands:

```mermaid
classDiagram
    class m68k_info {
        +const uint8_t *code
        +size_t code_len
        +uint64_t baseAddress
        +MCInst *inst
        +unsigned int pc
        +unsigned int ir
        +unsigned int type
        +unsigned int address_mask
        +cs_m68k extension
        +regs_read[]
        +regs_write[]
        +groups[]
    }

    class cs_m68k {
        +uint8_t op_size
        +uint8_t op_count
        +cs_m68k_op operands[6]
    }

    class cs_m68k_op {
        +m68k_op_type type
        +m68k_reg reg
        +int64_t imm
        +cs_m68k_op_mem mem
        +m68k_op_br_disp br_disp
        +m68k_address_mode address_mode
    }

    m68k_info "1" --> "1" cs_m68k : contains
    cs_m68k "1" --> "0..6" cs_m68k_op : contains
```

Sources: [arch/M68K/M68KDisassembler.h:10-26](), [include/capstone/m68k.h:18-216]()

### M68K Addressing Modes

The M68K architecture features a rich set of addressing modes, all of which are supported by Capstone:

| Addressing Mode | Description | Representation in Capstone |
|-----------------|-------------|----------------------------|
| Register Direct | Uses a register directly | `M68K_AM_REG_DIRECT_DATA`, `M68K_AM_REG_DIRECT_ADDR` |
| Register Indirect | Uses a register as a pointer | `M68K_AM_REGI_ADDR` |
| Register Indirect with Post-increment | Auto-increments after access | `M68K_AM_REGI_ADDR_POST_INC` |
| Register Indirect with Pre-decrement | Auto-decrements before access | `M68K_AM_REGI_ADDR_PRE_DEC` |
| Register Indirect with Displacement | Adds displacement to register | `M68K_AM_REGI_ADDR_DISP` |
| Indexed Register Indirect | Base + Index + Displacement | Various `M68K_AM_*INDEX*` modes |
| Program Counter Indirect | PC-relative addressing | Various `M68K_AM_PC*` modes |
| Absolute | Direct memory addressing | `M68K_AM_ABSOLUTE_DATA_SHORT`, `M68K_AM_ABSOLUTE_DATA_LONG` |
| Immediate | Constant value | `M68K_AM_IMMEDIATE` |

Sources: [include/capstone/m68k.h:93-123](), [arch/M68K/M68KInstPrinter.c:124-246]()

### M68K Disassembly Process

```mermaid
flowchart TD
    A["Raw M68K Machine Code"] --> B["M68K_getInstruction()"]
    B --> C["Initialize m68k_info structure"]
    C --> D["Read instruction (16-bit) into ir"]
    D --> E["Match with instruction pattern"]
    E --> F["Call instruction handler function"]
    F --> G["Decode operands based on addressing mode"]
    G --> H["Build cs_m68k representation"]
    H --> I["Set instruction groups and register usage"]
    I --> J["Return disassembled instruction"]
```

Sources: [arch/M68K/M68KDisassembler.c:1188-1207](), [arch/M68K/M68KDisassembler.c:389-481]()

## TriCore Architecture Support

The TriCore backend provides disassembly for Infineon's TriCore architecture, which is commonly used in automotive and industrial control applications.

### Architecture Overview

The TriCore implementation is based on LLVM's TableGen backend and supports multiple variants of the architecture, including v1.1.0, v1.2.0, v1.3.0, etc.

```mermaid
graph TD
    A["TriCore Backend"] --> B["Disassembler\n(TriCoreDisassembler.c)"]
    A --> C["Instruction Printer\n(TriCoreInstPrinter.c)"]
    A --> D["Mapping\n(TriCoreMapping.c)"]
    B --> E["Generated\nDisassembler Tables"]
    B --> F["Instruction Decoders"]
    F --> G["SB/SBC\nFormat Decoder"]
    F --> H["RR/RR1/RR2\nFormat Decoder"]
    F --> I["BRC/BRR\nFormat Decoder"]
    C --> J["Operand Printer"]
    C --> K["Register Name Mapper"]
    D --> L["Instruction/Group Mapping"]
```

Sources: [arch/TriCore/TriCoreDisassembler.c:47-175](), [arch/TriCore/TriCoreInstPrinter.c:158-192]()

### TriCore Data Structures

```mermaid
classDiagram
    class cs_tricore {
        +uint8_t op_count
        +cs_tricore_op operands[8]
        +bool update_flags
    }

    class cs_tricore_op {
        +tricore_op_type type
        +unsigned int reg
        +int64_t imm
        +tricore_op_mem mem
        +uint8_t access
    }

    class tricore_op_mem {
        +uint8_t base
        +int64_t disp
    }

    cs_tricore "1" --> "0..8" cs_tricore_op : contains
    cs_tricore_op --> tricore_op_mem : contains
```

Sources: [include/capstone/tricore.h:32-54]()

### TriCore Instruction Formats

The TriCore architecture uses various instruction formats, each with specific bit patterns:

| Format | Size (bits) | Description |
|--------|-------------|-------------|
| SB     | 16 | Short Bit operations |
| SBC    | 16 | Short Bit operations with condition |
| SBR    | 16 | Short Branch operations |
| SBRN   | 16 | Short Branch operations with negation |
| SC     | 16 | Short Constant operations |
| SLR    | 16 | Short Load/Store operations with register |
| SLRO   | 16 | Short Load/Store operations with register offset |
| SR     | 16 | Short Register operations |
| SRC    | 16 | Short Register operations with constant |
| SRO    | 16 | Short Register operations with offset |
| SRR    | 16 | Short Register-Register operations |
| SRRS   | 16 | Short Register-Register operations with swap |
| SSR    | 16 | Short System Register operations |
| B      | 32 | Branch operations |
| BO     | 32 | Bit operations |
| RC     | 32 | Register-Constant operations |
| RCR    | 32 | Register-Constant-Register operations |
| RCRR   | 32 | Register-Constant-Register-Register operations |
| RR     | 32 | Register-Register operations |
| RR1    | 32 | Register-Register operations (variant 1) |
| RR2    | 32 | Register-Register operations (variant 2) |
| RRR    | 32 | Register-Register-Register operations |
| RRR1   | 32 | Register-Register-Register operations (variant 1) |
| RRR2   | 32 | Register-Register-Register operations (variant 2) |
| SYS    | 32 | System operations |

Sources: [arch/TriCore/TriCoreDisassembler.c:47-175]()

### TriCore Disassembly Process

```mermaid
flowchart TD
    A["Raw TriCore Machine Code"] --> B["TriCore_getInstruction()"]
    B --> C["Determine instruction format (16/32-bit)"]
    C --> D["Decode using appropriate format decoder"]
    D --> E["Look up in instruction tables"]
    E --> F["Extract fields using bit masks"]
    F --> G["Decode operands"]
    G --> H["Build cs_tricore representation"]
    H --> I["Set instruction groups and register access"]
    I --> J["Return disassembled instruction"]
```

Sources: [arch/TriCore/TriCoreDisassembler.c:47-175](), [arch/TriCore/TriCoreDisassembler.c:180-210]()

## RISC-V Architecture Support

The RISC-V backend provides disassembly for the open-source RISC-V instruction set architecture. It supports various extensions and instruction formats.

### Architecture Overview

The RISC-V implementation leverages LLVM's TableGen for instruction definitions and uses a mapping layer to integrate with Capstone's `cs_riscv` detail structure.

```mermaid
graph TD
    A["RISC-V Backend"] --> B["Disassembler\n(RISCVDisassembler.c)"]
    A --> C["Instruction Printer\n(RISCVInstPrinter.c)"]
    A --> D["Mapping\n(RISCVMapping.c)"]
    B --> E["Generated\nDisassembler Tables"]
    C --> F["Register Name Mapper"]
    C --> G["Operand Printer"]
    D --> H["Instruction/Group Mapping"]
    D --> I["Operand Detail Filling"]
```

Sources: [arch/RISCV/RISCVMapping.c:26-34](), [arch/RISCV/RISCVMapping.c:53-177]()

### RISC-V Data Structures

```mermaid
classDiagram
    class cs_riscv {
        +uint8_t op_count
        +cs_riscv_op operands[8]
        +riscv_rounding_mode rounding_mode
    }

    class cs_riscv_op {
        +riscv_op_type type
        +unsigned int reg
        +int64_t imm
        +riscv_op_mem mem
        +uint8_t access
    }

    class riscv_op_mem {
        +unsigned int base
        +int64_t disp
    }

    cs_riscv "1" --> "0..8" cs_riscv_op : contains
    cs_riscv_op --> riscv_op_mem : contains
```

Sources: [include/capstone/riscv.h:32-54]()

### RISC-V Disassembly Process

The RISC-V disassembler uses generated tables to decode instructions. The `RISCV_add_cs_detail_0` function is responsible for populating the `cs_riscv_op` structure with operand details, including special handling for rounding modes and floating-point immediates. Instruction groups, such as `RISCV_GRP_PRIVILEGE`, `RISCV_GRP_INT`, `RISCV_GRP_IRET`, and `RISCV_GRP_CALL`, are added dynamically based on instruction characteristics. [arch/RISCV/RISCVMapping.c:53-177]()

Sources: [arch/RISCV/RISCVMapping.c:53-177](), [arch/RISCV/RISCVMapping.c:204-258]()

## SPARC Architecture Support

The SPARC backend provides disassembly for the SPARC (Scalable Processor Architecture) instruction set, including both 32-bit and 64-bit variants (SPARC V9).

### Architecture Overview

The SPARC implementation uses LLVM's TableGen for instruction definitions and includes custom alias handling for common instructions.

```mermaid
graph TD
    A["SPARC Backend"] --> B["Disassembler\n(SparcDisassembler.c)"]
    A --> C["Instruction Printer\n(SparcInstPrinter.c)"]
    A --> D["Mapping\n(SparcMapping.c)"]
    B --> E["Generated\nDisassembler Tables"]
    C --> F["printSparcAliasInstr()"]
    C --> G["printRegName()"]
    C --> H["printMemOperand()"]
    D --> I["Instruction/Group Mapping"]
    D --> J["Operand Detail Filling"]
```

Sources: [arch/Sparc/SparcInstPrinter.c:66-90](), [arch/Sparc/SparcInstPrinter.c:93-169]()

### SPARC Data Structures

```mermaid
classDiagram
    class cs_sparc {
        +uint8_t op_count
        +cs_sparc_op operands[4]
        +sparc_cc cc
        +sparc_hint hint
    }

    class cs_sparc_op {
        +sparc_op_type type
        +unsigned int reg
        +int64_t imm
        +sparc_op_mem mem
        +uint8_t access
    }

    class sparc_op_mem {
        +unsigned int base
        +unsigned int index
        +int64_t disp
    }

    cs_sparc "1" --> "0..4" cs_sparc_op : contains
    cs_sparc_op --> sparc_op_mem : contains
```

Sources: [include/capstone/sparc.h:32-54]()

### SPARC Disassembly Process

The SPARC disassembler uses generated tables for decoding. The `printSparcAliasInstr` function handles common instruction aliases like `ret`, `retl`, `jmp`, and `call` by re-interpreting `JMPL` instructions. [arch/Sparc/SparcInstPrinter.c:93-169]() Operand printing functions like `printMemOperand` and `printCCOperand` are used to format memory and condition code operands. [arch/Sparc/SparcInstPrinter.c:208-233](), [arch/Sparc/SparcInstPrinter.c:235-254]()

Sources: [arch/Sparc/SparcInstPrinter.c:93-169](), [arch/Sparc/SparcInstPrinter.c:208-233](), [arch/Sparc/SparcInstPrinter.c:235-254]()

## SystemZ Architecture Support

The SystemZ backend provides disassembly for IBM's z/Architecture, used in mainframe computers.

### Architecture Overview

The SystemZ implementation uses LLVM's TableGen for instruction definitions and includes specific printing logic for its complex addressing modes.

```mermaid
graph TD
    A["SystemZ Backend"] --> B["Disassembler\n(SystemZDisassembler.c)"]
    A --> C["Instruction Printer\n(SystemZInstPrinter.c)"]
    A --> D["Mapping\n(SystemZMapping.c)"]
    B --> E["Generated\nDisassembler Tables"]
    C --> F["printAddress()"]
    C --> G["printFormattedRegName()"]
    D --> H["Instruction/Group Mapping"]
    D --> I["Operand Detail Filling"]
```

Sources: [arch/SystemZ/SystemZInstPrinter.c:39-45](), [arch/SystemZ/SystemZInstPrinter.c:94-111]()

### SystemZ Data Structures

```mermaid
classDiagram
    class cs_sysz {
        +uint8_t op_count
        +cs_sysz_op operands[6]
    }

    class cs_sysz_op {
        +sysz_op_type type
        +unsigned int reg
        +int64_t imm
        +sysz_op_mem mem
        +uint8_t access
    }

    class sysz_op_mem {
        +unsigned int base
        +unsigned int index
        +int64_t length
        +int64_t disp
    }

    cs_sysz "1" --> "0..6" cs_sysz_op : contains
    cs_sysz_op --> sysz_op_mem : contains
```

Sources: [include/capstone/systemz.h:32-54]()

### SystemZ Disassembly Process

The SystemZ disassembler relies on generated tables. The instruction printer includes functions like `printAddress`, `printBDAddrOperand`, `printBDXAddrOperand`, `printBDLAddrOperand`, `printBDRAddrOperand`, and `printBDVAddrOperand` to handle the various base-displacement and indexed addressing modes. [arch/SystemZ/SystemZInstPrinter.c:39-63]()

Sources: [arch/SystemZ/SystemZInstPrinter.c:39-63](), [arch/SystemZ/SystemZInstPrinter.c:94-111]()

## Other Architectures

Capstone also supports a variety of other architectures, each with its own module structure and specific features. These backends generally follow the LLVM TableGen-driven approach for instruction decoding and printing.

### M680X Architecture

The M680X backend supports the Motorola 6800/6801/6803/6805/6808/6809/6811 microcontrollers.
- **Disassembler**: `arch/M680X/M680XDisassembler.c`
- **Instruction Printer**: `arch/M680X/M680XInstPrinter.c`
- **Data Structures**: `cs_m680x` and `cs_m680x_op` defined in `include/capstone/m680x.h`.

Sources: [arch/M680X/M680XDisassembler.c](), [arch/M680X/M680XInstPrinter.c](), [include/capstone/m680x.h]()

### LoongArch Architecture

The LoongArch backend supports the Loongson's LoongArch instruction set.
- **Mapping**: `arch/LoongArch/LoongArchMapping.c` handles instruction and group mapping.

Sources: [arch/LoongArch/LoongArchMapping.c]()

### Alpha Architecture

The Alpha backend supports the DEC Alpha AXP 64-bit RISC microprocessor.
- **Mapping**: `arch/Alpha/AlphaMapping.c` handles instruction and group mapping.

Sources: [arch/Alpha/AlphaMapping.c]()

### BPF Architecture

The BPF (Berkeley Packet Filter) backend supports both classic BPF and extended BPF (eBPF).
- **Mapping**: `arch/BPF/BPFMapping.c` handles instruction and group mapping.

Sources: [arch/BPF/BPFMapping.c]()

### EVM Architecture

The EVM (Ethereum Virtual Machine) backend supports the instruction set used in Ethereum smart contracts.
- **Mapping**: `arch/EVM/EVMMapping.c` handles instruction and group mapping.

Sources: [arch/EVM/EVMMapping.c]()

### WASM Architecture

The WASM (WebAssembly) backend supports the WebAssembly instruction set.
- **Disassembler**: `arch/WASM/WASMDisassembler.c`

Sources: [arch/WASM/WASMDisassembler.c]()

### Xtensa Architecture

The Xtensa backend supports the Tensilica Xtensa configurable processor architecture.
- **Disassembler**: `arch/Xtensa/XtensaDisassembler.c`

Sources: [arch/Xtensa/XtensaDisassembler.c]()

### SH Architecture

The SH (SuperH) backend supports the SuperH RISC microprocessor architecture.
- **Disassembler**: `arch/SH/SHDisassembler.c`

Sources: [arch/SH/SHDisassembler.c]()

### TMS320C64x Architecture

The TMS320C64x backend supports the Texas Instruments TMS320C64x DSP family.
- **Disassembler**: `arch/TMS320C64x/TMS320C64xDisassembler.c`
- **Instruction Printer**: `arch/TMS320C64x/TMS320C64xInstPrinter.c`
- **Mapping**: `arch/TMS320C64x/TMS320C64xMapping.c`

Sources: [arch/TMS320C64x/TMS320C64xDisassembler.c](), [arch/TMS320C64x/TMS320C64xInstPrinter.c](), [arch/TMS320C64x/TMS320C64xMapping.c]()

### MOS65XX Architecture

The MOS65XX backend supports the MOS Technology 6502 family of 8-bit microprocessors.
- **Disassembler**: `arch/MOS65XX/MOS65XXDisassembler.c`

Sources: [arch/MOS65XX/MOS65XXDisassembler.c]()

### XCore Architecture

The XCore backend supports the XMOS XCore processor architecture.
- **Instruction Printer**: `arch/XCore/XCoreInstPrinter.c`

Sources: [arch/XCore/XCoreInstPrinter.c]()

### HPPA Architecture

The HPPA backend supports the Hewlett-Packard Precision Architecture (PA-RISC).
- **Mapping**: `arch/HPPA/HPPAMapping.c`

Sources: [arch/HPPA/HPPAMapping.c]()

### ARC Architecture

The ARC backend supports the Synopsys ARC (Argonaut RISC Core) processor architecture.
- **Mapping**: `arch/ARC/ARCMapping.c`

Sources: [arch/ARC/ARCMapping.c]()

## Using Other Architectures

Using these backends follows the same pattern as other architectures in Capstone, with some specific options:

### M68K Usage

```c
cs_open(CS_ARCH_M68K, CS_MODE_M68K_060, &handle);  // For 68060 support
cs_open(CS_ARCH_M68K, CS_MODE_M68K_040, &handle);  // For 68040 support
cs_open(CS_ARCH_M68K, CS_MODE_M68K_030, &handle);  // For 68030 support
cs_open(CS_ARCH_M68K, CS_MODE_M68K_020, &handle);  // For 68020 support
cs_open(CS_ARCH_M68K, CS_MODE_M68K_010, &handle);  // For 68010 support
```

### TriCore Usage

```c
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_110, &handle);  // For TriCore 1.1.0
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_120, &handle);  // For TriCore 1.2.0
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_130, &handle);  // For TriCore 1.3.0
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_131, &handle);  // For TriCore 1.3.1
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_160, &handle);  // For TriCore 1.6.0
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_161, &handle);  // For TriCore 1.6.1
cs_open(CS_ARCH_TRICORE, CS_MODE_TRICORE_162, &handle);  // For TriCore 1.6.2
```

### RISC-V Usage

```c
cs_open(CS_ARCH_RISCV, CS_MODE_RISCV32, &handle); // For 32-bit RISC-V
cs_open(CS_ARCH_RISCV, CS_MODE_RISCV64, &handle); // For 64-bit RISC-V
// Combine modes for extensions, e.g., CS_MODE_RISCV64 | CS_MODE_RISCVC
```

### SPARC Usage

```c
cs_open(CS_ARCH_SPARC, CS_MODE_BIG_ENDIAN, &handle); // For SPARC V8 (default)
cs_open(CS_ARCH_SPARC, CS_MODE_BIG_ENDIAN | CS_MODE_V9, &handle); // For SPARC V9
```

### SystemZ Usage

```c
cs_open(CS_ARCH_SYSZ, CS_MODE_BIG_ENDIAN, &handle); // For SystemZ
```

### Accessing Architecture-Specific Information

```c
// M68K example
cs_insn *insn;
size_t count = cs_disasm(handle, code, size, address, 0, &insn);
if (count > 0) {
    for (size_t i = 0; i < count; i++) {
        cs_m68k *m68k = &(insn[i].detail->m68k);
        printf("M68K instruction has %d operands\n", m68k->op_count);
        // Access operands through m68k->operands[i]
    }
    cs_free(insn, count);
}

// TriCore example
cs_insn *insn;
size_t count = cs_disasm(handle, code, size, address, 0, &insn);
if (count > 0) {
    for (size_t i = 0; i < count; i++) {
        cs_tricore *tricore = &(insn[i].detail->tricore);
        printf("TriCore instruction has %d operands\n", tricore->op_count);
        // Access operands through tricore->operands[i]
    }
    cs_free(insn, count);
}

// RISC-V example
cs_insn *insn;
size_t count = cs_disasm(handle, code, size, address, 0, &insn);
if (count > 0) {
    for (size_t i = 0; i < count; i++) {
        cs_riscv *riscv = &(insn[i].detail->riscv);
        printf("RISC-V instruction has %d operands\n", riscv->op_count);
        // Access operands through riscv->operands[i]
    }
    cs_free(insn, count);
}
```

Sources: [arch/TriCore/TriCoreMapping.c:80-84](), [arch/M68K/M68KInstPrinter.c:252-293](), [arch/RISCV/RISCVMapping.c:53-177]()

## Language Bindings

All supported architectures are available in Capstone's language bindings:

### Python

```python
from capstone import *
from capstone.m68k import *
from capstone.tricore import *
from capstone.riscv import *
from capstone.sparc import *
from capstone.systemz import *

# M68K example
md = Cs(CS_ARCH_M68K, CS_MODE_M68K_040)
for i in md.disasm(CODE, 0x1000):
    print(f"0x{i.address:x}: {i.mnemonic} {i.op_str}")
    m68k = i.m68k
    for op in m68k.operands:
        if op.type == M68K_OP_REG:
            print(f"  Register: {op.reg}")
        elif op.type == M68K_OP_IMM:
            print(f"  Immediate: {op.imm}")

# Similar patterns for TriCore, RISC-V, SPARC, SystemZ, etc.
```

Sources: [bindings/python/capstone/m68k.py:8-70](), [bindings/python/cstest_py/src/cstest_py/details.py]()

### Java and OCaml

Similar bindings exist for Java and OCaml, following the same patterns as other architectures but with specific structures for each architecture.

Sources: [bindings/java/capstone/M68k_const.java:7-10](), [bindings/ocaml/m68k_const.ml:1-19]()

## Implementation Details and Code Generation

Both the M68K and TriCore backends have unique implementation aspects:

### M68K Implementation

The M68K backend is largely hand-written and based on the MUSASHI emulation engine. It uses a table-driven approach where each possible instruction opcode is mapped to a handler function that knows how to decode that specific instruction.

Key implementation files:
- `arch/M68K/M68KDisassembler.c`: Core disassembly logic
- `arch/M68K/M68KInstPrinter.c`: Instruction printing
- `arch/M68K/M68KDisassembler.h`: Internal structures

Sources: [arch/M68K/M68KDisassembler.c](), [arch/M68K/M68KInstPrinter.c](), [arch/M68K/M68KDisassembler.h]()

### TriCore Implementation

The TriCore backend leverages LLVM's TableGen to generate much of its code, including:
- Instruction definitions (`arch/TriCore/TriCoreGenInstrInfo.inc`)
- Register information (`arch/TriCore/TriCoreGenRegisterInfo.inc`)
- Disassembler tables (`arch/TriCore/TriCoreGenDisassemblerTables.inc`)
- CS mapping tables (`arch/TriCore/TriCoreGenCSMappingInsn.inc`, `arch/TriCore/TriCoreGenCSMappingInsnOp.inc`, `arch/TriCore/TriCoreGenCSMappingInsnName.inc`)

This approach reduces manual coding and ensures consistency between the disassembler and the instruction definitions.

Sources: [arch/TriCore/TriCoreGenInstrInfo.inc:14-429](), [arch/TriCore/TriCoreGenDisassemblerTables.inc:35-401](), [arch/TriCore/TriCoreGenCSMappingInsn.inc](), [arch/TriCore/TriCoreGenCSMappingInsnOp.inc](), [arch/TriCore/TriCoreGenCSMappingInsnName.inc]()

## Limitations and Future Work

### M68K Limitations
- Floating-point support is limited in some modes
- Not all M68K variants are fully supported (focus is on the most common variants)

### TriCore Limitations
- Some newer TriCore extensions may not be fully supported
- Complex memory addressing modes might have edge cases

### RISC-V Limitations
- Support for some experimental or very new extensions might be incomplete.

### SPARC Limitations
- Alias instructions are handled by custom logic, which might not cover all possible variations.

### SystemZ Limitations
- The complexity of SystemZ addressing modes and instruction formats can lead to intricate parsing logic.

Sources: [arch/M68K/M68KInstPrinter.c:151-163](), [arch/TriCore/TriCoreDisassembler.c:180-210]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/java/capstone/Arm64_const.java](bindings/java/capstone/Arm64_const.java)
- [bindings/java/capstone/Arm_const.java](bindings/java/capstone/Arm_const.java)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/arm64_const.ml](bindings/ocaml/arm64_const.ml)
- [bindings/ocaml/arm_const.ml](bindings/ocaml/arm_const.ml)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/arm64_const.py](bindings/python/capstone/arm64_const.py)
- [bindings/python/capstone/arm_const.py](bindings/python/capstone/arm_const.py)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/tricore_const.py](bindings/python/capstone/tricore_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [pkgconfig.mk](pkgconfig.mk)

</details>



This page documents the language bindings provided by the Capstone disassembly engine, which enable developers to use Capstone's functionality from programming languages other than C/C++. For information about the core API itself, see [Core API](#2).

## Overview

Capstone provides official bindings for multiple programming languages including Python, Java, and OCaml. These bindings offer native interfaces to Capstone's functionality in a way that feels idiomatic for each language, while maintaining consistent behavior across all implementations.

```mermaid
graph TD
    A["Capstone Core C Library"] --> B["Binding Interface Layer"]
    B --> C["Python Binding (__init__.py)"]
    B --> D["Java Binding (Capstone.java)"]
    B --> E["OCaml Binding"]
    C --> F["Python Applications"]
    D --> G["Java Applications"]
    E --> H["OCaml Applications"]
```

Sources: [bindings/python/capstone/__init__.py](), [bindings/java/capstone/Capstone.java]()

## Binding Architecture

All language bindings share a similar architecture, consisting of:

1. A native interface layer that communicates with the C library
2. Classes or modules that mirror the C API in the target language
3. Architecture-specific constant definitions generated from C headers
4. Generated architecture-specific modules for detailed disassembly information

```mermaid
graph TD
    A["Native Capstone Library"] --> |"FFI/JNI/ctypes"| B["Language Interface Layer"]
    B --> C["Core Binding Classes"]
    B --> D["Generated Constants"]

    C --> E["Disassembler Class"]
    C --> F["Instruction Class"]
    C --> G["Architecture-specific Classes"]

    D --> H["Architecture Constants"]
    D --> I["Register Constants"]
    D --> J["Instruction Constants"]
    D --> K["Operand Type Constants"]
```

Sources: [bindings/const_generator.py](), [bindings/python/capstone/__init__.py](), [bindings/java/capstone/Capstone.java]()

## Python Bindings

The Python bindings are the most mature and feature-complete of all the language bindings. They provide a Pythonic interface to the Capstone engine, allowing for easy integration into Python projects. For details, see [Python Bindings](#4.1).

### Structure

The Python bindings are organized as follows:

```mermaid
graph TD
    A["Python Application"] --> B["capstone (__init__.py)"]
    B --> C["Cs Class"]
    B --> D["CsInsn Class"]
    B --> E["Utility Functions"]

    C --> F["cs_open()"]
    C --> G["cs_disasm()"]
    C --> H["cs_close()"]
    C --> I["Options/Settings"]

    D --> J["Instruction Properties"]
    D --> K["Instruction Methods"]

    B --> L["Architecture Modules"]
    L --> M["arm.py"]
    L --> N["x86.py"]
    L --> O["mips.py"]
    L --> P["..."]

    B --> Q["Constant Modules"]
    Q --> R["arm_const.py"]
    Q --> S["x86_const.py"]
    Q --> T["mips_const.py"]
    Q --> U["..."]
```

Sources: [bindings/python/capstone/__init__.py](), [bindings/python/capstone/arm_const.py]()

### Key Components

- `Cs`: Main disassembler class that manages the lifecycle of the disassembler instance [bindings/python/capstone/__init__.py:440-497]()
- `CsInsn`: Class representing a disassembled instruction with all its properties [bindings/python/capstone/__init__.py:790-841]()
- `cs_disasm_quick()`: Utility function for quick, one-off disassembly
- `cs_disasm_lite()`: Lightweight disassembly function returning tuples instead of `CsInsn` objects

### Using the Python Bindings

The following example demonstrates basic usage of the Python bindings:

```python
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

# Create a Capstone instance for x86-64
cs = Cs(CS_ARCH_X86, CS_MODE_64)

# Code to disassemble (machine bytes)
CODE = b"\x55\x48\x8b\x05\xb8\x13\x00\x00"

# Disassemble the code
for insn in cs.disasm(CODE, 0x1000):
    print(f"0x{insn.address:x}:\t{insn.mnemonic}\t{insn.op_str}")
```

For more detailed instruction information, you can enable detail mode:

```python
cs.detail = True
for insn in cs.disasm(CODE, 0x1000):
    # Access architecture-specific details
    if len(insn.operands) > 0:
        print(f"Instruction {insn.mnemonic} has {len(insn.operands)} operands")
```

Sources: [bindings/python/capstone/__init__.py:440-497](), [bindings/python/capstone/__init__.py:790-841]()

## Java Bindings

The Java bindings provide a Java interface to Capstone via JNI (Java Native Interface). They include a main `Capstone` class and architecture-specific constant files. For details, see [Java Bindings](#4.2).

### Structure

```mermaid
graph TD
    A["Java Application"] --> B["capstone.Capstone Class"]
    B --> C["JNI Interface"]
    C --> D["Native Capstone Library"]

    B --> E["CsInsn Class"]
    B --> F["OpInfo Interface"]

    G["Architecture-specific Classes"] --> F
    G --> H["Arm Class"]
    G --> I["X86 Class"]
    G --> J["Other Arch Classes"]

    K["Constant Classes"] --> L["Arm_const Class"]
    K --> M["X86_const Class"]
    K --> N["Other Const Classes"]
```

Sources: [bindings/java/capstone/Capstone.java](), [bindings/java/capstone/Arm_const.java]()

### Key Components

- `Capstone`: Main class representing a Capstone instance with methods to open, close, and disassemble code [bindings/java/capstone/Capstone.java:440-549]()
- `CsInsn`: Class representing a disassembled instruction
- `OpInfo`: Interface for architecture-specific operand information

### Using the Java Bindings

```java
import capstone.Capstone;
import static capstone.Capstone.*;

public class Example {
    public static void main(String[] args) {
        // Create a Capstone instance for x86-64
        Capstone cs = new Capstone(CS_ARCH_X86, CS_MODE_64);

        // Code to disassemble
        byte[] CODE = {0x55, 0x48, (byte)0x8b, 0x05, (byte)0xb8, 0x13, 0x00, 0x00};

        // Disassemble the code
        CsInsn[] insns = cs.disasm(CODE, 0x1000);
        for (CsInsn insn : insns) {
            System.out.printf("0x%x:\t%s\t%s\n",
                insn.address, insn.mnemonic, insn.opStr);
        }

        // Close the Capstone instance
        cs.close();
    }
}
```

Sources: [bindings/java/capstone/Capstone.java:440-549]()

## OCaml Bindings

Capstone provides OCaml bindings for functional programming language enthusiasts. The OCaml bindings consist of architecture-specific constant modules (such as `arm_const.ml` and `ppc_const.ml`) and a main binding module. For details on OCaml and other bindings, see [Other Bindings](#4.3).

Sources: [bindings/ocaml/arm_const.ml](), [bindings/ocaml/m68k_const.ml]()

## Constants Generation System

Capstone uses an automated system to generate architecture-specific constants for all language bindings. The `const_generator.py` script reads Capstone header files and generates language-specific constant files. This process is crucial for maintaining consistency and up-to-date constant definitions across all supported languages.

```mermaid
graph TD
    A["C Header Files (e.g., include/capstone/arm.h)"] --> B["const_generator.py"]
    B --> |"Language Templates (e.g., template['python'])"| C["Generated Constant Files"]
    C --> D["Python Constants (e.g., python/capstone/arm_const.py)"]
    C --> E["Java Constants (e.g., java/capstone/Arm_const.java)"]
    C --> F["OCaml Constants (e.g., ocaml/arm_const.ml)"]

    D --> G["arm_const.py"]
    D --> H["x86_const.py"]
    D --> I["..."]

    E --> J["Arm_const.java"]
    E --> K["X86_const.java"]
    E --> L["..."]

    F --> M["arm_const.ml"]
    F --> N["m68k_const.ml"]
    F --> O["..."]
```

This approach ensures that all language bindings have consistent constant definitions, and that they stay in sync with the core C library when new architectures or instructions are added. The `const_generator.py` script iterates through the C header files specified in its `include` list and applies language-specific templates to generate the corresponding constant files [bindings/const_generator.py:138-148]().

Sources: [bindings/const_generator.py:1-338](), [bindings/const_generator.py:9-11](), [bindings/const_generator.py:138-148]()

## Setup and Installation

### Python Bindings Installation

Python bindings are available on PyPI and can be installed via pip:

```
pip install capstone
```

For development or custom builds, you can build from source:

```
cd bindings/python
python setup.py build
python setup.py install
```

The Python binding setup script (`setup.py`) handles downloading or building the native Capstone library if needed [bindings/python/setup.py:182-211]().

Sources: [bindings/python/setup.py:182-211]()

### Java Bindings Installation

The Java bindings require the native Capstone library to be available on your system. The binding JAR file needs to be in your classpath, and the native library in your Java library path.

### OCaml Bindings Installation

The OCaml bindings can be installed via OPAM, the OCaml package manager, or built from source.

## Implementation Details

### Dynamic Library Loading

Both Python and Java bindings dynamically load the Capstone native library at runtime:

- Python uses `ctypes` to load the library and call native functions [bindings/python/capstone/__init__.py:491-550]()
- Java uses JNI (Java Native Interface) to communicate with the native library [bindings/java/capstone/Capstone.java:296-318]()

Sources: [bindings/python/capstone/__init__.py:491-550](), [bindings/java/capstone/Capstone.java:296-318]()

### Memory Management

The bindings handle memory management differently:

- Python bindings use Python's garbage collection and context managers
- Java bindings require explicit calls to `close()` to free resources
- OCaml bindings leverage OCaml's garbage collection

### Version Checking

All bindings perform version checking to ensure compatibility between the binding and the native library:

```python
# Python version checking
def cs_version():
    major = ctypes.c_int()
    minor = ctypes.c_int()
    combined = _cs.cs_version(ctypes.byref(major), ctypes.byref(minor))
    return (major.value, minor.value, combined)
```

```java
// Java version checking
int coreVersion = cs.cs_version(null, null);
int bindingVersion = (CS_API_MAJOR << 8) + CS_API_MINOR;
if (coreVersion != bindingVersion) {
    throw new RuntimeException("Different API version between core " + coreVersion +
            " & binding " + bindingVersion + " (CS_ERR_VERSION)");
}
```

Sources: [bindings/python/capstone/__init__.py:683-687](), [bindings/java/capstone/Capstone.java:442-447]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/java/capstone/Mips_const.java](bindings/java/capstone/Mips_const.java)
- [bindings/java/capstone/X86_const.java](bindings/java/capstone/X86_const.java)
- [bindings/ocaml/mips_const.ml](bindings/ocaml/mips_const.ml)
- [bindings/ocaml/x86_const.ml](bindings/ocaml/x86_const.ml)
- [bindings/python/.gitignore](bindings/python/.gitignore)
- [bindings/python/LICENSE.TXT](bindings/python/LICENSE.TXT)
- [bindings/python/MANIFEST.in](bindings/python/MANIFEST.in)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [bindings/python/capstone/arm.py](bindings/python/capstone/arm.py)
- [bindings/python/capstone/arm64.py](bindings/python/capstone/arm64.py)
- [bindings/python/capstone/mips.py](bindings/python/capstone/mips.py)
- [bindings/python/capstone/mips_const.py](bindings/python/capstone/mips_const.py)
- [bindings/python/capstone/ppc.py](bindings/python/capstone/ppc.py)
- [bindings/python/capstone/sparc.py](bindings/python/capstone/sparc.py)
- [bindings/python/capstone/systemz.py](bindings/python/capstone/systemz.py)
- [bindings/python/capstone/x86.py](bindings/python/capstone/x86.py)
- [bindings/python/capstone/x86_const.py](bindings/python/capstone/x86_const.py)
- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/python/tests/test_compatibility_layer.py](bindings/python/tests/test_compatibility_layer.py)
- [bindings/python/tests/test_customized_mnem.py](bindings/python/tests/test_customized_mnem.py)
- [bindings/python/tests/test_iter.py](bindings/python/tests/test_iter.py)
- [bindings/python/tests/test_lite.py](bindings/python/tests/test_lite.py)
- [bindings/python/tests/test_skipdata.py](bindings/python/tests/test_skipdata.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [include/capstone/x86.h](include/capstone/x86.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



This document provides comprehensive information about the Python bindings for the Capstone disassembly engine. These bindings allow Python applications to use Capstone's powerful multi-architecture disassembly capabilities through a Pythonic interface.

## Overview

The Python bindings wrap the Capstone C library, exposing its functionality through idiomatic Python classes and methods. They support all architectures and features available in the core library while handling memory management and providing additional conveniences for Python developers.

Sources: [bindings/python/capstone/__init__.py:1-4]()

## Architecture of the Python Bindings

```mermaid
graph TD
    A["Python Application"] --> B["Python Bindings API"]
    B --> C["ctypes Interface Layer"]
    C --> D["Capstone C Library"]
    
    subgraph "Python Bindings"
        B1["Cs Class"]
        B2["CsInsn Class"] 
        B3["Helper Functions"]
        B4["Constants & Enums"]
        B5["Architecture-specific Modules"]
    end
    
    B --- B1
    B --- B2
    B --- B3
    B --- B4
    B --- B5
    
    C1["_cs_insn Structure"]
    C2["_cs_detail Structure"]
    C3["Function Prototypes"]
    
    C --- C1
    C --- C2
    C --- C3
```

The Python bindings use a layered architecture:

1. A high-level API layer that provides Pythonic interfaces (`Cs`, `CsInsn` classes)
2. A ctypes interface layer that maps to the Capstone C library
3. Architecture-specific modules that provide access to details for each supported CPU architecture

Sources: [bindings/python/capstone/__init__.py:571-610](), [bindings/python/capstone/__init__.py:647-671]()

## Key Components

```mermaid
classDiagram
    class Cs {
        +disasm(code, address, count)
        +disasm_lite(code, address, count)
        +option(type, value)
        +close()
        +detail
        +syntax
    }
    
    class CsInsn {
        +id
        +address
        +size
        +bytes
        +mnemonic
        +op_str
        +regs_read
        +regs_write
        +groups
        +operands
        +reg_name(reg_id)
        +group_name(group_id)
        +group(group_id)
    }
    
    class CsError {
        +errno
        +__str__()
    }
    
    Cs --> CsInsn : creates
    Cs --> CsError : raises
```

### The `Cs` Class

The `Cs` class is the primary interface for disassembling code. It is initialized with the target architecture and mode.

```python
from capstone import *

# Initialize for X86 architecture in 64-bit mode
md = Cs(CS_ARCH_X86, CS_MODE_64)

# Disassemble code
for insn in md.disasm(b"\x55\x48\x8b\x05\xb8\x13\x00\x00", 0x1000):
    print("0x%x:\t%s\t%s" % (insn.address, insn.mnemonic, insn.op_str))
```

Sources: [bindings/python/capstone/__init__.py:790-1032]()

### The `CsInsn` Class

The `CsInsn` class represents a disassembled instruction, providing access to all its details:

```python
# Enable detailed mode for more information
md.detail = True

for insn in md.disasm(code, 0x1000):
    # Basic information available for all instructions
    print("ID: %d, Address: 0x%x" % (insn.id, insn.address))
    print("Mnemonic: %s, Operands: %s" % (insn.mnemonic, insn.op_str))
    
    # Detailed information (available when detail=True)
    if len(insn.regs_read) > 0:
        print("Registers read:", end=" ")
        for reg in insn.regs_read:
            print(insn.reg_name(reg), end=" ")
        print()
```

Sources: [bindings/python/capstone/__init__.py:790-1032]()

## Installation

### Using pip

```bash
pip install capstone
```

### Building from Source

```bash
git clone https://github.com/capstone-engine/capstone.git
cd capstone/bindings/python
python setup.py install
```

The Python bindings support Python 3.8 and later versions.

Sources: [bindings/python/setup.py:193-202]()

## Library Loading Mechanism

The Python bindings attempt to load the Capstone C library using several search strategies:

1. Check the `LIBCAPSTONE_PATH` environment variable
2. Look in the `lib` directory within the `capstone` package
3. Use standard library loading mechanisms
4. Check some platform-specific default locations

The library name is platform-dependent:
- Windows: `capstone.dll`
- macOS: `libcapstone.dylib`
- Linux and others: `libcapstone.so`

Sources: [bindings/python/capstone/__init__.py:506-550]()

## Basic Usage Patterns

### Simple Disassembly

```python
from capstone import *

md = Cs(CS_ARCH_X86, CS_MODE_32)
CODE = b"\x55\x48\x8b\x05\xb8\x13\x00\x00"

for insn in md.disasm(CODE, 0x1000):
    print("0x%x:\t%s\t%s" % (insn.address, insn.mnemonic, insn.op_str))
```

### Lightweight Disassembly

For faster disassembly with reduced memory usage:

```python
for address, size, mnemonic, op_str in md.disasm_lite(CODE, 0x1000):
    print("0x%x:\t%s\t%s" % (address, mnemonic, op_str))
```

### Quick Disassembly Functions

For one-off disassembly without creating a persistent `Cs` instance:

```python
# Full details
for insn in cs_disasm_quick(CS_ARCH_X86, CS_MODE_32, CODE, 0x1000):
    print("0x%x:\t%s\t%s" % (insn.address, insn.mnemonic, insn.op_str))

# Lightweight version
for address, size, mnemonic, op_str in cs_disasm_lite(CS_ARCH_X86, CS_MODE_32, CODE, 0x1000):
    print("0x%x:\t%s\t%s" % (address, mnemonic, op_str))
```

Sources: [bindings/python/capstone/__init__.py:709-782]()

## Detailed Mode and Architecture-Specific Information

When `detail` mode is enabled, you can access architecture-specific information about instructions:

```python
md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True

for insn in md.disasm(CODE, 0x1000):
    # Check instruction groups
    if insn.group(CS_GRP_JUMP):
        print("This instruction is a jump")
    
    # Access architecture-specific operands
    for op in insn.operands:
        if op.type == X86_OP_REG:
            print("Register: %s" % insn.reg_name(op.reg))
        elif op.type == X86_OP_IMM:
            print("Immediate: 0x%x" % op.imm)
        elif op.type == X86_OP_MEM:
            print("Memory reference:")
            if op.mem.base != 0:
                print("  Base: %s" % insn.reg_name(op.mem.base))
            if op.mem.index != 0:
                print("  Index: %s" % insn.reg_name(op.mem.index))
            if op.mem.disp != 0:
                print("  Displacement: 0x%x" % op.mem.disp)
```

Each architecture has its own module with specific structures for its operands and other details:

| Architecture | Module | Main Structure |
|--------------|--------|----------------|
| X86 | x86.py | CsX86, X86Op |
| ARM | arm.py | CsArm, ArmOp |
| MIPS | mips.py | CsMips, MipsOp |
| PowerPC | ppc.py | CsPpc, PpcOp |
| AArch64 | arm64.py | CsArm64, Arm64Op |
| SystemZ | systemz.py | CsSystemZ, SystemZOp |
| SPARC | sparc.py | CsSparc, SparcOp |

Sources: [bindings/python/capstone/x86.py:8-97](), [bindings/python/capstone/arm.py:8-108](), [bindings/python/capstone/mips.py:8-51](), [bindings/python/capstone/ppc.py:8-63](), [bindings/python/capstone/arm64.py:8-108](), [bindings/python/capstone/systemz.py:8-63](), [bindings/python/capstone/sparc.py:8-51]()

## Configuration Options

The Python bindings support various configuration options:

```python
# Set assembly syntax (for X86)
md.syntax = CS_OPT_SYNTAX_INTEL  # or CS_OPT_SYNTAX_ATT

# Enable/disable detailed mode
md.detail = True  # or False

# Change mode at runtime
md.mode = CS_MODE_32  # or CS_MODE_64, etc.
```

Sources: [bindings/python/capstone/__init__.py:396-460]()

## Error Handling

The Python bindings use exceptions for error handling:

```python
from capstone import *

try:
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    # ... operations ...
except CsError as e:
    print("Error: %s" % e)
```

Sources: [bindings/python/capstone/__init__.py:674-679]()

## Supported Architectures

The Python bindings support all architectures available in the Capstone core:

| Architecture | Constant | Description |
|--------------|----------|-------------|
| X86 | CS_ARCH_X86 | x86 and x86-64 |
| ARM | CS_ARCH_ARM | ARM |
| ARM64 | CS_ARCH_AARCH64 | ARMv8/AArch64 |
| MIPS | CS_ARCH_MIPS | MIPS |
| PowerPC | CS_ARCH_PPC | PowerPC |
| SPARC | CS_ARCH_SPARC | SPARC |
| SystemZ | CS_ARCH_SYSTEMZ | SystemZ |
| XCore | CS_ARCH_XCORE | XCore |
| M68K | CS_ARCH_M68K | M68K |
| TMS320C64X | CS_ARCH_TMS320C64X | TMS320C64X |
| M680X | CS_ARCH_M680X | M680X |
| EVM | CS_ARCH_EVM | Ethereum Virtual Machine |
| MOS65XX | CS_ARCH_MOS65XX | MOS 65xx family |
| WASM | CS_ARCH_WASM | WebAssembly |
| BPF | CS_ARCH_BPF | Berkeley Packet Filter |
| RISCV | CS_ARCH_RISCV | RISC-V |
| SH | CS_ARCH_SH | SuperH |
| TRICORE | CS_ARCH_TRICORE | TriCore |
| ALPHA | CS_ARCH_ALPHA | Alpha |
| HPPA | CS_ARCH_HPPA | HP PA-RISC |
| LOONGARCH | CS_ARCH_LOONGARCH | LoongArch |
| XTENSA | CS_ARCH_XTENSA | Xtensa |
| ARC | CS_ARCH_ARC | ARC |

Each architecture also has associated mode constants for configuring specific variants:

```python
# ARM with Thumb mode
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

# MIPS64 big-endian
md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS64 | CS_MODE_BIG_ENDIAN)
```

Sources: [bindings/python/capstone/__init__.py:19-218](), [include/capstone/capstone.h:93-125](), [include/capstone/capstone.h:144-400]()

## Versioning and Compatibility

The Python bindings check for version compatibility with the Capstone C library:

```python
# Get the version of the Capstone core
major, minor, combined = cs_version()
print("Capstone version: %d.%d" % (major, minor))

# Get the version of the Python bindings
major, minor, combined = version_bind()
print("Bindings version: %d.%d" % (major, minor))
```

Sources: [bindings/python/capstone/__init__.py:682-692]()

## Memory Management

While the Python bindings automatically handle most memory management, it's good practice to explicitly free resources when done:

```python
# Close the disassembler to free resources
md.close()
```

Sources: [bindings/python/capstone/__init__.py:790-1032]()

## Build System (`setup.py`)

The Python bindings use `setuptools` with a custom `setup.py` script to manage the build process. This script handles compiling the Capstone C library if prebuilt binaries are not available.

```mermaid
graph TD
    A["`python setup.py install`"] --> B["`CustomBuild.run()`"]
    B --> C{"`LIBCAPSTONE_PATH` set?"}
    C -- Yes --> D["Skip C extensions build"]
    C -- No --> E["`build_libraries()`"]
    E --> F["`clean_bins()`"]
    E --> G["Create `HEADERS_DIR`, `LIBS_DIR`"]
    E --> H{"Prebuilt libs exist?"}
    H -- Yes --> I["Copy prebuilt libs"]
    H -- No --> J["Configure CMake (`cmake_args`)"]
    J --> K["Build Capstone C library (`cmake_build`)"]
    K --> L["Copy `libcapstone.so` (or equivalent) to `LIBS_DIR`"]
    F & G & I & L --> M["`super().run()` (standard Python build)"]
```

The `setup.py` script performs the following key steps:
1. **Version Parsing**: Extracts Capstone version information from `pkgconfig.mk` [bindings/python/setup.py:26-53]().
2. **Library File Naming**: Determines the platform-specific library file name (e.g., `libcapstone.so`, `capstone.dll`) [bindings/python/setup.py:55-63]().
3. **`CustomSDist`**: For source distributions, it copies C sources into a `src/` directory within the Python package [bindings/python/setup.py:166-170]().
4. **`CustomBuild`**:
    - If the `LIBCAPSTONE_PATH` environment variable is set, it skips building the C extensions [bindings/python/setup.py:175-177]().
    - Otherwise, it calls `build_libraries()` [bindings/python/setup.py:178-179]().
5. **`build_libraries()`**:
    - Cleans previous build artifacts [bindings/python/setup.py:112]().
    - Creates `capstone/lib` and `capstone/include` directories [bindings/python/setup.py:113-114]().
    - Copies public headers from the Capstone C source tree [bindings/python/setup.py:117]().
    - Checks for prebuilt libraries in `prebuilt/` and uses them if available [bindings/python/setup.py:120-123]().
    - If no prebuilt libraries, it configures and builds the Capstone C library using CMake:
        - Sets `CAPSTONE_BUILD_SHARED_LIBS=ON` and `CAPSTONE_BUILD_STATIC_LIBS=OFF` [bindings/python/setup.py:132-133]().
        - Configures build type (Debug/Release) [bindings/python/setup.py:130, 154]().
        - Executes `cmake` to configure and build the library [bindings/python/setup.py:159-160]().
    - Copies the built shared library to `capstone/lib` [bindings/python/setup.py:162]().

Sources: [bindings/python/setup.py:1-208](), [CMakeLists.txt:70-71]()

## Testing

The Python bindings include a test suite to ensure correctness and compatibility. These tests cover various aspects of the API, including basic disassembly, detailed mode, option handling, and architecture-specific features.

Key test files include:
- `test_lite.py`: Tests the `cs_disasm_lite` function for lightweight disassembly [bindings/python/tests/test_lite.py]().
- `test_iter.py`: Tests the iterator-based disassembly [bindings/python/tests/test_iter.py]().
- `test_customized_mnem.py`: Verifies support for customized instruction mnemonics [bindings/python/tests/test_customized_mnem.py]().
- `test_skipdata.py`: Tests the `CS_OPT_SKIPDATA` option [bindings/python/tests/test_skipdata.py]().
- `test_compatibility_layer.py`: Ensures backward compatibility for older API usage [bindings/python/tests/test_compatibility_layer.py]().

These tests are typically run as part of the continuous integration (CI) process and can be executed locally to verify changes.

Sources: [bindings/python/tests/test_lite.py](), [bindings/python/tests/test_iter.py](), [bindings/python/tests/test_customized_mnem.py](), [bindings/python/tests/test_skipdata.py](), [bindings/python/tests/test_compatibility_layer.py]()

## Comparison with Java Bindings

For users familiar with the Java bindings (see [Java Bindings](#4.2)), here's a comparison:

| Feature | Python Bindings | Java Bindings |
|---------|-----------------|---------------|
| Core Classes | `Cs`, `CsInsn` | `Capstone`, `CsInsn` |
| Initialization | `md = Cs(arch, mode)` | `md = new Capstone(arch, mode)` |
| Disassembly | `md.disasm(code, address)` | `md.disasm(code, address)` |
| Error Handling | `CsError` exception | Return values and `errno()` |

Sources: [bindings/python/capstone/__init__.py:790-1032](), [bindings/java/capstone/X86_const.java:1-1000]()

## Conclusion

The Python bindings provide a powerful, flexible, and Pythonic interface to the Capstone disassembly engine. They support all the features and architectures of the core library while providing the ease of use expected in Python code.

---

# Page: Java Bindings

# Java Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/java/Makefile](bindings/java/Makefile)
- [bindings/java/TestArm.java](bindings/java/TestArm.java)
- [bindings/java/TestArm64.java](bindings/java/TestArm64.java)
- [bindings/java/TestBasic.java](bindings/java/TestBasic.java)
- [bindings/java/TestMips.java](bindings/java/TestMips.java)
- [bindings/java/TestPpc.java](bindings/java/TestPpc.java)
- [bindings/java/TestSparc.java](bindings/java/TestSparc.java)
- [bindings/java/TestSystemz.java](bindings/java/TestSystemz.java)
- [bindings/java/TestX86.java](bindings/java/TestX86.java)
- [bindings/java/TestXcore.java](bindings/java/TestXcore.java)
- [bindings/java/capstone/Arm.java](bindings/java/capstone/Arm.java)
- [bindings/java/capstone/Arm64.java](bindings/java/capstone/Arm64.java)
- [bindings/java/capstone/Capstone.java](bindings/java/capstone/Capstone.java)
- [bindings/java/capstone/Mips.java](bindings/java/capstone/Mips.java)
- [bindings/java/capstone/Systemz.java](bindings/java/capstone/Systemz.java)
- [bindings/java/capstone/X86.java](bindings/java/capstone/X86.java)
- [bindings/java/run.sh](bindings/java/run.sh)
- [bindings/ocaml/Makefile](bindings/ocaml/Makefile)
- [bindings/ocaml/arm.ml](bindings/ocaml/arm.ml)
- [bindings/ocaml/capstone.ml](bindings/ocaml/capstone.ml)
- [bindings/ocaml/ocaml.c](bindings/ocaml/ocaml.c)
- [bindings/ocaml/test_arm.ml](bindings/ocaml/test_arm.ml)
- [bindings/ocaml/test_arm64.ml](bindings/ocaml/test_arm64.ml)
- [bindings/ocaml/test_detail.ml](bindings/ocaml/test_detail.ml)
- [bindings/ocaml/test_mips.ml](bindings/ocaml/test_mips.ml)
- [bindings/ocaml/test_ppc.ml](bindings/ocaml/test_ppc.ml)
- [bindings/ocaml/test_sparc.ml](bindings/ocaml/test_sparc.ml)
- [bindings/ocaml/test_systemz.ml](bindings/ocaml/test_systemz.ml)
- [bindings/ocaml/test_x86.ml](bindings/ocaml/test_x86.ml)
- [bindings/ocaml/test_xcore.ml](bindings/ocaml/test_xcore.ml)

</details>



## Purpose and Scope

This document provides detailed information about the Java bindings for the Capstone disassembly engine. These bindings allow Java applications to use Capstone's powerful disassembly capabilities across multiple CPU architectures. The document covers the architecture of the Java bindings, their implementation, usage patterns, and integration with the native Capstone engine.

For information on other language bindings, see [Language Bindings](#4) or [Python Bindings](#4.1).

## Java Binding Architecture

The Java bindings for Capstone follow a layered architecture that bridges the gap between Java applications and the native Capstone engine through JNA (Java Native Access). JNA is used instead of JNI (Java Native Interface) to simplify the interaction with native libraries by avoiding the need for handwritten JNI code.

### Architecture Overview

```mermaid
graph TD
    A["Java Application"] --> B["Java Binding Layer (JNA)"]
    B --> C["Native Capstone Library (libcapstone.so/.dylib/.dll)"]
    
    C --> D["Capstone C Engine"]
    D --> E["Architecture Modules"]
    E --> E1["X86"]
    E --> E2["ARM"]
    E --> E3["AArch64"]
    E --> E4["MIPS"]
    E --> E5["PPC"]
    E --> E6["Other Architectures"]
    
    B --> F["Java Classes"]
    F --> F1["Capstone.java"]
    F --> F2["CsInsn Class"]
    F --> F3["Architecture-Specific Classes (X86.java, Arm.java, etc.)"]
    F --> F4["Constants Classes (X86_const.java, Arm_const.java, etc.)"]
```

Sources: [bindings/java/capstone/Capstone.java:1-500](), [bindings/java/capstone/X86.java:1-165](), [bindings/java/capstone/Arm.java:1-153](), [bindings/java/capstone/Arm64.java:1-127]()

### Core Components

The Java bindings consist of several key components:

1.  **Core Classes**:
    *   `Capstone` [bindings/java/capstone/Capstone.java:22-500](): Main class for initializing and using the disassembly engine. It defines the `CS` interface [bindings/java/capstone/Capstone.java:220-240]() which maps to the native Capstone C functions.
    *   `CsInsn` [bindings/java/capstone/Capstone.java:98-214](): Represents a disassembled instruction, encapsulating common instruction fields and providing access to architecture-specific details.
    *   `_cs_insn` [bindings/java/capstone/Capstone.java:41-75]() and `_cs_detail` [bindings/java/capstone/Capstone.java:77-96](): JNA `Structure` mappings for the native `cs_insn` and `cs_detail` structures.

2.  **Architecture-Specific Classes**:
    *   `X86` [bindings/java/capstone/X86.java:12-165](), `Arm` [bindings/java/capstone/Arm.java:14-153](), `Arm64` [bindings/java/capstone/Arm64.java:15-127](), etc.: These classes define the Java-side structures for architecture-specific instruction details and operands. They contain `OpInfo` classes (e.g., `X86.OpInfo` [bindings/java/capstone/X86.java:117-163]()) that mirror the native `cs_arch` union members.
    *   `UnionArch` [bindings/java/capstone/Capstone.java:27-39](): A JNA `Union` within `_cs_detail` [bindings/java/capstone/Capstone.java:90]() that allows dynamically accessing the correct architecture-specific `UnionOpInfo` structure.

3.  **Architecture-Specific Constants**:
    *   Auto-generated constant classes for each supported architecture (e.g., `X86_const`, `Arm_const`): These define architecture-specific registers, instructions, and other constants.

4.  **JNA Integration**:
    *   The `com.sun.jna.Library` [bindings/java/capstone/Capstone.java:6]() and `com.sun.jna.Structure` [bindings/java/capstone/Capstone.java:12]() interfaces are used to directly map C functions and data structures to Java, eliminating the need for manual JNI code.

### Disassembly Workflow

```mermaid
sequenceDiagram
    participant App as "Java Application"
    participant CapstoneJava as "Capstone.java"
    participant ArchSpecificJava as "X86.java, Arm.java, etc."
    participant JNA as "JNA Library"
    participant NativeCS as "Native Capstone Library"
    
    App->>CapstoneJava: "new Capstone(arch, mode)"
    CapstoneJava->>JNA: "Native.load(libName, CS.class)"
    JNA-->>CapstoneJava: "CS instance (native function mappings)"
    
    App->>CapstoneJava: "setDetail(CS_OPT_ON)"
    CapstoneJava->>NativeCS: "cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON)"
    
    App->>CapstoneJava: "disasm(code, address)"
    CapstoneJava->>NativeCS: "cs_disasm(handle, code, code_len, address, 0, &insn_ptr)"
    NativeCS-->>CapstoneJava: "Pointer to _cs_insn array"
    
    loop For each native instruction
        CapstoneJava->>CapstoneJava: "new _cs_insn(pointer)"
        CapstoneJava->>CapstoneJava: "new CsInsn(_cs_insn, arch, ...)"
        alt If detail mode is ON
            CapstoneJava->>ArchSpecificJava: "getOptInfo(_cs_detail)"
            ArchSpecificJava->>ArchSpecificJava: "setType(UnionOpInfo.class)"
            ArchSpecificJava->>ArchSpecificJava: "new OpInfo(UnionOpInfo)"
        end
    end
    CapstoneJava-->>App: "CsInsn[] array"
    
    App->>CapstoneJava: "close()"
    CapstoneJava->>NativeCS: "cs_close(handle)"
```

Sources: [bindings/java/capstone/Capstone.java:220-240](), [bindings/java/capstone/Capstone.java:250-259](), [bindings/java/capstone/Capstone.java:124-158](), [bindings/java/capstone/Capstone.java:161-214]()

## Constants Generation

The Capstone Java bindings include automatically generated constant classes for each supported architecture. These constants provide access to architecture-specific values such as register IDs, instruction IDs, and operand types.

### Generation Process

The constants are generated using the `const_generator.py` script, which processes the C header files in the Capstone include directory and generates corresponding Java constant files.

```mermaid
flowchart TD
    A["C Header Files<br>(include/capstone/*)"] --> B["const_generator.py"]
    B --> C["Java Constants Files<br>(*.java)"]
    
    subgraph "Input Headers"
        A1["x86.h"]
        A2["arm.h"]
        A3["mips.h"]
        A4["ppc.h"]
        A5["Other Headers"]
    end
    
    subgraph "Output Constants"
        C1["X86_const.java"]
        C2["Arm_const.java"]
        C3["Mips_const.java"]
        C4["Ppc_const.java"]
        C5["Other Constants"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    A5 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
```

Sources: [bindings/const_generator.py:1-338]()

The generator script uses templates to define the format of the generated Java files:

```
'java': {
    'header': "// For Capstone Engine. AUTO-GENERATED FILE, DO NOT EDIT\npackage capstone;\n\npublic class %s_const {\n",
    'footer': "}",
    'line_format': '\tpublic static final int %s = %s;\n',
    'out_file': './java/capstone/%s_const.java',
    # prefixes for constant filenames of all archs - case sensitive
    'arm.h': 'Arm',
    'm68k.h': 'M68k',
    'mips.h': 'Mips',
    'x86.h': 'X86',
    'ppc.h': 'Ppc',
    ...
}
```

Sources: [bindings/const_generator.py:13-34]()

### Constants Structure

Each architecture has its own constants class with a standardized naming convention:

| Architecture | Constants Class |
|--------------|----------------|
| x86          | X86_const      |
| ARM          | Arm_const      |
| MIPS         | Mips_const     |
| PowerPC      | Ppc_const      |
| ...          | ...            |

Each constants class follows this pattern:

```java
// For Capstone Engine. AUTO-GENERATED FILE, DO NOT EDIT
package capstone;

public class X86_const {
    public static final int X86_REG_INVALID = 0;
    public static final int X86_REG_AH = 1;
    public static final int X86_REG_AL = 2;
    // ... more constants
}
```

Sources: [bindings/java/capstone/X86_const.java:1-1457](), [bindings/const_generator.py:13-34]()

## Architecture-Specific Classes

The Java bindings provide dedicated classes for each supported architecture to encapsulate their unique instruction details and operand types. These classes mirror the structures defined in the native Capstone C library.

### `X86.java`

The `X86.java` class [bindings/java/capstone/X86.java:1-165]() defines structures specific to the X86 architecture:

*   `MemType` [bindings/java/capstone/X86.java:16-27](): Represents memory operands, including segment, base, index, scale, and displacement.
*   `Encoding` [bindings/java/capstone/X86.java:29-40](): Provides encoding-related information such as ModR/M, displacement, and immediate offsets and sizes.
*   `OpValue` [bindings/java/capstone/X86.java:42-51](): A JNA `Union` to hold the value of an operand, which can be a register, immediate, or memory type.
*   `Operand` [bindings/java/capstone/X86.java:53-78](): Represents a single X86 operand, including its type, value, size, access, AVX broadcast type, and zero opmask flag. The `read()` method [bindings/java/capstone/X86.java:61-72]() dynamically sets the type of the `OpValue` union based on the operand type.
*   `UnionOpInfo` [bindings/java/capstone/X86.java:80-115](): A JNA `Union` that maps to the native `cs_x86` structure, containing X86-specific instruction details like prefixes, opcode, REX byte, ModR/M, SIB, displacement, condition codes, EFLAGS, and an array of `Operand` objects.
*   `OpInfo` [bindings/java/capstone/X86.java:117-163](): A Java class that wraps `UnionOpInfo` for easier access to X86 instruction details.

### `Arm.java`

The `Arm.java` class [bindings/java/capstone/Arm.java:1-153]() defines structures specific to the ARM architecture:

*   `MemType` [bindings/java/capstone/Arm.java:16-27](): Represents ARM memory operands, including base, index, scale, displacement, and left shift.
*   `OpValue` [bindings/java/capstone/Arm.java:29-40](): A JNA `Union` for ARM operand values, which can be a register, immediate, floating-point, memory, or setend type.
*   `OpShift` [bindings/java/capstone/Arm.java:42-50](): Describes shift operations for ARM operands.
*   `Operand` [bindings/java/capstone/Arm.java:52-85](): Represents a single ARM operand, including vector index, shift details, type, value, subtracted flag, access, and NEON lane. The `read()` method [bindings/java/capstone/Arm.java:61-79]() handles dynamic typing for `OpValue`.
*   `UnionOpInfo` [bindings/java/capstone/Arm.java:87-126](): A JNA `Union` mapping to the native `cs_arm` structure, containing ARM-specific details like usermode, vector size/data, CPS mode/flag, condition code, update flags, writeback, memory barrier, and an array of `Operand` objects.
*   `OpInfo` [bindings/java/capstone/Arm.java:128-152](): A Java class that wraps `UnionOpInfo` for convenient access to ARM instruction details.

### `Arm64.java`

The `Arm64.java` class [bindings/java/capstone/Arm64.java:1-127]() defines structures specific to the AArch64 (ARM64) architecture:

*   `MemType` [bindings/java/capstone/Arm64.java:16-25](): Represents AArch64 memory operands, including base, index, and displacement.
*   `OpValue` [bindings/java/capstone/Arm64.java:27-40](): A JNA `Union` for AArch64 operand values, which can be a register, immediate, floating-point, memory, pstate, sys, prefetch, or barrier type.
*   `OpShift` [bindings/java/capstone/Arm64.java:42-50](): Describes shift operations for AArch64 operands.
*   `Operand` [bindings/java/capstone/Arm64.java:52-83](): Represents a single AArch64 operand, including vector index, VAS (Vector Arrangement Specifier), shift details, extension, type, value, and access. The `read()` method [bindings/java/capstone/Arm64.java:62-78]() handles dynamic typing for `OpValue`.
*   `UnionOpInfo` [bindings/java/capstone/Arm64.java:86-112](): A JNA `Union` mapping to the native `cs_arm64` structure, containing AArch64-specific details like condition code, update flags, writeback, and an array of `Operand` objects.
*   `OpInfo` [bindings/java/capstone/Arm64.java:114-126](): A Java class that wraps `UnionOpInfo` for convenient access to AArch64 instruction details.

### Other Architecture-Specific Classes

Similar classes exist for other architectures like MIPS (`Mips.java` [bindings/java/capstone/Mips.java:1-127]()), PowerPC (`Ppc.java`), Sparc (`Sparc.java`), SystemZ (`Systemz.java` [bindings/java/capstone/Systemz.java:1-127]()), XCore (`Xcore.java`), and M680x (`M680x.java`). Each of these classes provides Java representations of the architecture-specific detail structures and operand types.

Sources: [bindings/java/capstone/Capstone.java:27-39](), [bindings/java/capstone/Capstone.java:161-214](), [bindings/java/capstone/X86.java:1-165](), [bindings/java/capstone/Arm.java:1-153](), [bindings/java/capstone/Arm64.java:1-127](), [bindings/java/capstone/Mips.java:1-127](), [bindings/java/capstone/Systemz.java:1-127]()

## Architecture-Specific Constants

### Register and Instruction Constants

Each architecture has its own set of constants for registers, instructions, and other architecture-specific values. These constants are used when accessing details about disassembled instructions.

#### X86 Constants

The `X86_const` class defines constants for x86 architecture, including:

*   Register IDs (e.g., `X86_REG_EAX`, `X86_REG_EBX`)
*   Instruction IDs (e.g., `X86_INS_MOV`, `X86_INS_ADD`)
*   Operand types (e.g., `X86_OP_REG`, `X86_OP_IMM`, `X86_OP_MEM`)
*   EFLAGS bitmasks (e.g., `X86_EFLAGS_MODIFY_AF`, `X86_EFLAGS_MODIFY_CF`)
*   And many other architecture-specific constants

Sources: [bindings/java/capstone/X86_const.java:1-1457](), [bindings/const_generator.py:13-34]()

#### ARM Constants

The `Arm_const` class defines constants for ARM architecture, including:

*   Register IDs (e.g., `ARM_REG_R0`, `ARM_REG_PC`)
*   Instruction IDs (e.g., `ARM_INS_ADD`, `ARM_INS_MOV`)
*   Condition codes (e.g., `ARM_CC_EQ`, `ARM_CC_NE`)
*   Shift types (e.g., `ARM_SFT_ASR`, `ARM_SFT_LSL`)

Sources: [bindings/java/capstone/Arm_const.java:1-1457](), [bindings/const_generator.py:13-34]()

#### MIPS Constants

The `Mips_const` class defines constants for MIPS architecture, including:

*   Register IDs (e.g., `MIPS_REG_1`, `MIPS_REG_2`)
*   Instruction IDs
*   Operand types

Sources: [bindings/java/capstone/Mips_const.java:1-1200](), [bindings/const_generator.py:13-34]()

#### PowerPC Constants

The `Ppc_const` class defines constants for PowerPC architecture, including:

*   Register IDs (e.g., `PPC_REG_R0`, `PPC_REG_R1`)
*   Instruction IDs
*   Branch codes and hints

Sources: [bindings/java/capstone/Ppc_const.java:1-600](), [bindings/const_generator.py:13-34]()

## Usage Patterns

### Basic Disassembly

The Java bindings follow a pattern similar to other Capstone language bindings:

1.  Initialize a Capstone instance with the desired architecture and mode
2.  Disassemble code to get instruction objects
3.  Access instruction details, including architecture-specific information
4.  Close the Capstone instance when finished

```java
import capstone.Capstone;
import capstone.Capstone.CsInsn;
import static capstone.Capstone.*;
import static capstone.X86_const.*;

// Initialize Capstone instance
Capstone cs = new Capstone(CS_ARCH_X86, CS_MODE_32); // [bindings/java/TestX86.java:194]()

// Enable detailed mode for instruction details
cs.setDetail(CS_OPT_ON); // [bindings/java/TestX86.java:195]()

// Code to disassemble (x86 assembly)
byte[] code = {(byte)0x55, (byte)0x48, (byte)0x8b, (byte)0x05, 
              (byte)0xb8, (byte)0x13, (byte)0x00, (byte)0x00}; // [bindings/java/TestX86.java:25]()

// Disassemble code
CsInsn[] insns = cs.disasm(code, 0x1000); // [bindings/java/TestX86.java:129]()

// Process disassembled instructions
for (CsInsn insn : insns) { // [bindings/java/TestX86.java:131]()
    System.out.printf("0x%x:\t%s\t%s\n", 
        insn.address, insn.mnemonic, insn.opStr); // [bindings/java/TestX86.java:47]()
        
    // Access instruction details if needed
    // Example: Check if it's a MOV instruction (simplified)
    if (insn.id == X86_INS_MOV) {
        // Process MOV instruction
    }
}

// Close Capstone instance
cs.close(); // [bindings/java/TestX86.java:138]()
```

Sources: [bindings/java/TestX86.java:192-198](), [bindings/java/TestX86.java:25](), [bindings/java/TestX86.java:129-138](), [bindings/java/TestX86.java:47]()

### Accessing Architecture-Specific Details

When working with detailed instruction information, you can access architecture-specific details through the appropriate fields. The `CsInsn.operands` field [bindings/java/capstone/Capstone.java:122]() holds an `OpInfo` object, which needs to be cast to the specific architecture's `OpInfo` class (e.g., `X86.OpInfo`, `Arm.OpInfo`).

```java
// Assuming cs is initialized with CS_ARCH_X86 and detail mode is ON
// [bindings/java/TestX86.java:194-195]()
CsInsn[] insns = cs.disasm(code, 0x1000); // [bindings/java/TestX86.java:129]()

for (CsInsn insn : insns) {
    // Access X86-specific details
    X86.OpInfo operands = (X86.OpInfo)insn.operands; // [bindings/java/TestX86.java:49]()
    
    // Access operands
    if (operands.op.length != 0) { // [bindings/java/TestX86.java:117]()
        for (int i = 0; i < operands.op.length; i++) { // [bindings/java/TestX86.java:119]()
            X86.Operand op = operands.op[i]; // [bindings/java/TestX86.java:120]()
            
            if (op.type == X86_OP_REG) { // [bindings/java/TestX86.java:123]()
                // Access register operand
                int regId = op.value.reg; // [bindings/java/TestX86.java:124]()
                String regName = insn.regName(regId); // [bindings/java/TestX86.java:124]()
                System.out.printf("\t\toperands[%d].type: REG = %s\n", i, regName);
            } else if (op.type == X86_OP_IMM) { // [bindings/java/TestX86.java:125]()
                // Access immediate operand
                long imm = op.value.imm; // [bindings/java/TestX86.java:126]()
                System.out.printf("\t\toperands[%d].type: IMM = 0x%x\n", i, imm);
            } else if (op.type == X86_OP_MEM) { // [bindings/java/TestX86.java:127]()
                // Access memory operand
                X86.MemType mem = op.value.mem; // [bindings/java/TestX86.java:128]()
                // Access base, index, disp, etc.
                String base = insn.regName(mem.base); // [bindings/java/TestX86.java:129]()
                String index = insn.regName(mem.index); // [bindings/java/TestX86.java:130]()
                if (base != null)
                    System.out.printf("\t\t\toperands[%d].mem.base: REG = %s\n", i, base);
                if (index != null)
                    System.out.printf("\t\t\toperands[%d].mem.index: REG = %s\n", i, index);
                if (mem.disp != 0)
                    System.out.printf("\t\t\toperands[%d].mem.disp: 0x%x\n", i, mem.disp);
            }
        }
    }
    
    // Access other X86-specific fields
    System.out.printf("\tPrefix: %s\n", TestX86.array2hex(operands.prefix)); // [bindings/java/TestX86.java:51]()
    System.out.printf("\tOpcode: %s\n", TestX86.array2hex(operands.opcode)); // [bindings/java/TestX86.java:53]()
    System.out.printf("\trex: 0x%x\n", operands.rex); // [bindings/java/TestX86.java:56]()
    // ... and so on for other fields like modrm, sib, disp, etc.
}
```

Sources: [bindings/java/TestX86.java:49](), [bindings/java/TestX86.java:117-141](), [bindings/java/TestX86.java:51-56]()

### Testing Infrastructure

The Java bindings include a test suite to verify their functionality across different architectures and modes. The `TestBasic.java` [bindings/java/TestBasic.java:1-143]() class provides a generic testing framework, while `TestX86.java` [bindings/java/TestX86.java:1-198](), `TestArm.java` [bindings/java/TestArm.java:1-142](), `TestArm64.java` [bindings/java/TestArm64.java:1-125](), `TestMips.java` [bindings/java/TestMips.java:1-91](), `TestPpc.java` [bindings/java/TestPpc.java:1-91](), `TestSparc.java` [bindings/java/TestSparc.java:1-91](), `TestSystemz.java` [bindings/java/TestSystemz.java:1-91](), `TestXcore.java` [bindings/java/TestXcore.java:1-91](), and `TestM680x.java` provide architecture-specific tests.

The `run.sh` script [bindings/java/run.sh:1-15]() orchestrates the execution of these tests.

```bash
#!/bin/sh
# Capstone Disassembler Engine
# By Nguyen Anh Quynh <aquynh@gmail.com>, 2013

# build Capstone Java binding
make

# run test
if [ "$1" = "testbasic" ]; then
	java -classpath ".:./capstone.jar:/usr/share/java/jna.jar" TestBasic
elif [ "$1" = "arm" ]; then
	java -classpath ".:./capstone.jar:/usr/share/java/jna.jar" TestArm
# ... other architecture tests
elif [ "$1" = "x86" ]; then
	java -classpath ".:./capstone.jar:/usr/share/java/jna.jar" TestX86
# ...
fi
```

Sources: [bindings/java/run.sh:1-15]()

## Implementation of Bindings

### `Capstone.java` Main Class

The `Capstone.java` class [bindings/java/capstone/Capstone.java:22-500]() is the entry point for using the Capstone engine in Java. It handles the lifecycle of the native Capstone handle and provides methods for disassembly and configuration.

Key components and methods:

*   **JNA Interface `CS`**: This nested interface [bindings/java/capstone/Capstone.java:220-240]() extends `com.sun.jna.Library` and declares native Capstone functions like `cs_open`, `cs_close`, `cs_disasm`, `cs_option`, `cs_reg_name`, etc. JNA automatically maps these to the underlying native library.
*   **Constructor**: The constructor `Capstone(int arch, int mode)` [bindings/java/capstone/Capstone.java:242-248]() loads the native Capstone library using `Native.load()` [bindings/java/capstone/Capstone.java:243]() and initializes a Capstone handle via `cs_open` [bindings/java/capstone/Capstone.java:245]().
*   **`disasm` Method**: The `disasm(byte[] code, long address)` method [bindings/java/capstone/Capstone.java:250-259]() calls the native `cs_disasm` function. It then iterates over the returned native `_cs_insn` structures [bindings/java/capstone/Capstone.java:255-257]() and converts them into Java `CsInsn` objects.
*   **`CsInsn` Conversion**: The `CsInsn` constructor [bindings/java/capstone/Capstone.java:124-158]() populates its fields from the native `_cs_insn` structure. Crucially, it calls `getOptInfo` [bindings/java/capstone/Capstone.java:156]() to dynamically create the correct architecture-specific `OpInfo` object based on the `arch` field.
*   **`getOptInfo` Method**: This method [bindings/java/capstone/Capstone.java:161-214]() uses a `switch` statement on the architecture type (`this.arch`) to set the correct type for the `UnionArch` [bindings/java/capstone/Capstone.java:166-209]() within `_cs_detail` and then instantiates the corresponding architecture-specific `OpInfo` class (e.g., `Arm.OpInfo`, `X86.OpInfo`).
*   **`setDetail`, `setSyntax`, `setOption` Methods**: These methods [bindings/java/capstone/Capstone.java:261-279]() wrap the native `cs_option` function to configure the disassembler.
*   **`regName`, `insnName`, `groupName` Methods**: These methods [bindings/java/capstone/Capstone.java:281-295]() provide convenient access to the native functions for retrieving human-readable names for registers, instructions, and groups.
*   **`close` Method**: The `close()` method [bindings/java/capstone/Capstone.java:297-300]() calls the native `cs_close` function to release the Capstone handle.

### JNA Structures and Unions

The Java bindings extensively use JNA's `Structure` and `Union` classes to map C data structures directly to Java objects.

*   **`_cs_insn`**: This `Structure` [bindings/java/capstone/Capstone.java:41-75]() directly mirrors the native `cs_insn` structure, including fields like `id`, `address`, `size`, `bytes`, `mnemonic`, `op_str`, and a reference to `_cs_detail`.
*   **`_cs_detail`**: This `Structure` [bindings/java/capstone/Capstone.java:77-96]() maps to the native `cs_detail` structure, containing common detail fields like `regs_read`, `regs_write`, `groups`, and the crucial `UnionArch` field.
*   **`UnionArch`**: This `Union` [bindings/java/capstone/Capstone.java:27-39]() is embedded within `_cs_detail` and allows for type-safe access to architecture-specific detail structures (e.g., `arm`, `arm64`, `x86`). The `setType` method is used at runtime to ensure the correct member of the union is read.

### Build System

The Java bindings are built using a `Makefile` [bindings/java/Makefile:1-72]().

*   **`gen_const` target**: This target [bindings/java/Makefile:51-52]() executes the `const_generator.py` script to generate all `*_const.java` files.
*   **`capstone_class` target**: This compiles the `Capstone.java` and architecture-specific Java files into `.class` files. It depends on the `jna` target to ensure JNA is available.
*   **`capstone` target**: This creates `capstone.jar` from the compiled `.class` files.
*   **`tests` target**: This compiles the test classes (e.g., `TestX86.java`, `TestArm.java`) using the `capstone.jar` and JNA.
*   **`check` target**: This target [bindings/java/Makefile:66-71]() iterates through a list of tests and executes them using `run.sh`.

Sources: [bindings/java/capstone/Capstone.java:22-500](), [bindings/java/capstone/Capstone.java:220-240](), [bindings/java/capstone/Capstone.java:242-248](), [bindings/java/capstone/Capstone.java:250-259](), [bindings/java/capstone/Capstone.java:124-158](), [bindings/java/capstone/Capstone.java:161-214](), [bindings/java/capstone/Capstone.java:261-279](), [bindings/java/capstone/Capstone.java:281-295](), [bindings/java/capstone/Capstone.java:297-300](), [bindings/java/capstone/Capstone.java:41-75](), [bindings/java/capstone/Capstone.java:77-96](), [bindings/java/capstone/Capstone.java:27-39](), [bindings/java/Makefile:1-72]()

## Comparison with Other Language Bindings

The Java bindings for Capstone follow a similar pattern to other language bindings, with some language-specific adaptations:

| Feature | Java | Python | OCaml |
|---------|------|--------|-------|
| Constant Prefix | `X86_REG_EAX` | `X86_REG_EAX` | `_X86_REG_EAX` |
| Namespace | Package `capstone` | Module `capstone` | Modules |
| Type System | Static typing | Dynamic typing | Static typing with inference |
| Native Interop | JNA (Java Native Access) | `ctypes` | C FFI (Foreign Function Interface) |
| Memory Management | JNA handles cleanup, Java GC for objects | Python GC | OCaml GC |
| Const Generation | Auto-generated by `const_generator.py` | Auto-generated by `const_generator.py` | Auto-generated by `const_generator.py` |

Sources: [bindings/const_generator.py:13-91](), [bindings/java/capstone/X86_const.java:1-50](), [bindings/ocaml/capstone.ml:1-114](), [bindings/ocaml/ocaml.c:1-39]()

## Conclusion

The Java bindings for Capstone provide a comprehensive interface to the Capstone disassembly engine, with support for all architectures that Capstone supports. The use of JNA simplifies native integration, and the auto-generated constants ensure that Java code can access all the features of the native library in a type-safe and efficient manner.

These bindings enable Java applications to perform sophisticated binary analysis, reverse engineering, and disassembly tasks with the same capabilities as the native C library.

---

# Page: Other Bindings

# Other Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/java/capstone/Arm64_const.java](bindings/java/capstone/Arm64_const.java)
- [bindings/java/capstone/Arm_const.java](bindings/java/capstone/Arm_const.java)
- [bindings/java/capstone/Capstone.java](bindings/java/capstone/Capstone.java)
- [bindings/ocaml/arm.ml](bindings/ocaml/arm.ml)
- [bindings/ocaml/arm64.ml](bindings/ocaml/arm64.ml)
- [bindings/ocaml/arm64_const.ml](bindings/ocaml/arm64_const.ml)
- [bindings/ocaml/arm_const.ml](bindings/ocaml/arm_const.ml)
- [bindings/ocaml/capstone.ml](bindings/ocaml/capstone.ml)
- [bindings/ocaml/mips.ml](bindings/ocaml/mips.ml)
- [bindings/ocaml/ocaml.c](bindings/ocaml/ocaml.c)
- [bindings/ocaml/ppc.ml](bindings/ocaml/ppc.ml)
- [bindings/ocaml/test_arm.ml](bindings/ocaml/test_arm.ml)
- [bindings/ocaml/test_arm64.ml](bindings/ocaml/test_arm64.ml)
- [bindings/ocaml/test_detail.ml](bindings/ocaml/test_detail.ml)
- [bindings/ocaml/test_mips.ml](bindings/ocaml/test_mips.ml)
- [bindings/ocaml/test_ppc.ml](bindings/ocaml/test_ppc.ml)
- [bindings/ocaml/test_sparc.ml](bindings/ocaml/test_sparc.ml)
- [bindings/ocaml/test_systemz.ml](bindings/ocaml/test_systemz.ml)
- [bindings/ocaml/test_x86.ml](bindings/ocaml/test_x86.ml)
- [bindings/ocaml/test_xcore.ml](bindings/ocaml/test_xcore.ml)
- [bindings/powershell/Capstone/Capstone.Format.ps1xml](bindings/powershell/Capstone/Capstone.Format.ps1xml)
- [bindings/powershell/Capstone/Capstone.psd1](bindings/powershell/Capstone/Capstone.psd1)
- [bindings/powershell/Capstone/Capstone.psm1](bindings/powershell/Capstone/Capstone.psm1)
- [bindings/powershell/Capstone/Lib/Capstone/.gitignore](bindings/powershell/Capstone/Lib/Capstone/.gitignore)
- [bindings/powershell/README.md](bindings/powershell/README.md)
- [bindings/python/capstone/arm64_const.py](bindings/python/capstone/arm64_const.py)
- [bindings/python/capstone/arm_const.py](bindings/python/capstone/arm_const.py)
- [bindings/python/capstone/tricore_const.py](bindings/python/capstone/tricore_const.py)
- [bindings/vb6/CDisassembler.cls](bindings/vb6/CDisassembler.cls)
- [bindings/vb6/CInstDetails.cls](bindings/vb6/CInstDetails.cls)
- [bindings/vb6/CInstruction.cls](bindings/vb6/CInstruction.cls)
- [bindings/vb6/CX86Inst.cls](bindings/vb6/CX86Inst.cls)
- [bindings/vb6/CX86OpMem.cls](bindings/vb6/CX86OpMem.cls)
- [bindings/vb6/CX86Operand.cls](bindings/vb6/CX86Operand.cls)
- [bindings/vb6/Form1.frm](bindings/vb6/Form1.frm)
- [bindings/vb6/Module1.bas](bindings/vb6/Module1.bas)
- [bindings/vb6/Project1.vbp](bindings/vb6/Project1.vbp)
- [bindings/vb6/Project1.vbw](bindings/vb6/Project1.vbw)

</details>



This page provides a technical overview of the additional language bindings for the Capstone disassembly engine, including OCaml, PowerShell, and Visual Basic 6. It also details the `const_generator.py` tool, which ensures synchronization between the C engine's constants and all supported language bindings.

## Overview

Capstone supports a wide array of programming languages through bindings. While Python and Java are the most prominent, the repository includes native support for OCaml, PowerShell, and legacy environments like Visual Basic 6. These bindings typically wrap the core C library using Foreign Function Interfaces (FFI) or native wrappers.

A critical component of this ecosystem is the **Constant Generator**, which automates the extraction of architecture-specific constants (registers, instructions, groups) from the C headers to prevent drift between the engine and its bindings.

Sources: [bindings/const_generator.py:1-12](), [bindings/ocaml/ocaml.c:1-12]()

## Constant Generator (`const_generator.py`)

The `const_generator.py` script is the source of truth for all binding constants. it parses C header files in `include/capstone/` and outputs language-specific source files based on predefined templates.

### Data Flow: Constant Synchronization

```mermaid
graph TD
    subgraph "Natural Language Space"
        H_Files["C Header Files<br/>(arm.h, x86.h, etc.)"]
        Script["Generator Script"]
    end

    subgraph "Code Entity Space"
        INCL_DIR["INCL_DIR<br/>(../include/capstone/)"]
        TemplateMap["template dictionary"]
        GenFunc["gen(lang) function"]
        
        JavaOut["Java Constants<br/>(*_const.java)"]
        PyOut["Python Constants<br/>(*_const.py)"]
        OCamlOut["OCaml Constants<br/>(*_const.ml)"]
    end

    H_Files --> INCL_DIR
    Script --> GenFunc
    INCL_DIR --> GenFunc
    TemplateMap --> GenFunc
    
    GenFunc -->|"java"| JavaOut
    GenFunc -->|"python"| PyOut
    GenFunc -->|"ocaml"| OCamlOut
```

### Implementation Details
The script uses a `template` dictionary to define the formatting rules for each language. Each entry specifies:
*   `header` / `footer`: File boilerplate.
*   `line_format`: How a constant is declared (e.g., `public static final int %s = %s;` for Java). [bindings/const_generator.py:17]()
*   `out_file`: Destination path. [bindings/const_generator.py:18]()
*   `comment_open` / `comment_close`: Language-specific comment syntax. [bindings/const_generator.py:32-33]()

The `gen()` function iterates through the `include` list, reads the C headers, and uses regular expressions to find `#define` and `enum` values. [bindings/const_generator.py:133-158]()

Sources: [bindings/const_generator.py:13-91](), [bindings/const_generator.py:133-185]()

## OCaml Bindings

The OCaml bindings consist of a C wrapper (`ocaml.c`) and OCaml module definitions (`capstone.ml`).

### OCaml Architecture and FFI

```mermaid
sequenceDiagram
    participant ML as OCaml (capstone.ml)
    participant C_Wrap as C Wrapper (ocaml.c)
    participant CS as Capstone Core (C)

    ML->>C_Wrap: external _cs_disasm_internal
    C_Wrap->>CS: cs_disasm(handle, code, ...)
    CS-->>C_Wrap: returns cs_insn*
    C_Wrap->>C_Wrap: caml_alloc(10, 0) (Create Record)
    C_Wrap->>C_Wrap: Store_field (Populate Mnemonic/OpStr)
    C_Wrap-->>ML: returns cs_insn0 list
```

### Key Components
*   **`ocaml.c`**: Implements the bridge using the OCaml API (`caml/mlvalues.h`, `caml/memory.h`). It handles the conversion of C structures like `cs_insn` and `cs_detail` into OCaml records. [bindings/ocaml/ocaml.c:6-11](), [bindings/ocaml/ocaml.c:27-46]()
*   **`capstone.ml`**: Defines the OCaml types for `arch`, `mode`, and `cs_insn0`. It uses `external` declarations to link to the C functions. [bindings/ocaml/capstone.ml:16-61](), [bindings/ocaml/capstone.ml:134-142]()
*   **Architecture Modules**: Files like `arm_const.ml` and `x86_const.ml` provide the integer constants for registers and instructions, prefixed with an underscore (e.g., `let _ARM_REG_R0 = 66;;`). [bindings/ocaml/arm_const.ml:3-20]()

Sources: [bindings/ocaml/ocaml.c:27-121](), [bindings/ocaml/capstone.ml:121-132](), [bindings/ocaml/arm_const.ml:1-56]()

## PowerShell Bindings

The PowerShell binding is a dynamic wrapper that utilizes inline C# code to interface with `capstone.dll`.

### Implementation via `Initialize-Capstone`
The `Initialize-Capstone` function in `Capstone.psm1` performs the following:
1.  Defines C# `struct` equivalents for `cs_insn` and `cs_detail` using `[StructLayout(LayoutKind.Sequential)]`. [bindings/powershell/Capstone/Capstone.psm1:52-80]()
2.  Uses `[DllImport]` to map the C API functions (`cs_open`, `cs_disasm`, `cs_close`, etc.) from the provided `DllPath`. [bindings/powershell/Capstone/Capstone.psm1:134-173]()
3.  Calls `Add-Type` to compile these definitions into the PowerShell session. [bindings/powershell/Capstone/Capstone.psm1:46]()

### Usage Flow
Users interact with `Get-CapstoneDisassembly`, which manages the lifecycle of the Capstone handle and performs memory marshaling between PowerShell byte arrays and unmanaged pointers. [bindings/powershell/Capstone/Capstone.psm1:180-185]()

Sources: [bindings/powershell/Capstone/Capstone.psm1:45-178]()

## Visual Basic 6 Bindings

Capstone provides a legacy binding for VB6, which is notable for its use of Class modules to wrap the C structures.

### Component Structure
| File | Role |
| :--- | :--- |
| `Module1.bas` | Contains `Declare Function` statements for the Capstone DLL API. |
| `CDisassembler.cls` | The main engine wrapper (similar to `Cs` in Python). |
| `CInstruction.cls` | Encapsulates a single `cs_insn`. |
| `CInstDetails.cls` | Provides access to `cs_detail` information. |

This binding allows VB6 developers to access instruction mnemonics, operands, and architecture-specific details (like `CX86Inst` and `CX86Operand`) through a COM-like object model.

Sources: [bindings/vb6/Module1.bas](), [bindings/vb6/CDisassembler.cls](), [bindings/vb6/CInstruction.cls]()

## Summary of Constant Prefixes

To maintain idiomatic styles, the generator applies different naming conventions per language:

| Language | Constant Prefix / Format | Example |
| :--- | :--- | :--- |
| **Java** | `public static final int` | `Arm_const.ARM_REG_R0` |
| **Python** | Variable assignment | `arm.ARM_REG_R0` |
| **OCaml** | `let _[NAME]` | `_ARM_REG_R0` |

Sources: [bindings/const_generator.py:15-90](), [bindings/python/capstone/arm_const.py:246](), [bindings/java/capstone/Arm_const.java:256](), [bindings/ocaml/arm_const.ml:256]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [config.mk](config.mk)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/Makefile](cstool/Makefile)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/getopt.c](cstool/getopt.c)
- [cstool/getopt.h](cstool/getopt.h)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [make.sh](make.sh)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



This page provides an overview of the tools and utilities included with the Capstone Disassembly Engine. These tools serve as practical implementations that demonstrate the capabilities of Capstone and provide convenient ways for users to interact with the engine without writing their own code.

## cstool: Command-Line Disassembler

The `cstool` utility is a versatile command-line application that leverages Capstone's disassembly capabilities. It allows users to quickly disassemble binary code for any supported architecture through a simple interface. The tool is built using the standard Capstone build system and is enabled by default in the top-level build [CMakeLists.txt:76]().

```mermaid
flowchart TD
    A["User Input"] --> B["cstool.c:main()"]
    B --> C{"Arch Selection"}
    C --> D["cs_disasm()"]
    D --> E["Output Assembly"]
    
    subgraph "Options"
        F["-d: CS_OPT_DETAIL"]
        G["-r: Real Instructions"]
        H["-a: CS_OPT_SYNTAX_CS_REG_ALIAS"]
        I["-s: CS_OPT_SKIPDATA"]
        J["-u: CS_OPT_UNSIGNED"]
    end
    
    subgraph "Architecture Options"
        L["+att: CS_OPT_SYNTAX_ATT"]
        M["+intel: CS_OPT_SYNTAX_INTEL"]
        N["+masm: CS_OPT_SYNTAX_MASM"]
        O["+noregname: CS_OPT_SYNTAX_NOREGNAME"]
        P["+thumb: CS_MODE_THUMB"]
    end
    
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    
    L --> B
    M --> B
    N --> B
    O --> B
    P --> B
```
Sources: [cstool/cstool.c:18-242](), [cstool/cstool.c:509-786]().

### Command-Line Interface

The `cstool` utility follows this syntax pattern:

```bash
cstool [-d|-a|-r|-s|-u|-v] <arch+opts> <assembly-hexstring> [start-address]
```

Where:
- `-d`: Show detailed information of instructions.
- `-r`: Show detailed information of real instructions (even for aliases).
- `-a`: Print Capstone register alias (e.g., `r9` as `sb` on ARM).
- `-s`: Decode in `SKIPDATA` mode to handle unrecognized bytes [include/capstone/capstone.h:237]().
- `-u`: Show immediates as unsigned values [include/capstone/capstone.h:240]().
- `-v`: Show version & Capstone core build info.

Sources: [cstool/cstool.c:337-375]().

### Architecture Specification

The `<arch+opts>` parameter specifies the target architecture and additional modes defined in `cs_arch` and `cs_mode`.

| Architecture | Description | Code Symbol |
|--------------|-------------|-------------|
| `arm` | ARM architecture | `CS_ARCH_ARM` |
| `aarch64` | 64-bit ARM | `CS_ARCH_AARCH64` |
| `x86` | x86 (16, 32, 64) | `CS_ARCH_X86` |
| `riscv` | RISC-V | `CS_ARCH_RISCV` |
| `ppc` | PowerPC | `CS_ARCH_PPC` |

Modes can be appended using `+`, such as `arm+thumb` (`CS_MODE_THUMB`) or `x64+intel` (`CS_OPT_SYNTAX_INTEL`).

Sources: [cstool/cstool.c:249-335](), [include/capstone/capstone.h:93-127]().

For details, see [cstool](#5.1).

## Test Suite

The Capstone project includes a comprehensive test suite that verifies the correctness of the disassembly engine across all supported architectures. The core of the modern testing infrastructure is `cstest`, a YAML-driven framework.

### cstest Framework
The `cstest` utility processes YAML files containing hex strings and expected disassembly results. It maps human-readable architecture names to `cs_arch` values using internal mapping tables [suite/cstest/include/test_mapping.h:18-66]().

```mermaid
flowchart LR
    YAML["YAML Test Case"] --> Runner["cstest runner"]
    Runner --> Engine["Capstone Engine"]
    Engine --> Output["cs_insn results"]
    Output --> Comp["Comparator"]
    Comp --> Result["Pass/Fail"]

    subgraph "Mapping Space"
        M1["test_arch_map"]
        M2["test_mode_map"]
    end
    M1 -.-> Runner
    M2 -.-> Runner
```
Sources: [suite/cstest/include/test_mapping.h:18-160]().

### Regression and Unit Tests
Capstone maintains several types of tests:
- **MC-level tests**: Regression tests derived from LLVM's Machine Code tests.
- **Issue tests**: Specific tests targeting bugs reported in the GitHub tracker.
- **Unit tests**: Direct tests for internal components like `SStream` or `Mapping`.
- **Fuzzing**: Infrastructure for continuous testing via OSS-Fuzz [suite/fuzz/platform.c:5-40]().

For details, see [Test Suite](#5.2).

## Fuzzing Infrastructure

Capstone utilizes fuzzing to ensure robustness against malformed input. The fuzzing entry point typically targets the `cs_disasm` function, feeding it mutated byte streams to identify potential crashes or hangs.

- **OSS-Fuzz**: Integration with Google's OSS-Fuzz project.
- **Local Fuzzing**: Scripts in `suite/fuzz/` allow developers to run fuzzing locally using `AFL++` or `libFuzzer`.

Sources: [suite/fuzz/platform.c:5-40](), [Makefile:640-660]().

## Build System Integration

The tools are integrated into both the `Makefile` and `CMakeLists.txt`.
- In the `Makefile`, `cstool` is built by the `all` target if the required dependencies are met [cstool/Makefile:29-37]().
- In `CMake`, the `CAPSTONE_BUILD_CSTOOL` option controls whether the utility is compiled [CMakeLists.txt:76]().

Sources: [Makefile:1-100](), [CMakeLists.txt:70-85]().

---

# Page: cstool

# cstool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [arch/ARC/ARCModule.c](arch/ARC/ARCModule.c)
- [arch/Alpha/AlphaMapping.h](arch/Alpha/AlphaMapping.h)
- [arch/Alpha/AlphaModule.c](arch/Alpha/AlphaModule.c)
- [arch/LoongArch/LoongArchModule.c](arch/LoongArch/LoongArchModule.c)
- [bindings/python/capstone/alpha.py](bindings/python/capstone/alpha.py)
- [config.mk](config.mk)
- [cstool/Makefile](cstool/Makefile)
- [cstool/cstool_alpha.c](cstool/cstool_alpha.c)
- [cstool/cstool_arm.c](cstool/cstool_arm.c)
- [cstool/cstool_evm.c](cstool/cstool_evm.c)
- [cstool/cstool_m680x.c](cstool/cstool_m680x.c)
- [cstool/cstool_m68k.c](cstool/cstool_m68k.c)
- [cstool/cstool_mips.c](cstool/cstool_mips.c)
- [cstool/cstool_sparc.c](cstool/cstool_sparc.c)
- [cstool/cstool_systemz.c](cstool/cstool_systemz.c)
- [cstool/cstool_tms320c64x.c](cstool/cstool_tms320c64x.c)
- [cstool/cstool_wasm.c](cstool/cstool_wasm.c)
- [cstool/cstool_x86.c](cstool/cstool_x86.c)
- [cstool/cstool_xcore.c](cstool/cstool_xcore.c)
- [cstool/getopt.c](cstool/getopt.c)
- [cstool/getopt.h](cstool/getopt.h)
- [make.sh](make.sh)
- [suite/cstest/include/test_detail_alpha.h](suite/cstest/include/test_detail_alpha.h)
- [suite/cstest/src/test_detail_alpha.c](suite/cstest/src/test_detail_alpha.c)

</details>



cstool is a command-line utility included with the Capstone Engine that allows users to disassemble machine code (provided as hex strings) into human-readable assembly instructions. It provides a convenient interface to Capstone's disassembly capabilities without requiring users to write their own code.

## Purpose and Overview

The tool serves as both a practical utility for quick disassembly tasks and a demonstration of the Capstone API's capabilities. It supports all architectures that Capstone implements and provides detailed information about instructions when requested.

## Usage

The basic syntax for using cstool is:

```
cstool [-d|-a|-r|-s|-u|-v] <arch+opts> <assembly-hexstring> [start-address-in-hex-format]
```

Where:
- `<arch+opts>` specifies the architecture and additional options
- `<assembly-hexstring>` is the machine code to disassemble
- `[start-address-in-hex-format]` is an optional starting address for the disassembly

### Command-line Options

| Option | Description |
| ------ | ----------- |
| `-d` | Show detailed information of the instructions |
| `-r` | Show detailed information of the real instructions (even for alias) |
| `-a` | Print Capstone register alias (if any). Otherwise LLVM register names are emitted |
| `-s` | Decode in SKIPDATA mode |
| `-u` | Show immediates as unsigned |
| `-v` | Show version & Capstone core build info |
| `-h` | Display help information |

Sources: [cstool/cstool.c:338-374](), [cstool/README:47-48]()

## Workflow

The following diagram illustrates the high-level workflow of cstool:

```mermaid
flowchart TD
    A["User Input"] --> B["Argument Parsing"]
    B --> C["Architecture & Mode Selection"]
    B --> D["Option Configuration"]
    C --> E["Capstone Engine Initialization"]
    D --> E
    E --> F["Hex String Preprocessing"]
    F --> G["Disassembly via Capstone API"]
    G --> H["Result Formatting & Display"]
    
    subgraph "Detailed Mode"
        H -- "-d option" --> J["Architecture-specific Details"]
        J --> K["Register Usage Information"]
        K --> L["Flag Effects"]
    end
```

Sources: [cstool/cstool.c:509-786]()

## Supported Architectures and Modes

cstool supports all architectures implemented in Capstone, including:

- x86 (16, 32, 64 bit)
- ARM and AArch64
- MIPS (multiple variants)
- PowerPC
- Sparc
- SystemZ
- XCore
- M68K
- TMS320C64X
- M680X
- Ethereum VM
- WebAssembly
- MOS65XX
- BPF
- RISC-V
- SuperH
- TriCore
- Alpha
- HPPA
- LoongArch
- Xtensa
- ARC

Each architecture has specific syntax in the `<arch+opts>` parameter. For example:
- `x32` for x86 32-bit
- `arm` for ARM
- `mips` for MIPS 32-bit, big endian

Sources: [cstool/cstool.c:73-247]()

## Architecture Selection and Options

The `<arch+opts>` parameter consists of:
1. The base architecture identifier (e.g., `x32`, `arm`)
2. Optional additional modes or options prefixed with `+` (e.g., `+att`, `+intel`)

```mermaid
classDiagram
    class ArchitectureSelection {
        +BaseArchitecture
        +AdditionalOptions
    }
    
    class BaseArchitecture {
        +x16 "x86 16-bit mode"
        +x32 "x86 32-bit mode"
        +x64 "x86 64-bit mode"
        +arm "ARM, little endian"
        +armbe "ARM, big endian"
        +aarch64 "AArch64"
        +mips "MIPS 32-bit (generic)"
        +ppc32 "PowerPC 32-bit"
        +sparc "Sparc, big endian"
        +...
    }
    
    class AdditionalOptions {
        +att "ATT syntax"
        +intel "Intel syntax"
        +masm "Intel MASM syntax"
        +noregname "Number only registers"
        +thumb "Thumb mode for ARM"
        +nofloat "Disables floating point support"
        +...
    }
    
    ArchitectureSelection *-- BaseArchitecture
    ArchitectureSelection *-- AdditionalOptions
```

Sources: [cstool/cstool.c:18-71](), [cstool/cstool.c:73-247]()

### Architecture-specific Options

cstool supports various architecture-specific options:

1. **Syntax Options**:
   - `+att`: AT&T syntax for x86
   - `+intel`: Intel syntax for x86
   - `+masm`: Intel MASM syntax for x86
   - `+noregname`: Number-only registers for ARM, AArch64, MIPS, PPC
   - `+moto`: Use $ as hex prefix for MOS65XX
   - `+regalias`: Use register aliases for ARM and AArch64
   - `+percentage`: Adds % in front of registers for PPC
   - `+nodollar`: Removes $ in front of registers for MIPS

2. **Mode Options**:
   - `+nofloat`: Disables floating point support for MIPS
   - `+ptr64`: Enables 64-bit pointers support for MIPS
   - `+thumb`: Enables Thumb mode for ARM
   - `+m`: Enables M extension for ARM
   - `+v8`: Sets ARM version to v8+
   - `+aix`, `+booke`, `+maix`, `+msync`, `+qpx`, `+ps`, `+spe`: Various PPC options

Sources: [cstool/cstool.c:18-71]()

## Input Format

cstool is flexible with hex input formats. All of the following are equivalent:

```
cstool x32 "90 91"
cstool x32 "0x90 0x91"
cstool x32 "\x90\x91"
cstool x32 "90,91"
cstool x32 "90;91"
cstool x32 "90+91"
cstool x32 "90:91"
```

The tool parses the hex string, removes any non-hexadecimal characters, and converts it to binary data for disassembly. This preprocessing is handled by the `preprocess()` function.

Sources: [cstool/cstool.c:281-306](), [cstool/README:15-23]()

## Output Format

### Basic Output

By default, cstool outputs each instruction in three columns:
1. Offset (address)
2. Opcodes (hex bytes)
3. Disassembled instruction (mnemonic and operands)

Example:
```
0  90  nop
1  91  xchg  eax, ecx
```

Sources: [cstool/cstool.c:742-767](), [cstool/README:7-10]()

### Detailed Output

With the `-d` option, cstool provides comprehensive information about each instruction:

- Instruction ID and name
- Alias information (if applicable)
- Operand details (type, value, access type)
- Registers read and written
- Flags affected (architecture-specific)
- Architecture-specific details

The detailed output is handled by architecture-specific printer functions like `print_insn_detail_x86()`, `print_insn_detail_arm()`, etc.

Sources: [cstool/cstool.c:377-469](), [cstool/cstool_x86.c:181-350](), [cstool/cstool_arm.c:8-200]()

## Internal Architecture

cstool is structured to leverage the Capstone API while providing user-friendly access to its capabilities:

```mermaid
flowchart LR
    A["cstool.c"] --> B["Capstone API"]
    A --> C["Architecture-specific Printers"]
    
    C --> C1["cstool_x86.c"]
    C --> C2["cstool_arm.c"]
    C --> C3["cstool_aarch64.c"]
    C --> C4["cstool_mips.c"]
    C --> C5["cstool_ppc.c"]
    C --> C6["cstool_sparc.c"]
    C --> C7["cstool_systemz.c"]
    C --> C8["cstool_m68k.c"]
    C --> C9["cstool_xcore.c"]
    C --> C10["cstool_tms320c64x.c"]
    C --> C11["cstool_m680x.c"]
    C --> C12["cstool_evm.c"]
    C --> C13["cstool_wasm.c"]
    C --> C14["cstool_alpha.c"]
    C --> C15["..."Other architectures]
    
    B --> D["Capstone Core"]
    D --> D1["Architecture Modules"]
    
    subgraph "Main Functions"
        E1["main()"]
        E2["usage()"]
        E3["preprocess()"]
        E4["print_details()"]
        E5["find_additional_modes()"]
        E6["enable_additional_options()"]
    end
    
    A --- E1
```

Sources: [cstool/cstool.c:509-786](), [cstool/cstool.c:377-469](), [cstool/cstool_x86.c](), [cstool/cstool_arm.c](), [cstool/cstool_mips.c](), [cstool/cstool_sparc.c](), [cstool/cstool_systemz.c](), [cstool/cstool_m68k.c](), [cstool/cstool_xcore.c](), [cstool/cstool_tms320c64x.c](), [cstool/cstool_m680x.c](), [cstool/cstool_evm.c](), [cstool/cstool_wasm.c](), [cstool/cstool_alpha.c]()

### Key Functions

1. **main()**: Entry point that processes command-line arguments, initializes Capstone, and performs disassembly [cstool/cstool.c:509-786]()
2. **preprocess()**: Converts the hex string input into binary data [cstool/cstool.c:281-306]()
3. **print_details()**: Dispatches to architecture-specific printers for detailed output [cstool/cstool.c:471-489]()
4. **find_additional_modes()**: Handles architecture-specific modes specified in arguments [cstool/cstool.c:490-507]()
5. **enable_additional_options()**: Configures Capstone options based on user input [cstool/cstool.c:377-469]()

## Examples

### Basic Disassembly

```
$ cstool x32 "90 91"
0  90  nop
1  91  xchg  eax, ecx
```

### Detailed Disassembly

```
$ cstool -d x32 "01 d8"
0  01d8                              add    eax, ebx
Prefix:0x00 0x00 0x00 0x00
Opcode:0x01 0x00 0x00 0x00
rex: 0x0
addr_size: 4
modrm: 0xd8
disp: 0x0
sib: 0x0
op_count: 2
    operands[0].type: REG = eax
    operands[0].size: 4
    operands[0].access: READ | WRITE
    operands[1].type: REG = ebx
    operands[1].size: 4
    operands[1].access: READ
    Registers read: eax ebx
Registers modified: eflags eax
EFLAGS: MOD_AF MOD_CF MOD_SF MOD_ZF MOD_PF MOD_OF
```

### Using Different Syntax

For x86 with AT&T syntax:
```
$ cstool x32+att "01 d8"
0  01d8  addl  %ebx, %eax
```

Sources: [cstool/README:4-10](), [cstool/README:26-46]()

## Building cstool

cstool is built as part of the Capstone project. The build process is handled by the `cstool/Makefile`, which compiles the main `cstool.c` file and all architecture-specific files, linking them with the Capstone library.

The `cstool/Makefile` includes `../functions.mk` and defines `CFLAGS` and `LDFLAGS` for compilation and linking. It also handles platform-specific library names (e.g., `libcapstone.a` vs `capstone.lib` for Cygwin/MinGW). The `all` target builds the `cstool` executable by linking the compiled object files (`.o`) with the Capstone library.

```mermaid
graph TD
    A[Capstone Root Makefile] --> B[cstool/Makefile]
    B --> C[cstool.c]
    B --> D[cstool_x86.c]
    B --> E[cstool_arm.c]
    B --> F[cstool_mips.c]
    B --> G[cstool_sparc.c]
    B --> H[cstool_systemz.c]
    B --> I[cstool_m68k.c]
    B --> J[cstool_xcore.c]
    B --> K[cstool_tms320c64x.c]
    B --> L[cstool_m680x.c]
    B --> M[cstool_evm.c]
    B --> N[cstool_wasm.c]
    B --> O[cstool_alpha.c]
    B --> P[libcapstone.a/capstone.lib]
    C -- "compiles to" --> C_obj[cstool.o]
    D -- "compiles to" --> D_obj[cstool_x86.o]
    E -- "compiles to" --> E_obj[cstool_arm.o]
    F -- "compiles to" --> F_obj[cstool_mips.o]
    G -- "compiles to" --> G_obj[cstool_sparc.o]
    H -- "compiles to" --> H_obj[cstool_systemz.o]
    I -- "compiles to" --> I_obj[cstool_m68k.o]
    J -- "compiles to" --> J_obj[cstool_xcore.o]
    K -- "compiles to" --> K_obj[cstool_tms320c64x.o]
    L -- "compiles to" --> L_obj[cstool_m680x.o]
    M -- "compiles to" --> M_obj[cstool_evm.o]
    N -- "compiles to" --> N_obj[cstool_wasm.o]
    O -- "compiles to" --> O_obj[cstool_alpha.o]
    
    subgraph "Linking"
        C_obj & D_obj & E_obj & F_obj & G_obj & H_obj & I_obj & J_obj & K_obj & L_obj & M_obj & N_obj & O_obj & P -- "links to" --> Q[cstool executable]
    end
```

Sources: [cstool/Makefile:1-49](), [Makefile:1-35]()

## Version Information

The `-v` option displays the cstool version and Capstone build information, showing which architectures are compiled into the current Capstone build:

```
$ cstool -v
cstool for Capstone Disassembler, v4.0.2
Capstone build: x86=1 arm=1 aarch64=1 mips=1 ppc=1 sparc=1 systemz=1 xcore=1 m68k=1 tms320c64x=1 m680x=1 evm=1 wasm=1 mos65xx=1 bpf=1 riscv=1 sh=1
```

Sources: [cstool/cstool.c:546-650](), [suite/capstone_get_setup.c:1-94]()

## Credits

cstool was originally created by Tang Yuhang and later enhanced by pancake (Sergi Alvarez).

Sources: [cstool/cstool.c:1-2](), [CREDITS.TXT:64]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SStream.c](SStream.c)
- [SStream.h](SStream.h)
- [arch/RISCV/RISCVDisassembler.c](arch/RISCV/RISCVDisassembler.c)
- [arch/RISCV/RISCVInstPrinter.c](arch/RISCV/RISCVInstPrinter.c)
- [arch/RISCV/RISCVMapping.c](arch/RISCV/RISCVMapping.c)
- [arch/RISCV/RISCVMapping.h](arch/RISCV/RISCVMapping.h)
- [arch/RISCV/RISCVModule.c](arch/RISCV/RISCVModule.c)
- [bindings/README.md](bindings/README.md)
- [bindings/java/README.md](bindings/java/README.md)
- [bindings/ocaml/README.md](bindings/ocaml/README.md)
- [bindings/python/BUILDING.md](bindings/python/BUILDING.md)
- [bindings/python/README.md](bindings/python/README.md)
- [bindings/python/cstest_py/src/cstest_py/cstest.py](bindings/python/cstest_py/src/cstest_py/cstest.py)
- [bindings/python/tests/test_all.py](bindings/python/tests/test_all.py)
- [bindings/python/tests/test_riscv_reg_access.py](bindings/python/tests/test_riscv_reg_access.py)
- [bindings/vb6/README.md](bindings/vb6/README.md)
- [contrib/README.md](contrib/README.md)
- [contrib/cs_driver/README.md](contrib/cs_driver/README.md)
- [contrib/windows_kernel/README.md](contrib/windows_kernel/README.md)
- [suite/cstest/README.md](suite/cstest/README.md)
- [suite/cstest/include/test_case.h](suite/cstest/include/test_case.h)
- [suite/cstest/src/cstest.c](suite/cstest/src/cstest.c)
- [suite/cstest/src/test_case.c](suite/cstest/src/test_case.c)
- [suite/cstest/src/test_detail_x86.c](suite/cstest/src/test_detail_x86.c)
- [suite/fuzz.py](suite/fuzz.py)
- [suite/fuzz/Makefile](suite/fuzz/Makefile)
- [suite/fuzz/driverbin.c](suite/fuzz/driverbin.c)
- [suite/fuzz/drivermc.c](suite/fuzz/drivermc.c)
- [suite/fuzz/fuzz_decode_platform.c](suite/fuzz/fuzz_decode_platform.c)
- [suite/fuzz/fuzz_diff.c](suite/fuzz/fuzz_diff.c)
- [suite/fuzz/fuzz_disasm.c](suite/fuzz/fuzz_disasm.c)
- [suite/fuzz/fuzz_disasm.options](suite/fuzz/fuzz_disasm.options)
- [suite/fuzz/fuzz_harness.c](suite/fuzz/fuzz_harness.c)
- [suite/fuzz/fuzz_llvm.cpp](suite/fuzz/fuzz_llvm.cpp)
- [suite/fuzz/onefile.c](suite/fuzz/onefile.c)
- [suite/fuzz/platform.h](suite/fuzz/platform.h)
- [suite/run_tests.py](suite/run_tests.py)
- [tests/details/riscv.yaml](tests/details/riscv.yaml)
- [tests/issues/issues.yaml](tests/issues/issues.yaml)
- [tests/negative/should_fail_I.yaml](tests/negative/should_fail_I.yaml)
- [tests/negative/should_fail_II.yaml](tests/negative/should_fail_II.yaml)
- [tests/negative/should_fail_III.yaml](tests/negative/should_fail_III.yaml)
- [tests/negative/should_fail_IV.yaml](tests/negative/should_fail_IV.yaml)
- [tests/negative/should_fail_V.yaml](tests/negative/should_fail_V.yaml)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/include/unit_test.h](tests/unit/include/unit_test.h)
- [tests/unit/riscv_reg_access.c](tests/unit/riscv_reg_access.c)
- [tests/unit/sstream.c](tests/unit/sstream.c)

</details>



The Capstone Disassembly Engine includes a comprehensive test suite designed to verify the correctness of disassembly across multiple architectures, instruction types, and configurations. This page explains the structure and usage of the test suite, its components, and how to extend it with new tests.

## Overview

The test suite consists of multiple test categories that validate different aspects of Capstone's functionality, from basic disassembly to detailed instruction analysis. These tests run automatically via CI/CD pipelines and can also be executed manually to verify local changes.

```mermaid
flowchart TB
    subgraph "Test Suite Components"
        A["Test Cases"] --> |"Validate"| B["Capstone Engine"]
        C["Test Runner"] --> |"Executes"| A
        D["Helper Functions"] --> |"Support"| C
        E["Test Mapping"] --> |"Configures"| C
    end

    subgraph "Test Categories"
        F["Unit Tests"]
        G["Integration Tests"]
        H["MCTests (Machine Code)"]
        I["DetailTests"]
        J["IssueTests"]
        K["FeaturesTests"]
        L["Legacy Tests"]
    end

    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
```

Sources: [.github/workflows/CITest.yml:102-139](), [tests/issues/issues.yaml:1-10](), [suite/cstest/include/helper.h:1-21](), [suite/cstest/include/test_case.h:1-20]()

## Test Categories

The test suite includes several categories of tests that validate different aspects of the Capstone Engine:

| Category | Purpose | Command |
|----------|---------|---------|
| Unit Tests | Validate individual components | `ctest --test-dir build --output-on-failure -R unit_*` |
| Integration Tests | Test component interactions | `ctest --test-dir build --output-on-failure -R integration_*` |
| MC Tests | Test Machine Code disassembly | `ctest --test-dir build --output-on-failure -R MCTests` |
| Detail Tests | Test instruction details | `ctest --test-dir build --output-on-failure -R DetailTests` |
| Issue Tests | Test regression fixes | `ctest --test-dir build --output-on-failure -R IssueTests` |
| Features Tests | Test specific features | `ctest --test-dir build --output-on-failure -R FeaturesTests` |
| Legacy Tests | Test backward compatibility | `ctest --test-dir build --output-on-failure -R legacy*` |

Sources: [.github/workflows/CITest.yml:102-139]()

## Test Case Structure

Test cases are primarily defined in YAML format, with a structure that specifies input bytes, architecture, and options along with expected disassembly output.

```mermaid
classDiagram
    class "TestInput" as TestInput {
        +name: String
        +bytes: Array~Byte~
        +arch: String
        +options: Array~String~
        +address: Integer
    }

    class "TestInsnData" as TestInsnData {
        +asm_text: String
        +mnemonic: String
        +op_str: String
        +details: TestDetail
        +id: String
        +alias_id: String
        +is_alias: Boolean
        +uses_alias_details: Boolean
        +illegal: Boolean
        +size: Integer
    }

    class "TestExpected" as TestExpected {
        +insns: Array~TestInsnData~
    }

    class "TestDetail" as TestDetail {
        +x86: X86Detail
        +arm64: AArch64Detail
        +riscv: RISCVDetail
        +groups: Array~String~
        +regs_read: Array~String~
        +regs_write: Array~String~
        +regs_read_count: Integer
        +regs_write_count: Integer
        +groups_count: Integer
    }

    TestInput --> TestExpected : "has"
    TestExpected --> TestInsnData : "contains"
    TestInsnData --> TestDetail : "has"
```

The `TestInput` structure [suite/cstest/include/test_case.h:23-33]() defines the input for a test case, including the instruction bytes, architecture, and disassembly options. The `TestExpected` structure [suite/cstest/include/test_case.h:100-103]() defines the expected output, which is a list of `TestInsnData` objects. Each `TestInsnData` [suite/cstest/include/test_case.h:50-62]() represents a disassembled instruction and includes fields like `asm_text`, `mnemonic`, `op_str`, and `details`. The `TestDetail` structure [suite/cstest/include/test_detail.h:23-33]() holds architecture-specific details, such as operand information, read/written registers, and instruction groups.

Sources: [tests/issues/issues.yaml:1-321](), [tests/details/riscv.yaml:1-264](), [suite/cstest/include/test_case.h:23-103](), [suite/cstest/src/test_case.c:16-167](), [suite/cstest/include/test_detail.h:23-33]()

Here's an example of a test case from the `issues.yaml` file:

```yaml
input:
  name: "issue 2323 eBPF bswap16 instruction"
  bytes: [ 0xd7,0x53,0x3f,0x0c,0x10,0x00,0x00,0x00 ]
  arch: "CS_ARCH_BPF"
  options: [ CS_MODE_LITTLE_ENDIAN, CS_MODE_BPF_EXTENDED, CS_OPT_DETAIL ]
  address: 0x0
expected:
  insns:
  -
    asm_text: "bswap16 r3"
```

This example demonstrates how an eBPF instruction is tested, including its bytes, architecture, mode, and the expected assembly text. The `details` field can be used to verify more granular aspects of the disassembled instruction, such as operand types, register access, and instruction groups, as seen in other examples in `issues.yaml` and `riscv.yaml`. For instance, the RISC-V tests extensively use the `details` field to verify operand types, register access, and instruction groups [tests/details/riscv.yaml:278-334]().

Sources: [tests/issues/issues.yaml:1-13](), [tests/details/riscv.yaml:278-334]()

## Test Execution Flow

The test suite execution is automated through GitHub Actions workflows, which run tests on different platforms and configurations.

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["Build with Make/CMake"]
    B --> C["Run Fuzzing Preparation"]
    C --> D["Run Unit Tests"]
    D --> E["Run Integration Tests"]
    E --> F["Run cstool Tests"]
    F --> G["Run cstest Tests"]
    G --> G1["MCTests"]
    G --> G2["DetailTests"]
    G --> G3["IssueTests"]
    G --> G4["FeaturesTests"]
    G --> G5["Legacy Tests"]
    G1 --> H["Valgrind Tests"]
    G2 --> H
    G3 --> H
    G4 --> H
    G5 --> H
    H --> I["Compatibility Header Tests"]
```

Sources: [.github/workflows/CITest.yml:31-155]()

## Test Mapping System

The test suite uses a mapping system to translate between string identifiers in test cases and the corresponding enum values in the Capstone codebase.

```mermaid
classDiagram
    class "cs_enum_id_map" as CSEnumIdMap {
        +str: String
        +val: uint64_t
    }

    class "TestOptionMapEntry" as TestOptionMapEntry {
        +str: String
        +opt: cs_opt
    }

    class "test_arch_map" as TestArchMap {
        +map: Array~CSEnumIdMap~
    }

    class "test_mode_map" as TestModeMap {
        +map: Array~CSEnumIdMap~
    }

    class "test_option_map" as TestOptionMap {
        +map: Array~TestOptionMapEntry~
    }

    TestArchMap --|> CSEnumIdMap
    TestModeMap --|> CSEnumIdMap
    TestOptionMap --|> TestOptionMapEntry
```

Sources: [suite/cstest/include/test_case.h:105-110](), [suite/cstest/include/test_case.h:112-117](), [suite/cstest/include/test_case.h:119-124]()

The mapping tables include:
- Architecture mapping (`test_arch_map`): Maps architecture names to `CS_ARCH_*` values
- Mode mapping (`test_mode_map`): Maps mode names to `CS_MODE_*` values
- Option mapping (`test_option_map`): Maps option names to Capstone option values
- Enum mapping (`cs_enum_map`): Maps Capstone-specific enum identifiers to their values

## Helper Functions

The test suite includes several helper functions to manipulate strings and data during test execution. These functions are primarily used in `test_case.c` [suite/cstest/src/test_case.c:174-198]() to normalize the assembly text for comparison, accounting for minor differences between Capstone's output and the expected values (e.g., hexadecimal vs. decimal numbers, negative number representations, and whitespace).

| Function | Purpose |
|----------|---------|
| `add_str` | Append formatted string to a buffer |
| `replace_hex` | Convert hexadecimal string representations to numeric values |
| `replace_negative` | Handle negative number representations |
| `trim_str` | Remove leading and trailing whitespace |
| `norm_spaces` | Normalize space usage in strings |
| `str_to_lower` | Convert string to lowercase |

Sources: [suite/cstest/src/helper.c:18-200](), [suite/cstest/include/helper.h:14-19](), [suite/cstest/src/test_case.c:174-198]()

## Code Quality Tools

In addition to functional tests, the test suite incorporates code quality tools:

1.  **clang-tidy**: Static analysis tool that checks code for common issues, style violations, and potential bugs
2.  **ASAN (Address Sanitizer)**: Runtime memory error detector for finding memory bugs

```mermaid
flowchart LR
    A["Capstone Source Code"] --> B["clang-tidy"]
    A --> C["ASAN Tests"]

    B --> D["Static Analysis Report"]
    C --> E["Memory Error Report"]

    D --> F["Code Improvements"]
    E --> F
```

Sources: [.github/workflows/clang-tidy.yml:1-49](), [run-clang-tidy.sh:1-73](), [.github/workflows/CITest.yml:26-29]()

## Continuous Integration

The test suite runs automatically via GitHub Actions on:
- Push events (excluding documentation changes)
- Pull requests

Configuration details:
- Multiple platform tests (Ubuntu with different configurations)
- Various build systems (make and cmake)
- Memory safety checks with ASAN, UBSAN, and LSAN
- Valgrind tests for memory leak detection

Sources: [.github/workflows/CITest.yml:1-191]()

## Adding New Tests

To add new tests to the test suite:

1.  **For issue regression tests**:
    -   Add a new test case to `tests/issues/issues.yaml` [tests/issues/issues.yaml:1-322]()
    -   Follow the existing format with input (bytes, arch, options) and expected output

2.  **For architecture-specific tests**:
    -   Create or edit files in the appropriate `tests/MC/<Architecture>/` directory
    -   Use the architecture-specific test format

3.  **For detail tests**:
    -   Add test cases to `tests/details/` directory [tests/details/riscv.yaml:1-264]()
    -   Focus on testing the details of disassembled instructions

Each test should include:
-   Input bytes representing machine code
-   Architecture and mode settings
-   Expected disassembly output
-   Any specific details to validate (registers, groups, etc.)

Sources: [tests/issues/issues.yaml:1-322](), [tests/details/riscv.yaml:1-264]()

## Fuzzing

Capstone includes a fuzzing framework to discover unexpected behavior and crashes. The main fuzzing tool is `fuzz_disasm.c` [suite/fuzz/fuzz_disasm.c:1-114](), which uses `LLVMFuzzerTestOneInput` to disassemble arbitrary byte sequences. This fuzzer is integrated with OSS-Fuzz.

The `fuzz.py` script [suite/fuzz.py:1-127]() provides a Python-based fuzzer that disassembles random code from a specified file (defaulting to `/usr/bin/python` [suite/fuzz.py:22]()). It iterates through various architectures, modes, and syntax options, calling `md.disasm()` [suite/fuzz.py:69]() and `md.disasm_lite()` [suite/fuzz.py:76]() with different code intervals.

```mermaid
graph TD
    A[Fuzzing Input (Random Bytes)] --> B{LLVMFuzzerTestOneInput}
    B --> C{cs_open}
    C --> D{cs_option (CS_OPT_DETAIL, CS_OPT_SYNTAX)}
    D --> E{cs_disasm}
    E --> F{Iterate through cs_insn}
    F --> G{Print instruction details to /dev/null}
    G --> H{cs_free}
    H --> I{cs_close}

    subgraph Python Fuzzer
        J[Input File (e.g., /usr/bin/python)] --> K{get_code(f, size)}
        K --> L{Cs(arch, mode)}
        L --> M{md.disasm(code, 0)}
        L --> N{md.disasm_lite(code, 0)}
        M --> O[Check for errors]
        N --> O
    end
```

Sources: [suite/fuzz/fuzz_disasm.c:1-114](), [suite/fuzz.py:1-127](), [suite/fuzz.py:22](), [suite/fuzz.py:69](), [suite/fuzz.py:76]()

## Relationship to Auto-Sync

The test suite plays a critical role in verifying the correctness of Auto-Sync, a mechanism that enables easier updates and maintenance of architecture modules. Tests ensure that:

1.  Updates to architecture modules maintain compatibility
2.  New features are correctly implemented
3.  Bug fixes address the intended issues

The test suite's comprehensive coverage helps maintain Capstone's reliability across updates and architectural changes.

Sources: [docs/cs_v6_release_guide.md:1-30](), [docs/cs_v6_release_guide.md:193-203]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/CITest.yml](.github/workflows/CITest.yml)
- [.github/workflows/CrossBuilds.yml](.github/workflows/CrossBuilds.yml)
- [.github/workflows/auto-sync.yml](.github/workflows/auto-sync.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [.github/workflows/clang-format.yml](.github/workflows/clang-format.yml)
- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [ChangeLog](ChangeLog)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [pkgconfig.mk](pkgconfig.mk)

</details>



This guide provides detailed information for developers who want to contribute to, extend, or modify the Capstone Disassembly Engine. It explains the architecture of the codebase, build systems, and development workflows. For user-focused documentation on how to use Capstone, see [Core API](#2).

## Architecture Overview

Capstone is designed with a modular architecture that separates core functionality from architecture-specific implementations. This design allows for easy extension to support new CPU architectures.

```mermaid
graph TD
    A["Core Engine"] --> B["Architecture Modules"]
    A --> C["API Layer"]
    A --> D["Memory Management"]
    
    B --> B1["X86 Module"]
    B --> B2["ARM Module"]
    B --> B3["MIPS Module"]
    B --> B4["Other Architectures..."]
    
    C --> E["Public API"]
    C --> F["Language Bindings"]
    
    D --> D1["System Memory"]
    D --> D2["Custom Memory"]
    
    E --> G["User Applications"]
    F --> G
```

The core components of Capstone include:

1.  **Core Engine**: Handles initialization, cleanup, and dispatching to architecture-specific modules
2.  **Architecture Modules**: Implement disassembly for specific CPU architectures
3.  **API Layer**: Provides a consistent interface for all supported architectures
4.  **Memory Management**: Allows using system memory functions or custom allocators

Sources: [cs.c:1-476](), [cs_priv.h:1-43]()

### Disassembly Process Flow

The following diagram illustrates the disassembly process from raw machine code to assembly output:

```mermaid
flowchart TD
    A["Raw Machine Code"] --> B["cs_disasm()"]
    B --> C{"Architecture Selection"}
    
    C --> D1["X86 Disassembler"]
    C --> D2["ARM Disassembler"]
    C --> D3["Other Disassemblers..."]
    
    D1 --> E["MCInst Structure"]
    D2 --> E
    D3 --> E
    
    E --> F["Instruction Printer"]
    F --> G["Assembly Output"]
    
    subgraph "Detail Generation"
        E --> H["Register Access"]
        E --> I["Instruction Groups"]
        E --> J["Operand Details"]
    end
    
    H --> K["cs_detail Structure"]
    I --> K
    J --> K
    K --> G
```

Key steps in the disassembly process:

1.  Client provides machine code to `cs_disasm()`
2.  Code is routed to the appropriate architecture-specific disassembler
3.  Disassembler decodes instructions into MCInst internal representation
4.  Instruction printer converts MCInst to human-readable assembly
5.  Optional detail information is generated when detail mode is enabled
6.  Results are returned to the client

Sources: [cs.c:1208-1326](), [arch/X86/X86Disassembler.c:76-74]()

## Build System

Capstone supports both CMake and Make build systems, allowing developers to choose their preferred workflow.

### Makefile Build System

The Makefile build system provides a simple way to build Capstone with various options:

```mermaid
graph LR
    A["make.sh"] --> B["config.mk"]
    A --> C["Makefile"]
    
    B --> D["Architecture Selection"]
    B --> E["Build Options"]
    
    D --> F["CAPSTONE_ARCHS"]
    E --> G["CAPSTONE_DIET"]
    E --> H["CAPSTONE_X86_REDUCE"]
    E --> I["CAPSTONE_USE_SYS_DYN_MEM"]
    
    C --> J["Library Output"]
    J --> J1["libcapstone.so"]
    J --> J2["libcapstone.a"]
```

Key build options:

-   **CAPSTONE_ARCHS**: Controls which architectures to include
-   **CAPSTONE_DIET**: Reduces library size by removing detailed information
-   **CAPSTONE_X86_REDUCE**: Removes non-critical X86 instruction sets
-   **CAPSTONE_USE_SYS_DYN_MEM**: Uses system memory functions vs. custom allocators

Example build commands:

```bash
# Default build
./make.sh

# Build with only X86 and ARM support
CAPSTONE_ARCHS="x86 arm" ./make.sh

# Build in diet mode to reduce size
CAPSTONE_DIET=yes ./make.sh
```

Sources: [Makefile:1-70](), [config.mk:1-56](), [make.sh:1-145]()

### CMake Build System

CMake provides a more flexible build system with cross-platform support:

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["Configuration Options"]
    B --> C["Build Target Generation"]
    C --> D["Library Output"]
    
    B --> B1["CAPSTONE_BUILD_SHARED_LIBS"]
    B --> B2["CAPSTONE_BUILD_STATIC_LIBS"]
    B --> B3["CAPSTONE_BUILD_DIET"]
    B --> B4["CAPSTONE_X86_REDUCE"]
    B --> B5["CAPSTONE_ARCHITECTURE_DEFAULT"]
    
    D --> D1["libcapstone.so/dll"]
    D --> D2["libcapstone.a/lib"]
```

Example CMake build commands:

```bash
# Configure and build
mkdir build && cd build
cmake ..
cmake --build .

# Configure with specific options
cmake -DCAPSTONE_BUILD_DIET=ON -DCAPSTONE_X86_REDUCE=ON ..
```

Sources: [CMakeLists.txt:1-101](), [.github/workflows/CITest.yml:86-95]()

## Extending Capstone

Capstone's modular design makes it relatively straightforward to add support for new architectures or extend existing ones. This process often involves leveraging LLVM TableGen-generated files and the Auto-Sync framework. For details, see [Extending Capstone](#6.1).

### Architecture Module Structure

Each architecture module needs to implement several key components:

```mermaid
graph TD
    A["Architecture Module"] --> B["Disassembler"]
    A --> C["Instruction Printer"]
    A --> D["Mapping"]
    A --> E["Module Interface"]
    
    B --> B1["Instruction Decoder"]
    B --> B2["Operand Extractor"]
    
    C --> C1["Mnemonic Generator"]
    C --> C2["Operand Formatter"]
    
    D --> D1["Register Mapping"]
    D --> D2["Instruction Group Mapping"]
    
    E --> E1["Initialization Function"]
    E --> E2["Option Handler"]
```

Key files required for a new architecture:

1.  **XXXDisassembler**: Implements disassembly logic for the architecture
2.  **XXXInstPrinter**: Handles formatting of instructions and operands
3.  **XXXMapping**: Maps internal representations to public API structures
4.  **XXXModule**: Provides the interface between the core and architecture-specific code

Sources: [arch/X86/X86Disassembler.c:1-74](), [arch/X86/X86IntelInstPrinter.c:1-60](), [arch/X86/X86Mapping.c:1-87](), [cs.c:77-173]()

### Adding a New Architecture

To add support for a new architecture:

1.  Create a new directory under `arch/` for your architecture
2.  Implement the required components (disassembler, printer, mapping, module)
3.  Register your architecture in `cs.c` by:
    -   Adding a new architecture ID in `capstone.h`
    -   Creating a new architecture configuration in `cs.c`
    -   Updating the `all_arch` bitmask

```mermaid
flowchart TD
    A["New Architecture"] --> B["Create Directory Structure"]
    B --> C["Implement Core Components"]
    C --> D["Register in cs.c"]
    D --> E["Update Build System"]
    E --> F["Add Tests"]
    
    C --> C1["XXXDisassembler"]
    C --> C2["XXXInstPrinter"]
    C --> C3["XXXMapping"]
    C --> C4["XXXModule"]
    
    D --> D1["Add to cs_arch enum"]
    D --> D2["Create CS_ARCH_CONFIG_XXX"]
    D --> D3["Update all_arch bitmask"]
    
    E --> E1["Update Makefile"]
    E --> E2["Update CMakeLists.txt"]
```

Sources: [cs.c:77-173](), [cs.c:477-526](), [include/capstone/capstone.h:75-108]()

## Development Workflow

### Environment Setup

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/capstone-engine/capstone.git
    cd capstone
    ```

2.  **Build the library**:
    ```bash
    # Using Make
    make
    
    # Or using CMake
    mkdir build && cd build
    cmake ..
    cmake --build .
    ```

3.  **Run tests**:
    ```bash
    make test      # For Make build
    # Or
    cd build && ctest    # For CMake build
    ```

### Contribution Guidelines

Capstone encourages community contributions. The development workflow involves adhering to coding standards, utilizing GitHub features for collaboration, and ensuring code quality through automated tests. For details, see [Contributing](#6.2).

1.  **Code Style**: Follow the existing code style. Capstone uses `clang-format` for code formatting and `clang-tidy` for static analysis. These are enforced via GitHub Actions [`.github/workflows/clang-format.yml`]() and [`.github/workflows/clang-tidy.yml`]().
2.  **Testing**: Add tests for any new functionality.
3.  **Documentation**: Document public APIs and any complex logic.
4.  **Pull Requests**: Submit PRs against the main branch. GitHub's `labeler.yml` [`.github/labeler.yml`]() automatically categorizes changes based on file paths.

## Testing

Capstone uses several testing mechanisms to ensure quality:

```mermaid
graph TD
    A["Testing"] --> B["Unit Tests"]
    A --> C["Regression Tests"]
    A --> D["Fuzzing"]
    A --> E["Cross-Compilation Tests"]
    A --> F["Static Analysis"]
    
    B --> B1["Test Individual Components"]
    C --> C1["Test against Known Instructions"]
    D --> D1["Test with Randomized Inputs"]
    E --> E1["Test on Different Architectures/OS"]
    F --> F1["Code Quality Checks"]
    
    B1 --> G["cstest Tool"]
    C1 --> H["test_* Programs"]
    D1 --> I["Fuzzing Corpus"]
    E1 --> J["QEMU Emulation"]
    F1 --> K["clang-tidy"]
```

### Running Tests

The CI pipeline runs multiple test configurations, including unit tests, integration tests, and sanitizer checks [`.github/workflows/CITest.yml`](). Cross-compilation tests are also performed for various targets [`.github/workflows/CrossBuilds.yml`]().

1.  **Unit tests**: Test basic functionality.
2.  **Regression tests**: Ensure existing features work correctly.
3.  **Fuzzing**: Test with random inputs to find edge cases [`.github/workflows/fuzz.yml`]().
4.  **Sanitizer tests**: Detect memory errors and undefined behavior.
5.  **Cross-compilation tests**: Verify builds and basic functionality on different target architectures and operating systems.

You can run the same tests locally:

```bash
# Run basic tests
make test

# Run fuzzing tests
make checkfuzz
```

Sources: [.github/workflows/CITest.yml:101-102](), [Makefile:600-619](), [.github/workflows/CrossBuilds.yml:1-201](), [.github/workflows/fuzz.yml:1-24]()

### Adding Tests

When adding a new feature or fixing a bug:

1.  Add test cases to `suite/test_*.c` to verify the functionality.
2.  For architecture-specific features, add tests to the appropriate architecture test file.
3.  For fuzzing, consider adding new samples to the fuzzing corpus.

## Release Process

Capstone follows a versioning scheme defined in `pkgconfig.mk` [pkgconfig.mk:4-13]() and `capstone.h`. The `ChangeLog` file [ChangeLog:1-80]() tracks all changes for each release. For details, see [Maintenance and Release Process](#6.3).

```mermaid
graph LR
    A["Version Components"] --> B["API Version"]
    A --> C["Package Version"]
    
    B --> B1["CS_API_MAJOR"]
    B --> B2["CS_API_MINOR"]
    
    C --> C1["PKG_MAJOR"]
    C --> C2["PKG_MINOR"]
    C --> C3["PKG_EXTRA"]
    C --> C4["PKG_TAG"]
```

The release process involves:

1.  Updating version numbers in `pkgconfig.mk` [pkgconfig.mk:4-13]() and header files.
2.  Creating a changelog of new features, improvements, and bug fixes in `ChangeLog` [ChangeLog:1-80]().
3.  Creating release packages (source tarball, binaries) via GitHub Actions [`.github/workflows/build_release.yml`]().
4.  Publishing Python wheels to PyPI [`.github/workflows/build-wheels-publish.yml`]().
5.  Updating documentation.

Sources: [include/capstone/capstone.h:51-62](), [CMakeLists.txt:22-37](), [pkgconfig.mk:4-13](), [ChangeLog:1-80](), [`.github/workflows/build_release.yml:1-152`](), [`.github/workflows/build-wheels-publish.yml:1-176`]()

---

This Developer Guide provides an overview of Capstone's architecture and development processes. For more detailed information on specific topics, refer to the appropriate child pages:

*   [Extending Capstone](#6.1)
*   [Contributing](#6.2)
*   [Maintenance and Release Process](#6.3)

---

# Page: Extending Capstone

# Extending Capstone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/AArch64/AArch64Module.c](arch/AArch64/AArch64Module.c)
- [arch/ARM/ARMGenCSMappingInsn.inc](arch/ARM/ARMGenCSMappingInsn.inc)
- [arch/ARM/ARMGenCSMappingInsnName.inc](arch/ARM/ARMGenCSMappingInsnName.inc)
- [arch/ARM/ARMGenCSMappingInsnOp.inc](arch/ARM/ARMGenCSMappingInsnOp.inc)
- [arch/ARM/ARMModule.c](arch/ARM/ARMModule.c)
- [arch/Mips/MipsModule.c](arch/Mips/MipsModule.c)
- [arch/PowerPC/PPCModule.c](arch/PowerPC/PPCModule.c)
- [arch/Sparc/SparcModule.c](arch/Sparc/SparcModule.c)
- [arch/SystemZ/SystemZModule.c](arch/SystemZ/SystemZModule.c)
- [arch/X86/X86Module.c](arch/X86/X86Module.c)
- [arch/XCore/XCoreModule.c](arch/XCore/XCoreModule.c)
- [suite/auto-sync/.gitignore](suite/auto-sync/.gitignore)
- [suite/auto-sync/ARCHITECTURE.md](suite/auto-sync/ARCHITECTURE.md)
- [suite/auto-sync/README.md](suite/auto-sync/README.md)
- [suite/auto-sync/RefactorGuide.md](suite/auto-sync/RefactorGuide.md)
- [suite/auto-sync/inc_patches/ARM/01_LDM_reg_lists_write_attribute.patch](suite/auto-sync/inc_patches/ARM/01_LDM_reg_lists_write_attribute.patch)
- [suite/auto-sync/inc_patches/ARM/04_tPOP_reg_lists_write_attribute.patch](suite/auto-sync/inc_patches/ARM/04_tPOP_reg_lists_write_attribute.patch)
- [suite/auto-sync/intro.md](suite/auto-sync/intro.md)
- [suite/auto-sync/pyproject.toml](suite/auto-sync/pyproject.toml)
- [suite/auto-sync/src/autosync/ASUpdater.py](suite/auto-sync/src/autosync/ASUpdater.py)
- [suite/auto-sync/src/autosync/IncGenerator.py](suite/auto-sync/src/autosync/IncGenerator.py)
- [suite/auto-sync/src/autosync/MCUpdater.py](suite/auto-sync/src/autosync/MCUpdater.py)
- [suite/auto-sync/src/autosync/Tests/MCUpdaterTests/expected/fuzz/test_a.txt.cs](suite/auto-sync/src/autosync/Tests/MCUpdaterTests/expected/fuzz/test_a.txt.cs)
- [suite/auto-sync/src/autosync/Tests/MCUpdaterTests/expected/fuzz/test_b.txt.cs](suite/auto-sync/src/autosync/Tests/MCUpdaterTests/expected/fuzz/test_b.txt.cs)
- [suite/auto-sync/src/autosync/Tests/test_mcupdater.py](suite/auto-sync/src/autosync/Tests/test_mcupdater.py)
- [suite/auto-sync/src/autosync/cpptranslator/CppTranslator.py](suite/auto-sync/src/autosync/cpptranslator/CppTranslator.py)
- [suite/auto-sync/src/autosync/cpptranslator/Differ.py](suite/auto-sync/src/autosync/cpptranslator/Differ.py)
- [suite/auto-sync/src/autosync/cpptranslator/TemplateCollector.py](suite/auto-sync/src/autosync/cpptranslator/TemplateCollector.py)
- [suite/auto-sync/src/autosync/cpptranslator/Tests/test_patches.py](suite/auto-sync/src/autosync/cpptranslator/Tests/test_patches.py)
- [suite/auto-sync/src/autosync/cpptranslator/patches/AddCSDetail.py](suite/auto-sync/src/autosync/cpptranslator/patches/AddCSDetail.py)
- [suite/auto-sync/src/autosync/cpptranslator/patches/BitCastStdArray.py](suite/auto-sync/src/autosync/cpptranslator/patches/BitCastStdArray.py)
- [suite/auto-sync/src/autosync/cpptranslator/patches/StreamOperation.py](suite/auto-sync/src/autosync/cpptranslator/patches/StreamOperation.py)
- [suite/auto-sync/src/autosync/cpptranslator/tree_sitter_compatibility.py](suite/auto-sync/src/autosync/cpptranslator/tree_sitter_compatibility.py)
- [suite/auto-sync/src/autosync/path_vars.json](suite/auto-sync/src/autosync/path_vars.json)
- [tests/details/arm.yaml](tests/details/arm.yaml)

</details>



This document provides a technical guide for developers who want to extend the Capstone Disassembly Engine by adding support for new CPU architectures or extending the capabilities of existing architectures. For information about using the Capstone API, see [Core API](#2).

Capstone's modular architecture makes it possible to add new architectures while maintaining a consistent API across all supported platforms. This guide explains the architecture of Capstone and details the steps required to extend it.

## Architecture Overview

Capstone is designed with a modular architecture that separates the core engine from architecture-specific components. This design allows developers to add new architectures without modifying the core engine.

```mermaid
graph TD
    subgraph "Core Components"
        A["Core Engine"] --> B["API Layer"]
        A --> C["Memory Management"]
        A --> D["MCInst System"]
    end

    subgraph "Architecture Modules"
        B --> E["Architecture #1"]
        B --> F["Architecture #2"]
        B --> G["New Architecture"]

        E --> E1["Disassembler"]
        E --> E2["Instruction Printer"]
        E --> E3["Mapping"]

        F --> F1["Disassembler"]
        F --> F2["Instruction Printer"]
        F --> F3["Mapping"]

        G --> G1["Disassembler"]
        G --> G2["Instruction Printer"]
        G --> G3["Mapping"]
    end

    subgraph "Generated Tables"
        H["Instruction Info"]
        I["Register Info"]
        J["Disassembly Tables"]
    end

    E1 --> H
    E1 --> J
    E2 --> I
    F1 --> H
    F1 --> J
    F2 --> I
    G1 --> H
    G1 --> J
    G2 --> I
```

Sources: [arch/X86/X86Module.c:13-44](), [arch/Mips/MipsModule.c:13-36](), [arch/ARM/ARMModule.c:13-35](), [arch/PowerPC/PPCModule.c:11-30](), [arch/AArch64/AArch64Module.c:12-33](), [arch/Sparc/SparcModule.c:11-31](), [arch/SystemZ/SystemZModule.c:11-30](), [arch/XCore/XCoreModule.c:13-34]()

## Disassembly Process Flow

The following diagram illustrates the disassembly process from raw machine code to assembly output:

```mermaid
flowchart TD
    A["Raw Machine Code"] --> B["Decode"]
    B --> C["MCInst Representation"]
    C --> D["Mapping"]
    D --> E["Instruction Details"]
    E --> F["Assembly Output"]

    subgraph "Architecture-Specific"
        B
        D
    end

    subgraph "Common Representation"
        C
    end

    subgraph "Output Generation"
        E
        F
    end
```

Sources: [arch/X86/X86Module.c:26](), [arch/Mips/MipsModule.c:29](), [arch/ARM/ARMModule.c:33](), [arch/PowerPC/PPCModule.c:22](), [arch/AArch64/AArch64Module.c:23](), [arch/Sparc/SparcModule.c:22](), [arch/SystemZ/SystemZModule.c:22](), [arch/XCore/XCoreModule.c:24]()

## Adding a New Architecture

To add support for a new architecture, you need to create several key components. Capstone leverages a two-component module pattern for each architecture, consisting of a disassembler and an instruction printer, along with a mapping layer. Many of these components, especially for newer architectures, are derived from LLVM's TableGen-generated files and C++ code translated to C.

### 1. Directory Structure

Create a new directory under the `arch/` folder with your architecture name:

```
arch/
  NewArch/
    NewArchDisassembler.c
    NewArchDisassembler.h
    NewArchInstPrinter.c
    NewArchInstPrinter.h
    NewArchMapping.c
    NewArchMapping.h
    NewArchModule.c
    ...
```

### 2. Required Components

Each architecture needs to implement the following components:

| Component | Purpose | Examples |
|-----------|---------|----------|
| Disassembler | Converts binary code to `MCInst` representation | `X86Disassembler.c`, `ARMDisassembler.c` |
| Instruction Printer | Renders `MCInst` into assembly language | `X86IntelInstPrinter.c`, `ARMInstPrinter.c` |
| Mapping | Maps between internal IDs and public representation, sets instruction details | `X86Mapping.c`, `ARMMapping.c` |
| Module | Initializes the architecture-specific functions and options for the Capstone core | `X86Module.c`, `ARMModule.c` |
| Architecture Info | Defines registers, instructions, and other details (often TableGen-generated) | `X86GenInstrInfo.inc`, `ARMGenRegisterInfo.inc` |

Sources: [suite/auto-sync/README.md:125-148]()

### 3. Implementing the Disassembler

The disassembler is responsible for decoding binary machine code into Capstone's internal `MCInst` representation. This typically involves:

```mermaid
graph TD
    A["Raw Machine Code"] --> B["Decode Instructions"]
    B --> C["Create MCInst"]
    C --> D["Set Operands"]
    D --> E["Set Instruction ID"]

    subgraph "Instruction Decoding"
        B
    end

    subgraph "MCInst Creation"
        C
        D
        E
    end
```

The disassembler must implement the following key functions:

- An initialization function (e.g., `X86_init` [arch/X86/X86Module.c:20]())
- A disassembly function that decodes machine code (e.g., `X86_getInstruction` [arch/X86/X86Module.c:26]())
- Methods to populate the `MCInst` structure

For architectures using Auto-Sync, the disassembler files like `<ARCH>Disassembler.*` are often translated from LLVM C++ sources to C. [suite/auto-sync/README.md:125]()

### 4. Implementing the Instruction Printer

The instruction printer converts the `MCInst` representation into human-readable assembly language. It needs to:

- Format the instruction mnemonic
- Format the operands according to the assembly syntax
- Handle any architecture-specific formatting requirements

Here's a sample pattern from existing instruction printers:

```mermaid
graph TD
    A["MCInst"] --> B["Get Instruction Info"]
    B --> C["Print Mnemonic"]
    C --> D["Print Operands"]
    D --> E["Final Assembly String"]

    subgraph "Get Instruction Details"
        B
    end

    subgraph "Format Output"
        C
        D
    end
```

The instruction printer functions (e.g., `X86_Intel_printInst` [arch/X86/X86Module.c:23](), `Mips_printer` [arch/Mips/MipsModule.c:22]()) are assigned to the `ud->printer` field in the architecture's `_global_init` function. For Auto-Sync enabled architectures, files like `<ARCH>InstPrinter.*` are translated from LLVM. [suite/auto-sync/README.md:126]()

### 5. Implementing the Mapping Layer

The mapping layer connects your architecture's internal details to Capstone's public API. Key files include:

- `NewArchMapping.c`: Contains mappings between internal IDs and public IDs, and sets instruction details.
- `NewArchMapping.h`: Declares mapping functions and structures.

The mapping layer handles:

- Instruction name mapping (e.g., `X86_insn_name` [arch/X86/X86Module.c:29]())
- Register name mapping (e.g., `X86_reg_name` [arch/X86/X86Module.c:27]())
- Operand type mapping
- Instruction group mapping (e.g., `X86_group_name` [arch/X86/X86Module.c:30]())
- Register access information (e.g., `X86_reg_access` [arch/X86/X86Module.c:33]())

This layer is crucial for providing the detailed instruction information accessible via `cs_detail`. [suite/auto-sync/README.md:146]()

### 6. Implementing the Module Interface

Each architecture needs a `_global_init` function (e.g., `X86_global_init` [arch/X86/X86Module.c:13-44](), `ARM_global_init` [arch/ARM/ARMModule.c:13-35]()) and an `_option` function (e.g., `X86_option` [arch/X86/X86Module.c:46-96](), `ARM_option` [arch/ARM/ARMModule.c:38-52]()).

The `_global_init` function is responsible for:
- Allocating and initializing `MCRegisterInfo` (e.g., [arch/X86/X86Module.c:16-20]())
- Setting up function pointers for the disassembler, printer, register/instruction/group name lookups, and post-printer (e.g., [arch/X86/X86Module.c:23-34]())
- Setting initial disassembly mode and syntax (e.g., [arch/X86/X86Module.c:23-24]())
- Building architecture-specific lookup tables (e.g., `X86_build_lookup_tables` [arch/X86/X86Module.c:41]())

The `_option` function handles configuration changes for the architecture, such as setting the disassembly mode or syntax (e.g., [arch/X86/X86Module.c:51-92]()).

## MCInst: The Common Representation

The `MCInst` structure is the central representation used throughout Capstone to represent instructions. Understanding this structure is crucial for adding a new architecture.

```mermaid
classDiagram
    class MCInst {
        +unsigned Opcode
        +unsigned OpcodePub
        +MCOperand Operands[]
        +unsigned size
        +uint64_t address
        +cs_detail* detail
        +bool has_imm
        +uint8_t op1_size
        +char assembly[]
        +void init(cs_arch arch)
        +void setOpcode(unsigned Op)
        +unsigned getOpcode()
    }

    class MCOperand {
        +enum Kind
        +union {
            unsigned RegVal
            int64_t ImmVal
            double FPImmVal
            void* ExprVal
        }
        +bool isReg()
        +bool isImm()
        +bool isFPImm()
    }

    MCInst "1" --> "*" MCOperand
```

Sources: [MCInst.h:33-122](), [MCInst.c:19-41]()

## Extending Existing Architectures

Adding new instructions or features to an existing architecture requires:

1. Updating disassembly tables.
2. Adding instruction definitions.
3. Updating mapping tables.
4. Implementing instruction printing.
5. Potentially updating `_global_init` or `_option` functions in the `Module.c` file.

### Example: Adding X86 Instructions

To add a new X86 instruction:

1. Locate the appropriate decode tables in `X86DisassemblerDecoderCommon.h`.
2. Add instruction ID entry in `X86GenInstrInfo.inc`.
3. Update instruction mapping in `X86MappingInsn.inc`.
4. Implement instruction printing in `X86IntelInstPrinter.c` and/or `X86ATTInstPrinter.c`.
5. Update `X86_build_lookup_tables` if new instruction lookup logic is needed.

Sources: [arch/X86/X86Module.c:41]()

## LLVM TableGen-Generated Files and Auto-Sync

Capstone heavily relies on LLVM's TableGen (`llvm-tblgen`) to generate architecture-specific data structures and code. This includes instruction definitions, register information, and disassembler tables.

### Role of LLVM TableGen

`llvm-tblgen` processes `.td` (TableGen Definition) files to generate C/C++ source code. In Capstone, these generated files typically have a `.inc` extension and are crucial for defining the instruction set architecture (ISA) details.

Examples of generated files:
- `<ARCH>GenInstrInfo.inc`: Instruction information.
- `<ARCH>GenRegisterInfo.inc`: Register information.
- `<ARCH>GenDisassemblerTables.inc`: Disassembler lookup tables.
- `<ARCH>GenCSMappingInsn.inc`: Capstone-specific instruction mapping data. [arch/ARM/ARMGenCSMappingInsn.inc]()
- `<ARCH>GenCSMappingInsnOp.inc`: Capstone-specific instruction operand mapping data. [arch/ARM/ARMGenCSMappingInsnOp.inc]()
- `<ARCH>GenCSMappingInsnName.inc`: Capstone-specific instruction name mapping data. [arch/ARM/ARMGenCSMappingInsnName.inc]()

The `CS` prefix in some `.inc` files (e.g., `ARMGenCSMappingInsnOp.inc`) indicates that these are additional details generated specifically for Capstone, distinct from the core LLVM-generated files. [suite/auto-sync/README.md:137-139]()

### The Auto-Sync Framework

The `Auto-Sync` framework is Capstone's architecture update tool, designed to keep Capstone's architecture modules synchronized with upstream LLVM releases. Since Capstone's architecture modules often use code derived from LLVM, `Auto-Sync` automates much of the update process. [suite/auto-sync/README.md:6-10]()

**Components of Auto-Sync:**

1.  **`ASUpdater.py`**: The main script for running the Auto-Sync process. [suite/auto-sync/src/autosync/ASUpdater.py:37]()
2.  **`IncGenerator`**: Generates the Capstone-specific `.inc` files using `llvm-tblgen`. [suite/auto-sync/src/autosync/ASUpdater.py:76]()
3.  **`CppTranslator`**: Translates LLVM C++ source files (like disassemblers and instruction printers) into C code compatible with Capstone. [suite/auto-sync/src/autosync/ASUpdater.py:164-167]()
4.  **`Differ`**: Compares translated files with existing Capstone files and applies patches. [suite/auto-sync/src/autosync/ASUpdater.py:173-175]()
5.  **`MCUpdater`**: Generates regression tests using `llvm-mc`. [suite/auto-sync/src/autosync/ASUpdater.py:83-91]()
6.  **`HeaderPatcher`**: Patches generated `.inc` files into the main architecture header. [suite/auto-sync/src/autosync/ASUpdater.py:102-110]()

**Auto-Sync Workflow:**

```mermaid
graph TD
    A["LLVM Source Code (.td, .cpp)"] --> B["IncGenerator (llvm-tblgen)"]
    A --> C["CppTranslator"]
    B --> D["<ARCH>GenCS*.inc files"]
    C --> E["Translated C files (<ARCH>Disassembler.c, <ARCH>InstPrinter.c)"]
    D --> F["HeaderPatcher"]
    E --> G["Differ"]
    F --> H["Capstone Public Headers (<ARCH>.h)"]
    G --> I["Capstone Architecture Module (arch/<ARCH>/)"]
    I --> J["Build Capstone"]
    J --> K["Fix Build Errors (Manual)"]
    K --> L["MCUpdater (llvm-mc)"]
    L --> M["Regression Tests"]

    subgraph "Auto-Sync Framework"
        B
        C
        D
        E
        F
        G
        L
    end
```

Sources: [suite/auto-sync/README.md:7-10](), [suite/auto-sync/README.md:119-148](), [suite/auto-sync/src/autosync/ASUpdater.py:178-193]()

### CppTranslator Tool

The `CppTranslator` is a key component of `Auto-Sync`. It takes LLVM C++ source files, which contain the core disassembly and printing logic, and translates them into C code. This allows Capstone to reuse a significant portion of LLVM's highly optimized and well-maintained architecture support without requiring a C++ compiler for Capstone itself. [suite/auto-sync/README.md:152]()

The translation process is not always perfect, and manual intervention is often required to fix build errors after translation. [suite/auto-sync/README.md:89-91]()

## Integration with Capstone Core

Finally, to integrate your architecture with Capstone's core:

1.  Update `cs_arch` enum in `include/capstone/capstone.h`.
2.  Add architecture setup in `cs.c` by including your `NewArchModule.h` and adding an entry to the `cs_arch_init` array.
3.  Update build system (Makefile, CMakeLists.txt) to compile your new architecture files.
4.  Add header files for the public API (e.g., `capstone/newarch.h`).

```mermaid
graph TD
    A["New Architecture Module"] --> B["Update cs_arch enum"]
    B --> C["Add setup in cs.c"]
    C --> D["Update build system"]
    D --> E["Add public headers"]
    E --> F["Test integration"]
```

## Best Practices

When extending Capstone, follow these best practices:

1.  **Maintain API consistency**: Follow existing patterns for function naming and behavior.
2.  **Error handling**: Implement proper bounds checking and error handling.
3.  **Documentation**: Document architecture-specific details and limitations.
4.  **Testing**: Create comprehensive tests for your extensions, especially using the `MCUpdater` for regression tests. [suite/auto-sync/src/autosync/ASUpdater.py:191-193]()
5.  **Performance**: Consider the performance impact of your implementation.

Sources: [arch/X86/X86Module.c:15-21](), [arch/ARM/ARMModule.c:15-21]()

## Testing Your Extension

Capstone includes a testing framework that you can extend for your architecture:

1.  Add test cases in the appropriate format (e.g., YAML files like [tests/details/arm.yaml]()).
2.  Run the test suite against your implementation.
3.  Fix any discrepancies.
4.  Submit your changes.

The `MCUpdater` component of `Auto-Sync` can generate regression tests from LLVM's `llvm-mc` tool, which is highly recommended for new architectures. [suite/auto-sync/README.md:50-56]()

Sources: [suite/auto-sync/src/autosync/ASUpdater.py:191-193](), [tests/details/arm.yaml:1-250]()

## Conclusion

Extending Capstone to support a new architecture or adding features to existing ones requires understanding the modular design of the system and implementing the necessary components. The `Auto-Sync` framework and `CppTranslator` tool significantly streamline this process by leveraging LLVM's existing architecture support. By following the patterns established by existing architectures and utilizing the provided tools, you can successfully integrate your extensions with the Capstone ecosystem.

Remember that each architecture has its unique characteristics, so you may need to adapt these guidelines to suit your specific requirements. Always refer to the existing implementation for guidance.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report_asm.md](.github/ISSUE_TEMPLATE/bug_report_asm.md)
- [.github/ISSUE_TEMPLATE/bug_report_general.md](.github/ISSUE_TEMPLATE/bug_report_general.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/CITest.yml](.github/workflows/CITest.yml)
- [.github/workflows/CrossBuilds.yml](.github/workflows/CrossBuilds.yml)
- [.github/workflows/auto-sync.yml](.github/workflows/auto-sync.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [.github/workflows/clang-format.yml](.github/workflows/clang-format.yml)
- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [BUILDING.md](BUILDING.md)
- [CPackConfig.cmake](CPackConfig.cmake)
- [CPackConfig.txt](CPackConfig.txt)
- [cross_configs/README.md](cross_configs/README.md)
- [cross_configs/linux_mips64_ubuntu24.cmake](cross_configs/linux_mips64_ubuntu24.cmake)
- [cross_configs/linux_mips_ubuntu24.cmake](cross_configs/linux_mips_ubuntu24.cmake)
- [cross_configs/linux_ppc64_ubuntu24.cmake](cross_configs/linux_ppc64_ubuntu24.cmake)
- [cross_configs/linux_s390x_fedora42.cmake](cross_configs/linux_s390x_fedora42.cmake)
- [cross_configs/linux_s390x_ubuntu24.cmake](cross_configs/linux_s390x_ubuntu24.cmake)
- [cross_configs/linux_x86.cmake](cross_configs/linux_x86.cmake)

</details>



This guide outlines how to contribute to the Capstone Engine project, focusing on coding standards, testing requirements, and best practices for submitting contributions. For information about extending Capstone with new architectures or features, please see [Extending Capstone](#6.1). For details on the maintenance and release process, refer to [Maintenance and Release Process](#6.3).

## Getting Started

Capstone is a multi-architecture disassembly framework that provides a clean API for analyzing machine code from various CPU architectures. Contributing to Capstone requires an understanding of the project's architecture, build system, and code organization.

```mermaid
flowchart TD
    A["Fork Capstone Repository"] --> B["Set Up Development Environment"]
    B --> C["Make Code Changes"]
    C --> D["Write/Update Tests"]
    D --> E["Run Clang-Tidy"]
    E --> F["Submit Pull Request"]
    F --> G["CI Testing"]
    G --> H["Code Review"]
    H --> I["Merge"]
```

Sources: [.github/workflows/CITest.yml](), [.github/workflows/clang-tidy.yml]()

## Development Environment Setup

Before contributing to Capstone, set up your development environment:

1.  **Fork and Clone**: Fork the Capstone repository and clone it to your local machine.
2.  **Build System**: CMake is the preferred build system (Make is deprecated).

    ```bash
    mkdir build && cd build
    cmake ..
    cmake --build .
    ```

3.  **Dependencies**: No external dependencies are required beyond a C compiler and CMake.

Sources: [BUILDING.md:10-13]()

## Coding Standards

Capstone follows strict coding standards to maintain code quality and consistency:

1.  **Code Style**:
    *   Use consistent indentation (tabs or spaces based on file convention)
    *   Follow existing naming conventions
    *   Add appropriate comments, especially for complex logic

2.  **Architecture-Specific Code**:
    *   Keep code modular and isolated by architecture
    *   Follow the auto-sync pattern for architecture modules where applicable

3.  **API Compatibility**:
    *   Maintain backward compatibility when possible
    *   Document any breaking changes

## The Mapping System

Capstone uses a mapping system to translate between internal representations and the public API. Understanding this system is crucial for contributing to architecture-specific modules.

```mermaid
classDiagram
    class insn_map {
        +unsigned short id
        +unsigned short mapid
        +uint16_t regs_use[MAX_IMPL_R_REGS]
        +uint16_t regs_mod[MAX_IMPL_W_REGS]
        +unsigned char groups[MAX_NUM_GROUPS]
        +bool branch
        +bool indirect_branch
        +union suppl_info
    }
    class name_map {
        +unsigned int id
        +const char *name
    }
    class map_insn_ops {
        +mapping_op ops[MAX_NO_INSN_MAP_OPS]
    }
    class mapping_op {
        +uint8_t type
        +uint8_t access
        +uint8_t dtypes[MAX_NO_DATA_TYPES]
    }
    class cs_enum_id_map {
        +const char *str
        +uint64_t val
    }
    
    insn_map -- name_map : "maps using"
    mapping_op -- map_insn_ops : "contained in"
```

Sources: [Mapping.h:18-40](), [Mapping.h:105-108](), [Mapping.h:60-67](), [Mapping.h:52-59](), [Mapping.h:291-295]()

Key functions in the mapping system:

1.  **Instruction Mapping**:
    *   `insn_find`: Find an instruction in the mapping table
    *   `map_cs_id`: Map Capstone instruction ID to MCInst opcode

2.  **Register and Group Mapping**:
    *   `map_add_implicit_read`/`map_add_implicit_write`: Add implicit register reads/writes
    *   `map_implicit_reads`/`map_implicit_writes`: Map implicit register operations
    *   `add_group`/`map_groups`: Add/map instruction groups

3.  **Name Mapping**:
    *   `name2id`: Map a name to an ID
    *   `id2name`: Map an ID to a name

Sources: [Mapping.c:28-38](), [Mapping.c:288-298](), [Mapping.c:95-112](), [Mapping.c:140-164](), [Mapping.c:195-214](), [Mapping.c:42-74]()

## Auto-Sync Mechanism

Auto-Sync is a key feature in Capstone v6 that facilitates updates to architecture modules by automating the synchronization with LLVM code. When contributing to Auto-Sync modules, understand how this mechanism works.

```mermaid
flowchart TD
    A["LLVM Backend Code"] --> B["Auto-Sync Scripts"]
    B --> C["Generated Capstone Files"]
    C --> D["Architecture Module"]
    E["Manual Patches"] --> D
    D --> F["Build Process"]
    F --> G["Testing"]
    
    subgraph "Auto-Sync Workflow"
        A
        B
        C
    end
    
    subgraph "Contribution Workflow"
        D
        E
        F
        G
    end
```

Sources: [.github/workflows/auto-sync.yml]()

### Auto-Sync Compatible Architectures

Auto-Sync is currently implemented for the following architectures:
*   AArch64
*   Alpha
*   ARC
*   ARM
*   LoongArch
*   Mips
*   PowerPC
*   SystemZ
*   TriCore
*   Xtensa

When contributing to these architectures, be aware of the Auto-Sync workflow and how it impacts your changes.

Sources: [.github/workflows/auto-sync.yml:74-85]()

## Testing Framework

Comprehensive testing is a critical part of contributing to Capstone. The project uses a robust testing framework for verifying functionality across different architectures.

```mermaid
flowchart TD
    A["YAML Test Files"] --> B["Test Runner"]
    B --> C["Unit Tests"]
    B --> D["Integration Tests"]
    B --> E["MCTests"]
    B --> F["Detail Tests"]
    B --> G["Issue Tests"]
    B --> H["Feature Tests"]
    
    I["Clang-Tidy"] --> J["Static Analysis"]
    K["ASAN/UBSAN"] --> L["Memory/Behavior Analysis"]
    
    subgraph "Test Categories"
        C
        D
        E
        F
        G
        H
    end
    
    subgraph "Code Quality Tools"
        I
        J
        K
        L
    end
```

Sources: [.github/workflows/CITest.yml:137-180](), [.github/workflows/clang-tidy.yml:38-43]()

### Writing Tests

Tests in Capstone are primarily written in YAML format, specifying:
*   Input bytes
*   Architecture and mode
*   Expected disassembly output
*   Expected detail information (for detail tests)

Example test structure:
```yaml
test_cases:
  - input:
      bytes: [ 0x55, 0x48, 0x8b, 0x05 ]
      arch: "CS_ARCH_X86"
      options: [ CS_OPT_DETAIL, CS_MODE_64 ]
      address: 0x1000
    expected:
      insns:
        - asm_text: "push rbp"
          details:
            regs_impl_read: [ rsp ]
            regs_impl_write: [ rsp ]
```

### Testing Issues

When fixing bugs, create or update tests to verify the fix and prevent regression. Each test should:
1.  Reproduce the issue
2.  Verify the correct behavior after your fix
3.  Include relevant comment linking to the issue number

Sources: [.github/ISSUE_TEMPLATE/bug_report_general.md](), [.github/ISSUE_TEMPLATE/bug_report_asm]()

## Continuous Integration

Capstone uses GitHub Actions for CI testing. Your contributions will be automatically tested in various configurations:

1.  **Linux Builds**:
    *   Ubuntu with Make
    *   Ubuntu with CMake
    *   Ubuntu with ASAN enabled
    *   Cross-compilation tests for s390x, Mips, Mips64el, PPC64, ARM, Windows i686 mingw, Android arm64-v8a.

2.  **Windows Builds**:
    *   Windows with MSVC 64-bit

The CI process runs multiple test suites:
*   Unit tests
*   Integration tests
*   Architecture-specific tests
*   Memory safety tests (with Valgrind and ASAN)
*   Code quality checks (with clang-tidy)
*   Fuzzing tests

Sources: [.github/workflows/CITest.yml:32-194](), [.github/workflows/clang-tidy.yml:1-49](), [.github/workflows/CrossBuilds.yml:32-201](), [.github/workflows/fuzz.yml:1-24]()

### Using Clang-Tidy

Clang-Tidy is used to enforce code quality. Run the clang-tidy checks locally before submitting your PR:

```bash
mkdir build && cd build
CC=clang cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON ..
cd ..
./suite/run_clang_tidy.sh build
```

Address any warnings before submitting your changes.

Sources: [.github/workflows/clang-tidy.yml:27-43]()

### Using Clang-Format

Capstone also uses `clang-format` to enforce code style. The CI workflow `clang-format.yml` checks for formatting issues.

```bash
# To check formatting
clang-format --dry-run --Werror <file>

# To fix formatting
clang-format -i <file>
```

Sources: [.github/workflows/clang-format.yml]()

### Coverity Scan

Capstone uses Coverity Scan for static analysis. This is run on a schedule (every Monday at midnight UTC) or can be triggered manually. The process involves:
1.  Downloading the Coverity Build Tool.
2.  Building the project with `cov-build`.
3.  Archiving the analysis results into `capstone.tgz`.
4.  Uploading `capstone.tgz` to Coverity Scan.

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant CS as "Coverity Scan"
    
    GHA->>GHA: Trigger (Schedule/Manual)
    GHA->>GHA: Checkout repository
    GHA->>GHA: Download Coverity Build Tool
    GHA->>GHA: Install build dependencies (cmake)
    GHA->>GHA: Configure project with CMake
    GHA->>GHA: Build project with "cov-build"
    GHA->>GHA: Archive results to "capstone.tgz"
    GHA->>GHA: Upload "capstone.tgz" artifact
    GHA->>CS: Submit "capstone.tgz" to Coverity Scan
```

Sources: [.github/workflows/coverity.yml:1-61]()

## Pull Request Process

When submitting a pull request:

1.  **Describe Changes**: Clearly describe what your changes do and why they're needed
2.  **Reference Issues**: Link to any related issues
3.  **Include Tests**: Add appropriate tests for your changes
4.  **Check CI**: Ensure CI passes on your PR
5.  **Review Feedback**: Address review feedback promptly

```mermaid
sequenceDiagram
    participant A as "Contributor"
    participant B as "Capstone CI"
    participant C as "Maintainers"
    
    A->>A: Make changes & add tests
    A->>A: Run local tests
    A->>A: Run clang-tidy
    A->>B: Submit PR
    B->>B: Run CI tests
    B-->>A: Test results
    alt Tests fail
        A->>A: Fix issues
        A->>B: Update PR
        B->>B: Run CI tests again
    end
    B->>C: Request review
    C-->>A: Review feedback
    A->>A: Address feedback
    A->>B: Update PR
    C->>C: Final review
    C->>B: Merge PR
```

Sources: [.github/workflows/CITest.yml:18-30](), [.github/workflows/clang-tidy.yml:8-13](), [.github/PULL_REQUEST_TEMPLATE.md]()

### Labeler

The Capstone project uses a GitHub Action labeler to automatically apply labels to pull requests based on the files changed. This helps categorize PRs and streamline the review process.

```mermaid
graph TD
    A[Pull Request Opened/Updated] --> B{Files Changed?};
    B -- suite/auto-sync/** --> C[Apply "Auto-Sync-files" label];
    B -- MC*.[ch] --> D[Apply "LLVM-core-files" label];
    B -- arch/*/*.inc --> E[Apply "LLVM-generated-files" label];
    B -- **/*.md --> F[Apply "Documentation" label];
    B -- cs*.[ch], SStream.[ch], etc. --> G[Apply "CS-core-files" label];
    B -- arch/ARM/**, cstool/cstool_arm.c, etc. --> H[Apply "ARM" label];
    B -- arch/AArch64/**, cstool/cstool_aarch64.c, etc. --> I[Apply "AArch64" label];
    B -- bindings/python/** --> J[Apply "python" label];
    B -- .github/** --> K[Apply "Github-files" label];
```

Sources: [.github/labeler.yml:1-301](), [.github/workflows/labeler.yml:1-20]()

## Architecture Versioning and Compatibility

When contributing to architecture modules, be aware of versioning and compatibility concerns:

1.  **Auto-Sync Architectures**:
    *   AArch64
    *   Alpha
    *   ARC
    *   ARM
    *   LoongArch
    *   Mips
    *   PowerPC
    *   SystemZ
    *   TriCore
    *   Xtensa

2.  **Breaking Changes**: Document any breaking changes to architecture-specific functionality

3.  **Compatibility Headers**: For renamed structures (e.g., ARM64 to AArch64, SYSZ to SystemZ), use compatibility headers

Sources: [.github/workflows/auto-sync.yml:74-85]()

## Conclusion

Contributing to Capstone requires attention to detail, comprehensive testing, and adherence to the project's coding standards. By following this guide, you can ensure your contributions integrate smoothly with the codebase and maintain the high quality expected from the Capstone Engine.

For more specific information about extending Capstone with new architectures, see [Extending Capstone](#6.1). For details about the release process, see [Maintenance and Release Process](#6.3).

---

# Page: Maintenance and Release Process

# Maintenance and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/CITest.yml](.github/workflows/CITest.yml)
- [.github/workflows/CrossBuilds.yml](.github/workflows/CrossBuilds.yml)
- [.github/workflows/auto-sync.yml](.github/workflows/auto-sync.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/build_release.yml](.github/workflows/build_release.yml)
- [.github/workflows/clang-format.yml](.github/workflows/clang-format.yml)
- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [ChangeLog](ChangeLog)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/.gitignore](bindings/python/.gitignore)
- [bindings/python/LICENSE.TXT](bindings/python/LICENSE.TXT)
- [bindings/python/MANIFEST.in](bindings/python/MANIFEST.in)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [bindings/python/setup.py](bindings/python/setup.py)
- [packages/freebsd/ports/devel/capstone/Makefile](packages/freebsd/ports/devel/capstone/Makefile)
- [packages/freebsd/ports/devel/capstone/pkg-descr](packages/freebsd/ports/devel/capstone/pkg-descr)
- [packages/freebsd/ports/devel/capstone/pkg-plist](packages/freebsd/ports/devel/capstone/pkg-plist)
- [packages/macports/devel/capstone/Portfile](packages/macports/devel/capstone/Portfile)
- [packages/macports/devel/capstone/files/patch-Makefile.diff](packages/macports/devel/capstone/files/patch-Makefile.diff)
- [pkgconfig.mk](pkgconfig.mk)

</details>



This document outlines the processes and workflows for maintaining the Capstone disassembly engine codebase and releasing new versions. It covers version numbering, release cycles, testing procedures, and quality control measures employed by the project.

For information about extending Capstone with new architectures or features, see [Extending Capstone](#6.1). For contribution guidelines, see [Contributing](#6.2).

## Version Numbering Scheme

Capstone follows a semantic versioning scheme with additional pre-release identifiers for development versions.

```mermaid
graph LR
    A["Version Number"] --> B["Major (PKG_MAJOR)"]
    A --> C["Minor (PKG_MINOR)"]
    A --> D["Patch (PKG_EXTRA)"]
    A --> E["Tag (PKG_TAG)"]
    
    B --> F["Breaking Changes"]
    C --> G["New Features"]
    D --> H["Bug Fixes"]
    E --> I["Pre-release Identifiers<br/>(alpha, rc)"]
```

The version components are defined in the project's `pkgconfig.mk` file:

- **Major version**: Incremented for backward-incompatible API changes
- **Minor version**: Incremented for new features or significant improvements
- **Patch version**: Incremented for bug fixes and minor improvements
- **Tag**: Optional identifier for pre-release versions (alpha, rc)

Sources: [pkgconfig.mk:4-12]()

## Release Cycle

Capstone follows a structured release cycle that typically involves several phases:

```mermaid
flowchart TD
    A["Development Phase"] --> B["Alpha Releases"]
    B --> C["Testing & Feedback"]
    C --> D["Release Candidates"]
    D --> E["More Testing & Fixes"]
    E --> F["Stable Release"]
    F --> G["Maintenance Updates"]
    G --> H["Next Major Version<br/>Development"]
    H --> A
```

### Development Phase
During this phase, new features, architecture support, and significant changes are implemented. For example, version 6 added support for LoongArch, HPPA, and Alpha architectures.

### Alpha Releases
Alpha releases provide early access to upcoming changes. They may contain breaking changes and are marked with an `-alpha` tag (e.g., 6.0.0-Alpha1, 6.0.0-Alpha2).

### Release Candidates
After sufficient testing and refinement, release candidates (RC) are created. These are considered feature-complete and focus on stability and bug fixes.

### Stable Release
Once all testing has been completed and issues have been addressed, a stable version is released without a pre-release tag.

### Maintenance Updates
Following a stable release, maintenance updates may be released to address bugs and security issues without introducing new features (e.g., 5.0.1, 5.0.2).

Sources: [ChangeLog:4-36](), [ChangeLog:39-78](), [ChangeLog:80-117]()

## Version Bumping Process

When preparing a new release, version numbers are updated in several locations:

1. The version information in `pkgconfig.mk` is updated with new values [pkgconfig.mk:4-12]()
2. CMake version variables are updated
3. A new entry is added to the `ChangeLog` file [ChangeLog:4-117]()

Sources: [pkgconfig.mk:4-12](), [ChangeLog:4-117]()

## Changelog Management

The Capstone project maintains a detailed changelog that follows a consistent format:

```mermaid
flowchart TD
    A["ChangeLog Entry"] --> B["Version Header"]
    A --> C["What's Changed Section"]
    A --> D["New Contributors Section"]
    A --> E["Full Changelog Link"]
    
    B --> B1["Version number"]
    B --> B2["Release date"]
    
    C --> C1["Bullet points of changes"]
    C --> C2["Links to PRs"]
    C --> C3["Author attribution"]
    
    D --> D1["First-time contributors"]
    
    E --> E1["Link to compare view<br/>between versions"]
```

For major versions, a "Breaking Changes" section may be included to highlight backward-incompatible changes.

Sources: [ChangeLog:4-36](), [ChangeLog:39-78](), [ChangeLog:80-117](), [ChangeLog:119-280]()

## Testing Process

Capstone employs robust testing procedures to ensure code quality and stability before releases:

```mermaid
flowchart LR
    A["CI Test Workflow"] --> B["Linux Tests"]
    A --> C["Windows Tests"]
    
    B --> B1["Make Build"]
    B --> B2["CMake Build"]
    B --> B3["ASAN Tests"]
    
    B1 --> D["Unit Tests"]
    B2 --> D
    B3 --> D
    
    D --> E["Integration Tests"]
    E --> F["CSTest Tests"]
    F --> G["Valgrind Tests"]
    F --> H["Compatibility Tests"]
    
    C --> C1["MSVC 64-bit Build"]
    C1 --> I["Windows Tests"]
```

### Automated Testing

Capstone uses GitHub Actions for continuous integration testing. The workflow is defined in `.github/workflows/CITest.yml`:

1.  **Build Variants**: Tests are run on different build systems (make, cmake) and configurations [.github/workflows/CITest.yml:40-55]()
2.  **Platforms**: Tests are performed on Linux (Ubuntu) [.github/workflows/CITest.yml:33]()
3.  **Sanitizers**: Address Sanitizer (ASAN) is used to detect memory issues [.github/workflows/CITest.yml:28](), [.github/workflows/CITest.yml:92]()
4.  **Test Suites**:
    -   Unit tests [.github/workflows/CITest.yml:137-140]()
    -   Integration tests [.github/workflows/CITest.yml:142-145]()
    -   MC tests (Machine Code) [.github/workflows/CITest.yml:161-164]()
    -   Detail tests [.github/workflows/CITest.yml:166-169]()
    -   Issue-specific tests [.github/workflows/CITest.yml:171-174]()
    -   Feature tests [.github/workflows/CITest.yml:176-179]()
    -   Legacy tests [.github/workflows/CITest.yml:181-184]()
5.  **Memory Checking**: Valgrind is used to detect memory leaks and errors [.github/workflows/CITest.yml:186-194]()
6.  **Compatibility**: Tests for compatibility headers to ensure backward compatibility [.github/workflows/CITest.yml:196-202]()

Sources: [.github/workflows/CITest.yml:1-156](), [.github/workflows/CITest.yml:157-191]()

## Code Quality Control

Capstone implements several measures to maintain code quality:

```mermaid
flowchart TD
    A["Code Quality Measures"] --> B["Static Analysis"]
    A --> C["Runtime Analysis"]
    A --> D["Code Review"]
    
    B --> B1["clang-tidy"]
    B --> B2["Compiler warnings"]
    
    C --> C1["ASAN"]
    C --> C2["UBSAN"]
    C --> C3["Valgrind"]
    
    D --> D1["PR review process"]
    D --> D2["Automated checks"]
```

### Static Analysis

Clang-tidy is used for static code analysis to identify potential issues in the codebase. The workflow is defined in `.github/workflows/clang-tidy.yml`.

For each pull request, changes are checked against a set of predefined rules and warnings are reported if issues are found.

Sources: [.github/workflows/clang-tidy.yml:1-49]()

### Runtime Analysis

Different sanitizers are used to detect runtime issues:
- Address Sanitizer (ASAN): Memory errors [.github/workflows/CITest.yml:28]()
- Undefined Behavior Sanitizer (UBSAN): Undefined behavior [.github/workflows/CITest.yml:27]()
- Leak Sanitizer (LSAN): Memory leaks [.github/workflows/CITest.yml:29]()

Valgrind is also used for additional memory checking. [.github/workflows/CITest.yml:186-194]()

Sources: [.github/workflows/CITest.yml:25-29](), [.github/workflows/CITest.yml:141-146]()

## Contribution and Release Process

The full contribution and release process combines all the elements described above:

```mermaid
flowchart TD
    A["Code Change"] --> B["GitHub PR"]
    B --> C["CI Tests & Static Analysis"]
    C --> D{"All Tests Pass?"}
    D -- "No" --> E["Fix Issues"]
    E --> B
    D -- "Yes" --> F["Code Review"]
    F --> G{"Approved?"}
    G -- "No" --> H["Address Review Comments"]
    H --> B
    G -- "Yes" --> I["Merge to Branch"]
    
    I --> J{"Release Time?"}
    J -- "No" --> A
    J -- "Yes" --> K["Version Bump"]
    K --> L["Update Changelog"]
    L --> M["Prepare Release Notes"]
    M --> N["Run Final Tests"]
    N --> O["Create Release Tag"]
    O --> P["Upload Release Artifacts"]
    P --> Q["Announce Release"]
```

### Release Activities

When preparing a release:

1.  The version number is updated in `pkgconfig.mk` [pkgconfig.mk:4-12]()
2.  The changelog is finalized with all changes, contributors, and links [ChangeLog:1-280]()
3.  Final testing is performed to ensure stability
4.  A release tag is created in the repository
5.  Release packages are built and uploaded
6.  The release is announced to the community

For major releases, sponsors may be acknowledged in the `SPONSORS.TXT` file.

Sources: [ChangeLog:1-280]()

## Wheel Publishing Workflow

The Python bindings for Capstone are distributed as wheel packages on PyPI. The publishing process is automated via GitHub Actions, defined in `.github/workflows/build-wheels-publish.yml`.

```mermaid
graph TD
    A[".github/workflows/build-wheels-publish.yml Trigger"] --> B{Push to main or Release Published};
    B -- "Push to main" --> C[Build and Test Wheels (Multiple OS/Arch)];
    B -- "Release Published" --> C;
    C --> D[Make SDist];
    D --> E[Upload Artifacts (Wheels, SDist)];
    E --> F{Release Published?};
    F -- "Yes" --> G[Download Artifacts];
    G --> H[Publish to PyPI];

    subgraph Build and Test Wheels
        C --> C1[Linux i686 manylinux];
        C --> C2[Linux i686 musllinux];
        C --> C3[Linux x86_64 manylinux];
        C --> C4[Linux x86_64 musllinux];
        C --> C5[Linux aarch64 manylinux];
        C --> C6[Linux aarch64 musllinux];
        C --> C7[macOS x86_64];
        C --> C8[macOS arm64];
        C --> C9[Windows amd64];
        C --> C10[Windows x86];
        C --> C11[Windows arm64];
    end

    subgraph Make SDist
        D --> D1[Checkout Repository];
        D1 --> D2[Install Build Tools];
        D2 --> D3[Run `python3 -m build --sdist bindings/python`];
        D3 --> D4[Install SDist and Verify Version];
    end

    subgraph Publish to PyPI
        H --> H1[Use `pypa/gh-action-pypi-publish` Action];
        H1 --> H2[Authenticate with PyPI Token];
    end
```

The workflow is triggered on pushes to the main branch (for testing) or when a release is published. It builds wheels for various operating systems and architectures, including Linux (manylinux, musllinux for i686, x86_64, aarch64), macOS (x86_64, arm64), and Windows (amd64, x86, arm64). A source distribution (sdist) is also created. All generated artifacts are uploaded, and if the trigger was a published release, they are then published to PyPI.

The `setup.py` script in `bindings/python/` is responsible for parsing the version from `pkgconfig.mk` and building the C extensions. It can also use prebuilt libraries if available. [bindings/python/setup.py:25-63](), [bindings/python/setup.py:120-123]()

Sources: [.github/workflows/build-wheels-publish.yml:1-175](), [bindings/python/setup.py:25-63](), [bindings/python/setup.py:120-123]()

## Package Management

Capstone provides packages for various operating systems and package managers.

### MacPorts

The MacPorts package for Capstone is defined in `packages/macports/devel/capstone/Portfile`. It specifies the version, categories, platforms, maintainers, license, description, homepage, master sites, and checksums. The `Portfile` also includes a patch for the Makefile. [packages/macports/devel/capstone/Portfile:1-40]()

### FreeBSD Ports

The FreeBSD port for Capstone is located in `packages/freebsd/ports/devel/capstone/`. It includes a `Makefile`, `pkg-descr` (package description), and `pkg-plist` (package file list).

### Debian and RPM Packages

For Linux distributions, Capstone provides `.deb` (Debian) and `.rpm` (RPM Package Manager) packages. These are built as part of the release workflow using CPack.

```mermaid
graph TD
    A[".github/workflows/build_release.yml Trigger"] --> B{Release Published};
    B -- "Yes" --> C[Configure CMake];
    C --> D[Build Project];
    D --> E[Package DEB];
    D --> F[Package RPM];
    E --> G[Upload DEB to Release];
    F --> H[Upload RPM to Release];
```

The `build_release.yml` workflow configures CMake with the project version and builds the shared library. It then uses `cpack -G DEB` and `cpack -G RPM` to generate the respective packages, which are subsequently uploaded to the GitHub release. [.github/workflows/build_release.yml:67-81]()

Sources: [packages/macports/devel/capstone/Portfile:1-40](), [packages/freebsd/ports/devel/capstone/Makefile](), [packages/freebsd/ports/devel/capstone/pkg-descr](), [packages/freebsd/ports/devel/capstone/pkg-plist](), [.github/workflows/build_release.yml:67-81]()

## v6 Auto-Sync Migration Guide

Version 6 of Capstone introduced significant changes related to the Auto-Sync system, which synchronizes Capstone's architecture modules with LLVM. This involved renaming several internal components and APIs.

### Key Renames

-   `ARM64` was renamed to `AArch64` across the codebase. This affects file paths, API constants, and internal structures.
-   `SysZ` was renamed to `SystemZ`.

### Auto-Sync Workflow

The Auto-Sync system is managed by the `suite/auto-sync/ASUpdater.py` script and its associated GitHub Actions workflow (`.github/workflows/auto-sync.yml`). This workflow ensures that changes from the upstream LLVM project are correctly integrated into Capstone.

```mermaid
graph TD
    A[".github/workflows/auto-sync.yml Trigger"] --> B{Push to auto-sync folder or PR};
    B --> C[Setup Python];
    C --> D[Checkout Repository];
    D --> E[Install auto-sync package];
    E --> F[Check Formatting (black)];
    F --> G[Install llvm-mc];
    G --> H[Clone llvm-capstone];
    H --> I[Build llvm-tblgen];
    I --> J[Test Header Patcher];
    J --> K[Test Inc File Generation];
    K --> L[Remove llvm-mc];
    L --> M[Test CppTranslator Patches];
    M --> N[Test CppTranslator Differ];
    N --> O[Test CppTranslator Translation];
```

The `auto-sync.yml` workflow performs several steps:
1.  **Environment Setup**: Sets up Python and installs the `auto-sync` package. [suite/auto-sync/ASUpdater.py](), [.github/workflows/auto-sync.yml:21-33]()
2.  **LLVM Toolchain**: Installs `llvm-mc` and builds `llvm-tblgen` from a cloned `llvm-capstone` repository. [suite/auto-sync/ASUpdater.py](), [.github/workflows/auto-sync.yml:39-60]()
3.  **Testing**: Runs various tests for the header patcher, `.inc` file generation, and the `CppTranslator` tool, which handles the translation of LLVM C++ code to Capstone's C style. [suite/auto-sync/ASUpdater.py](), [.github/workflows/auto-sync.yml:62-104]()

This rigorous testing ensures that the Auto-Sync process maintains the integrity and functionality of Capstone's architecture modules.

Sources: [ChangeLog:119-129](), [.github/workflows/auto-sync.yml:1-105](), [suite/auto-sync/ASUpdater.py]()

## Handling Breaking Changes

Major versions may include breaking changes that are not backward-compatible with previous versions. For example, version 6.0.0 included several breaking changes:

- Renamed `ARM64` to `AArch64` throughout the codebase
- Renamed `SysZ` to `SystemZ`
- Changes to the PPC, ARM, and AArch64 APIs, enumerations, and structs

To assist with migration, compatibility headers are provided and tested during the CI process.

Sources: [ChangeLog:119-129](), [.github/workflows/CITest.yml:147-155]()

## Release Frequency

Analyzing the changelog, we can observe the following release patterns:

- Major releases (x.0.0): Less frequent, involve significant changes
- Minor releases (x.y.0): Add new features without breaking changes
- Patch releases (x.y.z): Focused on bug fixes and small improvements
- Alpha/RC releases: Precede major releases and help stabilize the codebase

The project typically releases several alpha/RC versions before a stable major release.

Sources: [ChangeLog:4-280]()

## Summary

The Capstone project follows a structured maintenance and release process that ensures code quality, stability, and proper tracking of changes. Through a combination of version control, automated testing, static analysis, and clear documentation, the project maintains a high standard of quality while continuously evolving to support new architectures and improve existing functionality.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [MCInst.c](MCInst.c)
- [MCInst.h](MCInst.h)
- [Mapping.c](Mapping.c)
- [Mapping.h](Mapping.h)
- [SStream.c](SStream.c)
- [SStream.h](SStream.h)
- [arch/AArch64/AArch64InstPrinter.c](arch/AArch64/AArch64InstPrinter.c)
- [arch/AArch64/AArch64InstPrinter.h](arch/AArch64/AArch64InstPrinter.h)
- [arch/AArch64/AArch64Mapping.c](arch/AArch64/AArch64Mapping.c)
- [arch/AArch64/AArch64Mapping.h](arch/AArch64/AArch64Mapping.h)
- [arch/ARM/ARMBaseInfo.h](arch/ARM/ARMBaseInfo.h)
- [arch/ARM/ARMInstPrinter.c](arch/ARM/ARMInstPrinter.c)
- [arch/ARM/ARMInstPrinter.h](arch/ARM/ARMInstPrinter.h)
- [arch/ARM/ARMMapping.c](arch/ARM/ARMMapping.c)
- [arch/ARM/ARMMapping.h](arch/ARM/ARMMapping.h)
- [arch/Mips/MipsMapping.h](arch/Mips/MipsMapping.h)
- [arch/SystemZ/SystemZMapping.h](arch/SystemZ/SystemZMapping.h)
- [arch/TriCore/TriCoreDisassembler.c](arch/TriCore/TriCoreDisassembler.c)
- [arch/TriCore/TriCoreDisassembler.h](arch/TriCore/TriCoreDisassembler.h)
- [arch/TriCore/TriCoreGenAsmWriter.inc](arch/TriCore/TriCoreGenAsmWriter.inc)
- [arch/TriCore/TriCoreGenCSFeatureName.inc](arch/TriCore/TriCoreGenCSFeatureName.inc)
- [arch/TriCore/TriCoreGenCSMappingInsn.inc](arch/TriCore/TriCoreGenCSMappingInsn.inc)
- [arch/TriCore/TriCoreGenCSMappingInsnName.inc](arch/TriCore/TriCoreGenCSMappingInsnName.inc)
- [arch/TriCore/TriCoreGenCSMappingInsnOp.inc](arch/TriCore/TriCoreGenCSMappingInsnOp.inc)
- [arch/TriCore/TriCoreGenDisassemblerTables.inc](arch/TriCore/TriCoreGenDisassemblerTables.inc)
- [arch/TriCore/TriCoreGenInstrInfo.inc](arch/TriCore/TriCoreGenInstrInfo.inc)
- [arch/TriCore/TriCoreGenRegisterInfo.inc](arch/TriCore/TriCoreGenRegisterInfo.inc)
- [arch/TriCore/TriCoreInstPrinter.c](arch/TriCore/TriCoreInstPrinter.c)
- [arch/TriCore/TriCoreMapping.c](arch/TriCore/TriCoreMapping.c)
- [arch/TriCore/TriCoreMapping.h](arch/TriCore/TriCoreMapping.h)
- [arch/TriCore/TriCoreModule.c](arch/TriCore/TriCoreModule.c)
- [arch/X86/X86ATTInstPrinter.c](arch/X86/X86ATTInstPrinter.c)
- [arch/X86/X86Disassembler.c](arch/X86/X86Disassembler.c)
- [arch/X86/X86DisassemblerDecoder.c](arch/X86/X86DisassemblerDecoder.c)
- [arch/X86/X86DisassemblerDecoder.h](arch/X86/X86DisassemblerDecoder.h)
- [arch/X86/X86IntelInstPrinter.c](arch/X86/X86IntelInstPrinter.c)
- [arch/X86/X86Mapping.c](arch/X86/X86Mapping.c)
- [arch/X86/X86Mapping.h](arch/X86/X86Mapping.h)
- [bindings/java/capstone/M680x_const.java](bindings/java/capstone/M680x_const.java)
- [bindings/java/capstone/M68k_const.java](bindings/java/capstone/M68k_const.java)
- [bindings/java/capstone/Sparc_const.java](bindings/java/capstone/Sparc_const.java)
- [bindings/ocaml/m680x_const.ml](bindings/ocaml/m680x_const.ml)
- [bindings/ocaml/m68k_const.ml](bindings/ocaml/m68k_const.ml)
- [bindings/ocaml/sparc_const.ml](bindings/ocaml/sparc_const.ml)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [bindings/python/capstone/m68k_const.py](bindings/python/capstone/m68k_const.py)
- [bindings/python/capstone/sparc_const.py](bindings/python/capstone/sparc_const.py)
- [bindings/python/capstone/xtensa_const.py](bindings/python/capstone/xtensa_const.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cs_simple_types.h](cs_simple_types.h)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/cstool_tricore.c](cstool/cstool_tricore.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/arm.h](include/capstone/arm.h)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [include/capstone/tricore.h](include/capstone/tricore.h)
- [pkgconfig.mk](pkgconfig.mk)
- [suite/auto-sync/ARCHITECTURE.md](suite/auto-sync/ARCHITECTURE.md)
- [suite/auto-sync/README.md](suite/auto-sync/README.md)
- [suite/auto-sync/RefactorGuide.md](suite/auto-sync/RefactorGuide.md)
- [suite/auto-sync/intro.md](suite/auto-sync/intro.md)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)
- [tests/unit/include/unit_test.h](tests/unit/include/unit_test.h)
- [tests/unit/sstream.c](tests/unit/sstream.c)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts within the Capstone disassembly engine. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used throughout the project, including Capstone API types, internal abstractions, build flags, architecture terminology, and concepts related to the Auto-Sync system.

## Capstone API Types

### `cs_arch`
An enumeration representing the supported CPU architectures in Capstone.
Sources: [include/capstone/capstone.h:200-230](), [cstool/cstool.c:244-248]()

### `cs_mode`
A bitmask enumeration defining various modes for disassembly, such as endianness, bit width (16-bit, 32-bit, 64-bit), and architecture-specific features (e.g., ARM Thumb mode, MIPS16). These modes are combined to specify the exact disassembly context.
Sources: [include/capstone/capstone.h:232-340](), [cstool/cstool.c:43-241]()

### `cs_opt_type`
An enumeration for various options that can be set via `cs_option()`. These options control aspects like syntax, detail mode, memory allocation, and skipping data.
Sources: [include/capstone/capstone.h:342-360]()

### `cs_opt_value`
An enumeration for the values associated with `cs_opt_type` options. For example, `CS_OPT_SYNTAX` can take values like `CS_OPT_SYNTAX_INTEL` or `CS_OPT_SYNTAX_ATT`.
Sources: [include/capstone/capstone.h:362-390](), [cstool/cstool.c:26-78]()

### `cs_err`
An enumeration for error codes returned by Capstone API functions. `CS_ERR_OK` indicates success, while other values represent specific error conditions like memory allocation failure (`CS_ERR_MEM`) or invalid handle (`CS_ERR_HANDLE`).
Sources: [include/capstone/capstone.h:392-410]()

### `cs_insn`
The public structure representing a disassembled instruction. It contains fields for the instruction's ID, address, size, mnemonic, operands, and a pointer to `cs_detail` if detail mode is enabled.
Sources: [include/capstone/capstone.h:412-422]()

### `cs_detail`
A structure providing detailed information about an instruction, accessible when `CS_OPT_DETAIL` is enabled. It includes implicit registers read/written, instruction groups, and architecture-specific operand details.
Sources: [include/capstone/capstone.h:424-430]()

### `cs_struct`
The internal handle structure for a Capstone instance. It stores the architecture, mode, options, and pointers to architecture-specific disassembler and instruction printer functions. This structure is returned by `cs_open()` and passed to other API functions.
Sources: [cs.c:83-91](), [cs_priv.h:100-120]()

## Internal Abstractions

### `MCInst`
An internal representation of a machine instruction, derived from LLVM's `MCInst`. It holds the instruction's opcode and a list of `MCOperand` objects. This is a core data structure passed between the disassembler and the instruction printer.
Sources: [MCInst.h:30-35]()

### `MCOperand`
An internal representation of an instruction operand, derived from LLVM's `MCOperand`. It can represent a register, an immediate value, or an expression.
Sources: [MCInst.h:37-42]()

### `SStream`
A utility structure for string manipulation, used by instruction printers to format the assembly output. It provides functions for concatenating strings and printing various data types.
Sources: [SStream.h:20-25](), [SStream.c:20-25]()

### `Mapping`
A module responsible for mapping internal instruction details (like registers and instruction groups) to the public `cs_detail` structure. Each architecture has its own mapping implementation.
Sources: [Mapping.h:18-23](), [Mapping.c:18-23]()

### `MCRegisterInfo`
An internal abstraction for register information, derived from LLVM. It provides methods to query register names and other properties.
Sources: [cs.c:17](), [arch/X86/X86IntelInstPrinter.c:44]()

### `InternalInstruction`
An internal structure used by the X86 disassembler to hold decoded instruction attributes and operands before they are translated into an `MCInst`.
Sources: [arch/X86/X86Disassembler.c:133-138]()

### `ModRMDecision`
A structure used in the X86 decoding tables to determine which instruction corresponds to a given ModR/M byte value.
Sources: [arch/X86/X86DisassemblerDecoder.h:39-42]()

### `OpcodeDecision`
A structure used in the X86 decoding tables to map an opcode to a set of `ModRMDecision` structures, based on the instruction context.
Sources: [arch/X86/X86DisassemblerDecoder.h:47-50]()

### `ContextDecision`
A structure used in the X86 decoding tables to map an instruction context (set of attributes) to an `OpcodeDecision` structure.
Sources: [arch/X86/X86DisassemblerDecoder.h:55-58]()

### `cs_arch_config`
A structure used internally in `cs.c` to store pointers to architecture-specific initialization and option-handling functions, along with a bitmask of disallowed modes.
Sources: [cs.c:83-91]()

#### Internal Abstractions Diagram

```mermaid
graph TD
    A[Capstone API] --> B(cs_struct);
    B --> C(cs_insn);
    C --> D(cs_detail);
    B --> E(MCInst);
    E --> F(MCOperand);
    E --> G(SStream);
    E --> H(Mapping);
    E --> I(MCRegisterInfo);

    subgraph "Capstone Core"
        B; C; D;
    end

    subgraph "Internal LLVM-derived"
        E; F; G; H; I;
    end

    subgraph "X86 Specific Decoding"
        J(InternalInstruction);
        K(ModRMDecision);
        L(OpcodeDecision);
        M(ContextDecision);
    end

    E -- "Decoded by" --> J;
    J -- "Uses" --> K;
    J -- "Uses" --> L;
    J -- "Uses" --> M;
    L -- "Contains" --> K;
    M -- "Contains" --> L;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#fbb,stroke:#333,stroke-width:2px
    style K fill:#fbb,stroke:#333,stroke-width:2px
    style L fill:#fbb,stroke:#333,stroke-width:2px
    style M fill:#fbb,stroke:#333,stroke-width:2px
```
Sources: [include/capstone/capstone.h:412-430](), [cs_priv.h:100-120](), [MCInst.h:30-42](), [SStream.h:20-25](), [Mapping.h:18-23](), [cs.c:17](), [arch/X86/X86IntelInstPrinter.c:44](), [arch/X86/X86Disassembler.c:133-138](), [arch/X86/X86DisassemblerDecoder.h:39-58]()

## Build Flags

### `CAPSTONE_BUILD_SHARED_LIBS`
CMake option to control whether to build Capstone as a shared library. Defaults to `OFF`.
Sources: [CMakeLists.txt:70]()

### `CAPSTONE_BUILD_STATIC_LIBS`
CMake option to control whether to build Capstone as a static library. Defaults to `ON`.
Sources: [CMakeLists.txt:71]()

### `CAPSTONE_BUILD_STATIC_MSVC_RUNTIME`
CMake option (Windows only) to embed the static MSVC runtime. Automatically set to `ON` if `CAPSTONE_BUILD_SHARED_LIBS` is `ON`.
Sources: [CMakeLists.txt:72]()

### `CAPSTONE_BUILD_MACOS_THIN`
CMake option to disable universal2 builds on macOS, resulting in a "thin" binary for a single architecture. Defaults to `OFF`.
Sources: [CMakeLists.txt:73]()

### `CAPSTONE_BUILD_DIET`
CMake option to build Capstone in "diet" mode. This reduces the library size by omitting certain features, such as instruction printing and some detail information. When enabled, the `CAPSTONE_DIET` preprocessor macro is defined.
Sources: [CMakeLists.txt:74](), [CMakeLists.txt:142-144](), [cs.c:52-54]()

### `CAPSTONE_BUILD_LEGACY_TESTS`
CMake option to build legacy tests. Defaults to `PROJECT_IS_TOP_LEVEL`.
Sources: [CMakeLists.txt:75]()

### `CAPSTONE_BUILD_CSTOOL`
CMake option to build the `cstool` utility. Defaults to `PROJECT_IS_TOP_LEVEL`.
Sources: [CMakeLists.txt:76]()

### `CAPSTONE_BUILD_CSTEST`
CMake option to build the `cstest` utility. Defaults to `OFF`.
Sources: [CMakeLists.txt:77]()

### `CAPSTONE_USE_DEFAULT_ALLOC`
CMake option to use default system memory allocation functions (`malloc`, `free`, etc.). When enabled, the `CAPSTONE_USE_SYS_DYN_MEM` preprocessor macro is defined.
Sources: [CMakeLists.txt:78](), [CMakeLists.txt:146-148]()

### `CAPSTONE_USE_ARCH_REGISTRATION`
CMake option to use explicit architecture registration. If `OFF` and `CAPSTONE_ARCHITECTURE_DEFAULT` is `ON`, architecture support is enabled via preprocessor definitions.
Sources: [CMakeLists.txt:79](), [CMakeLists.txt:150-161]()

### `CAPSTONE_ARCHITECTURE_DEFAULT`
CMake option controlling whether architectures are enabled by default.
Sources: [CMakeLists.txt:80]()

### `CAPSTONE_DEBUG`
CMake option to enable extra debug assertions. Automatically enabled if `CMAKE_BUILD_TYPE` is `Debug`.
Sources: [CMakeLists.txt:81]()

### `CAPSTONE_ASSERTION_WARNINGS`
CMake option to disable some assertions and warn instead when hit. Does not disable all assertions.
Sources: [CMakeLists.txt:82]()

### `CAPSTONE_INSTALL`
CMake option to generate the install target. Defaults to `PROJECT_IS_TOP_LEVEL`.
Sources: [CMakeLists.txt:83]()

### `ENABLE_ASAN`
CMake option to enable AddressSanitizer.
Sources: [CMakeLists.txt:84](), [CMakeLists.txt:91-95]()

### `ENABLE_COVERAGE`
CMake option to enable test coverage.
Sources: [CMakeLists.txt:85](), [CMakeLists.txt:98-102]()

### `CAPSTONE_X86_REDUCE`
CMake option to build X86 support with a reduced instruction set to minimize library size. When enabled, the `CAPSTONE_X86_REDUCE` preprocessor macro is defined, affecting which `X86GenInstrInfo.inc` and `X86GenDisassemblerTables.inc` files are included.
Sources: [CMakeLists.txt:138](), [CMakeLists.txt:163-165](), [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:53-55](), [arch/X86/X86DisassemblerDecoder.c:59-63](), [arch/X86/X86Disassembler.c:111-113]()

### `CAPSTONE_X86_ATT_DISABLE`
CMake option to disable X86 AT&T syntax support. When enabled, the `CAPSTONE_X86_ATT_DISABLE` preprocessor macro is defined, preventing the inclusion of `X86ATTInstPrinter.c`.
Sources: [CMakeLists.txt:139](), [CMakeLists.txt:167-169](), [arch/X86/X86ATTInstPrinter.c:19-20]()

### `CAPSTONE_OSXKERNEL_SUPPORT`
CMake option to enable support for embedding Capstone into OS X Kernel extensions.
Sources: [CMakeLists.txt:140]()

## Architecture Terminology

### `ARM_AM_ShiftOpc`
An enumeration in the ARM architecture module representing various shift operations (e.g., LSL, LSR, ASR, ROR, RRX).
Sources: [arch/ARM/ARMInstPrinter.c:76-77]()

### `ARMCC_CondCodes`
An enumeration in the ARM architecture module representing condition codes for conditional instructions.
Sources: [arch/ARM/ARMInstPrinter.c:100]()

### `X86_REG_INVALID`
A constant representing an invalid X86 register. Used in register mapping tables.
Sources: [arch/X86/X86Mapping.c:34]()

### `X86_INS_LJMP`, `X86_INS_LCALL`, `X86_INS_SGDT`, `X86_INS_SIDT`, `X86_INS_LGDT`, `X86_INS_LIDT`
Specific X86 instruction IDs that require special handling for memory operand printing, particularly regarding operand size.
Sources: [arch/X86/X86IntelInstPrinter.c:90-92](), [arch/X86/X86ATTInstPrinter.c:84-86]()

### `AArch64_SYSxt`, `AArch64_SYSPxt`, `AArch64_SYSPxt_XZR`
Specific AArch64 instruction opcodes that are handled as aliases for system instructions.
Sources: [arch/AArch64/AArch64InstPrinter.c:106-116]()

### `AArch64_SBFMXri`, `AArch64_SBFMWri`, `AArch64_UBFMXri`, `AArch64_UBFMWri`
Specific AArch64 instruction opcodes for signed/unsigned bitfield move instructions, which are often aliased to more readable mnemonics like `sxtb`, `uxtb`, `sxth`, `uxth`, `sxtw`, and `lsl`.
Sources: [arch/AArch64/AArch64InstPrinter.c:136-145]()

### `ALL_SIB_BASES`, `ALL_EA_BASES`, `REGS_XMM`, `REGS_YMM`, `REGS_ZMM`
Macros used in X86 register mapping to define sets of registers for SIB (Scale-Index-Base) addressing and various vector registers.
Sources: [arch/X86/X86Mapping.c:36](), [arch/X86/X86Mapping.c:54]()

### `name_map`
A structure used in architecture-specific mapping files (e.g., `X86Mapping.c`) to associate register IDs with their string names.
Sources: [arch/X86/X86Mapping.c:79]()

#### Architecture Terminology Diagram

```mermaid
graph TD
    subgraph "Capstone Architecture Modules"
        ARM_Module[ARM Module]
        AArch64_Module[AArch64 Module]
        X86_Module[X86 Module]
    end

    ARM_Module --> ARM_AM_ShiftOpc;
    ARM_Module --> ARMCC_CondCodes;

    AArch64_Module --> AArch64_SYSxt;
    AArch64_Module --> AArch64_SYSPxt;
    AArch64_Module --> AArch64_SYSPxt_XZR;
    AArch64_Module --> AArch64_SBFMXri;
    AArch64_Module --> AArch64_SBFMWri;
    AArch64_Module --> AArch64_UBFMXri;
    AArch64_Module --> AArch64_UBFMWri;

    X86_Module --> X86_REG_INVALID;
    X86_Module --> X86_INS_LJMP;
    X86_Module --> X86_INS_LCALL;
    X86_Module --> X86_INS_SGDT;
    X86_Module --> X86_INS_SIDT;
    X86_Module --> X86_INS_LGDT;
    X86_Module --> X86_INS_LIDT;
    X86_Module --> ALL_SIB_BASES;
    X86_Module --> ALL_EA_BASES;
    X86_Module --> REGS_XMM;
    X86_Module --> REGS_YMM;
    X86_Module --> REGS_ZMM;
    X86_Module --> name_map;

    style ARM_Module fill:#cff,stroke:#333,stroke-width:2px
    style AArch64_Module fill:#cff,stroke:#333,stroke-width:2px
    style X86_Module fill:#cff,stroke:#333,stroke-width:2px
```
Sources: [arch/ARM/ARMInstPrinter.c:76-77](), [arch/ARM/ARMInstPrinter.c:100](), [arch/X86/X86Mapping.c:34](), [arch/X86/X86IntelInstPrinter.c:90-92](), [arch/X86/X86ATTInstPrinter.c:84-86](), [arch/AArch64/AArch64InstPrinter.c:106-116](), [arch/AArch64/AArch64InstPrinter.c:136-145](), [arch/X86/X86Mapping.c:36](), [arch/X86/X86Mapping.c:54](), [arch/X86/X86Mapping.c:79]()

## Auto-Sync Concepts

### Auto-Sync
A framework within Capstone designed to automatically synchronize architecture modules with their upstream LLVM counterparts. This process involves translating C++ code from LLVM into C code for Capstone. The `suite/auto-sync` directory contains tools and documentation related to this system.
Sources: [suite/auto-sync/README.md]()

### `const_generator.py`
A Python script located in `suite/auto-sync` that generates constant definitions for various language bindings (e.g., Python, Java, OCaml) from the C header files. This ensures that constants like architecture IDs, modes, and error codes are consistent across all bindings.
Sources: [bindings/python/capstone/__init__.py:1-4](), [bindings/java/capstone/Sparc_const.java:1-4](), [bindings/ocaml/m68k_const.ml:1-4]()

### `CppTranslator`
A conceptual tool (or set of scripts/processes) that performs the C++ to C translation for architecture modules during the Auto-Sync process. This is crucial for maintaining compatibility with LLVM's evolving instruction sets while keeping Capstone's core in C.
Sources: [docs/cs_v6_release_guide.md:65-67]()

### `LLVM-commit` / `LLVM-tag`
Placeholders in auto-generated source files (e.g., `ARMInstPrinter.c`, `AArch64InstPrinter.c`) indicating the specific LLVM commit hash or tag from which the file was translated. This helps track the origin and version of the synchronized code.
Sources: [arch/ARM/ARMInstPrinter.c:6-7](), [arch/AArch64/AArch64InstPrinter.c:6-7]()

### `CAPSTONE_DIET`
A preprocessor macro related to the `CAPSTONE_BUILD_DIET` build flag. When defined, it indicates that Capstone is compiled in a reduced feature set, often impacting instruction printing and detail generation to save space.
Sources: [cs.c:52-54](), [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:19-20]()

### `CAPSTONE_X86_REDUCE`
A preprocessor macro related to the `CAPSTONE_X86_REDUCE` build flag. When defined, it indicates that the X86 module is built with a reduced instruction set, primarily by including smaller versions of generated instruction info and disassembler tables.
Sources: [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:53-55](), [arch/X86/X86DisassemblerDecoder.c:59-63](), [arch/X86/X86Disassembler.c:111-113]()

#### Auto-Sync Concepts Diagram

```mermaid
graph TD
    A[LLVM Upstream C++ Codebase] --> B(CppTranslator);
    B --> C[Capstone C Architecture Modules];
    C --> D[Capstone C Header Files];
    D --> E(const_generator.py);
    E --> F[Language Bindings Constants];

    subgraph "Auto-Sync Process"
        B; C; D; E; F;
    end

    C -- "Tracks origin via" --> G(LLVM-commit/LLVM-tag);
    C -- "Influenced by" --> H(CAPSTONE_DIET);
    C -- "Influenced by" --> I(CAPSTONE_X86_REDUCE);

    F -- "Example: Python" --> J[bindings/python/capstone/__init__.py];
    F -- "Example: Java" --> K[bindings/java/capstone/Sparc_const.java];
    F -- "Example: OCaml" --> L[bindings/ocaml/m68k_const.ml];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#bfb,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#cff,stroke:#333,stroke-width:2px
    style G fill:#fbb,stroke:#333,stroke-width:2px
    style H fill:#fbb,stroke:#333,stroke-width:2px
    style I fill:#fbb,stroke:#333,stroke-width:2px
    style J fill:#cff,stroke:#333,stroke-width:2px
    style K fill:#cff,stroke:#333,stroke-width:2px
    style L fill:#cff,stroke:#333,stroke-width:2px
```
Sources: [suite/auto-sync/README.md](), [bindings/python/capstone/__init__.py:1-4](), [bindings/java/capstone/Sparc_const.java:1-4](), [bindings/ocaml/m68k_const.ml:1-4](), [docs/cs_v6_release_guide.md:65-67](), [arch/ARM/ARMInstPrinter.c:6-7](), [arch/AArch64/AArch64InstPrinter.c:6-7](), [cs.c:52-54](), [arch/X86/X86IntelInstPrinter.c:51-53](), [arch/X86/X86ATTInstPrinter.c:19-20](), [arch/X86/X86DisassemblerDecoder.c:59-63](), [arch/X86/X86Disassembler.c:111-113]()