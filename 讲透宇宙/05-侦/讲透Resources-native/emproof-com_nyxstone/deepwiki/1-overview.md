<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [images/demo.svg](images/demo.svg)

</details>



## Purpose and Scope

Nyxstone is a fast assembly and disassembly library built on top of LLVM's Machine Code (MC) layer [README.md:8](). It provides a C++ core engine alongside safe Rust crates and Python bindings [README.md:8](), supporting any architecture shipped with the linked LLVM version without requiring external patches to the LLVM source tree [README.md:8](). 

This page serves as the high-level parent overview of the Nyxstone project, outlining its core architecture, supported environments, and navigation to detailed child pages.

Sources: [README.md:8-8]()

---

## Core Architecture Map

The Nyxstone library bridges high-level language interfaces down to LLVM's MC layer through a dedicated C++ engine and an FFI boundary. 

```mermaid
graph TD
    subgraph "Language Bindings"
        Py[Pybind11Module]
        Rs[RustCrate]
    end
    subgraph "FFI Shim"
        FFI[NyxstoneFFI]
    end
    subgraph "C++ Core Engine"
        Builder[NyxstoneBuilder]
        Engine[Nyxstone]
        Streamer[ELFStreamerWrapper]
    end
    subgraph "LLVM Backend"
        LLVM[LLVMMCLayer]
    end
    
    Py --> FFI
    Rs --> FFI
    FFI --> Builder
    Builder --> Engine
    Engine --> Streamer
    Streamer --> LLVM
```
*Figure 1: High-level architectural mapping of Nyxstone components from language bindings to LLVM MC.*

Sources: [README.md:8-8]()

---

## Supported LLVM Versions and Targets

Nyxstone supports **LLVM major versions 15 through 20** [README.md:61](). The build system resolves LLVM installations using the following order of precedence [README.md:63-68]():

1. The `$NYXSTONE_LLVM_PREFIX` environment variable (if specified) [README.md:65]().
2. Standard per-major install paths (`/usr/lib/llvm-<N>`, Homebrew prefixes on macOS/Linux) [README.md:66]().
3. CMake's default `find_package(LLVM)` mechanism [README.md:67]().

Nyxstone supports every architecture target provided by the linked LLVM build (including x86, ARM, AArch64, MIPS, and RISC-V) [README.md:30](), with primary development and testing focused on `x86_64`, `AArch64`, and `ARM32` [README.md:53]().

Sources: [README.md:30-53](), [README.md:60-69]()

---

## Child Pages

For comprehensive technical details, implementation specifics, and usage instructions, refer to the following child pages:

- **[Getting Started and Building](#1.1)** — Detailed prerequisites, installing LLVM across different operating systems, utilizing `NYXSTONE_LLVM_PREFIX`, configuring the CMake build, and compiling components [README.md:59-104]().
- **[CLI Tool and Examples](#1.2)** — Using the `nyxstone` command-line interface for instruction assembly/disassembly, handling labels, parsing hex inputs, and integrating C++/Rust example code [README.md:105-150]().

Sources: [README.md:55-150]()

---

