<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)
- [version_info.c](version_info.c)

</details>



The `ido-static-recomp` project provides a static recompiler and a specialized emulation layer designed to transform legacy IRIX MIPS binaries into modern, native executables for Linux, macOS, and Windows. Specifically, it targets the **SGI IRIS Development Option (IDO)** toolchain, enabling the use of original IDO 5.3 and 7.1 compilers and tools on modern systems without the overhead of full system emulation (like QEMU).

The project achieves this by translating MIPS machine code into equivalent C code, which is then compiled by a host compiler (e.g., GCC or Clang) and linked against a custom IRIX-compatibility runtime.

### Supported Toolchains and Platforms

The project currently supports the following IDO versions and host environments:

| Feature | Details |
| :--- | :--- |
| **Supported IDO Versions** | IDO 5.3, IDO 7.1 [[README.md:7-11]()] |
| **Supported Components** | `cc`, `acpp`, `as0`, `as1`, `cfe`, `copt`, `ugen`, `ujoin`, `uld`, `umerge`, `uopt`, `usplit`, `ld`, `upas` [[README.md:8-10]()] |
| **Target Host OS** | Linux (x86_64, ARM64), macOS (Universal), Windows (MSYS2/MinGW) [[.github/workflows/build.yml:11-29]()] |

---

### System Architecture

The transformation process involves a pipeline that moves from original MIPS ELF binaries to a functional host executable.

#### 1. Static Recompilation Pipeline
The `recomp` tool analyzes the MIPS binary and generates C source files. It uses `rabbitizer` to decode instructions and performs several analysis passes to reconstruct control flow and function signatures.

```mermaid
graph LR
    subgraph "Natural Language Space"
    A["MIPS ELF Binary"] --> B["Analysis & Translation"]
    B --> C["Generated C Code"]
    end

    subgraph "Code Entity Space"
    A1["ido/5.3/usr/lib/cfe"] -.-> B1["recomp.cpp"]
    B1 -.-> C1["build/5.3/cfe.c"]
    end
```
Sources: [[README.md:30-41]()]

#### 2. Runtime Emulation Layer
Because the recompiled code still expects an IRIX environment (e.g., IRIX system calls, specific memory layouts, and big-endian data structures), the project provides a compatibility layer (`libc_impl.c`). This layer emulates IRIX-style memory management and file I/O while redirecting legacy paths to the host filesystem.

```mermaid
graph TD
    subgraph "Recompiled Executable"
    RE["Recompiled Logic (MIPS -> C)"]
    end

    subgraph "IRIX Emulation Layer"
    MEM["Guest Memory Model"]
    IO["Path Redirection"]
    LIBC["libc_impl.c"]
    end

    RE --> LIBC
    LIBC --> MEM
    LIBC --> IO
    IO --> HOST["Host Filesystem"]
```
Sources: [[version_info.c:52-64]()]

---

### Major Components

The repository is organized into several key functional areas:

*   **Static Recompiler (`recomp`):** The core engine that parses MIPS ELFs and emits C code. It handles instruction disassembly, jump table resolution, and function signature discovery. For details, see [Static Recompiler (recomp)](#3).
*   **IRIX Emulation Layer:** A runtime library that implements IRIX system calls and provides a simulated 32-bit big-endian address space for the recompiled binaries. For details, see [IRIX Emulation Layer](#4).
*   **Path Redirection:** A system to map legacy IRIX paths (like `/usr/include`) to local directories, allowing the toolchain to find its headers and libraries on the host. For details, see [Path Redirection and Runtime Configuration](#1.2).
*   **Rabbitizer:** A bundled MIPS instruction decoding library used by the recompiler. For details, see [rabbitizer: MIPS Instruction Decoder](#5).

---

### Build and Setup

The build process is managed via a `Makefile` and is split into two primary phases:
1.  **Setup:** Compiling the `recomp` tool and the `rabbitizer` dependency.
2.  **Recompilation:** Using `recomp` to process the IDO binaries and then compiling the resulting C code into native host binaries.

```bash
# Basic build sequence
make setup              # Build the recompiler
make VERSION=5.3        # Recompile IDO 5.3
```

For a step-by-step guide on prerequisites and build targets (including `RELEASE=1` and `TARGET=universal`), see [Getting Started](#1.1).

Sources: [[README.md:32-39]()]

---

### Version Metadata
Recompiled binaries include metadata about the build environment, the original IDO version, and the git commit hash. This is handled by `version_info.c`, which defines the `print_version_info` function used by the tools to identify themselves.

Sources: [[version_info.c:1-64]()]

---

