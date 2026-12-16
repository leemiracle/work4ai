<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 1 Overview · fetched 2026-11-16 -->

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

