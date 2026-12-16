<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [include/rabbitizer.h](include/rabbitizer.h)
- [pyproject.toml](pyproject.toml)
- [src/common/RabbitizerVersion.c](src/common/RabbitizerVersion.c)

</details>



`rabbitizer` is a high-performance, multi-language MIPS instruction decoder API. Originally designed to support decompilation projects, it provides a robust framework for transforming raw 32-bit MIPS words into human-readable assembly and structured metadata for static analysis.

The library is primarily written in C with a strict **allocation-less** philosophy, ensuring that the core decoding logic does not perform any heap allocations [README.md:15-17](). This design allows for extremely fast execution and easy integration into performance-critical tools.

### Core Purpose and Features

*   **Instruction Decoding:** Translates 32-bit words into mnemonic and operand strings [docs/usage_c_api.md:15-27]().
*   **Multi-Architecture Support:** Extensive support for standard MIPS (I-IV) and specialized variants like N64 RSP, PS1 GTE, PSP Allegrex, and PS2 Emotion Engine [README.md:44-51]().
*   **Static Analysis:** Includes a register tracking subsystem for data-flow analysis, such as pairing `%hi`/`lo` relocations and tracking register state across branches [CHANGELOG.md:169-182]().
*   **Toolchain Compatibility:** Offers tweaks to match specific compiler/assembler behaviors, such as SN64 `div` fixes or ProDG SN AS register inversion [README.md:41-43](), [CHANGELOG.md:33-40]().

### System Architecture

The project is organized as a core C library with thin, idiomatic wrappers for other languages. The following diagram illustrates the relationship between the core C entities and the language bindings.

**Library Organization and Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MIPS Instruction"]
        B["Architecture Variant"]
        C["Analysis State"]
        D["Global Settings"]
    end

    subgraph "Code Entity Space (C Core)"
        E["RabbitizerInstruction"]
        F["InstrCategory"]
        G["RabbitizerRegistersTracker"]
        H["RabbitizerConfig_Cfg"]
    end

    subgraph "Language Bindings"
        I["Python: rabbitizer.Instruction"]
        J["Rust: rabbitizer::Instruction"]
        K["C++: rabbitizer::InstructionBase"]
    end

    A --- E
    B --- F
    C --- G
    D --- H

    E --> I
    E --> J
    E --> K
    
    H --> I
    H --> J
    H --> K
```
Sources: [include/rabbitizer.h:10-26](), [README.md:18-23](), [CHANGELOG.md:38-44]()

---

### Supported Architectures

`rabbitizer` supports a wide range of MIPS-based hardware. The architecture is selected via the `InstrCategory` enum or by using specialized instruction initialization functions.

| Architecture | Code Identifier | Notable Features |
| :--- | :--- | :--- |
| **Standard CPU** | `RABBITIZER_INSTR_CATEGORY_CPU` | MIPS I, II, III, and partial IV support [README.md:45-46](). |
| **N64 RSP** | `RABBITIZER_INSTR_CATEGORY_RSP` | Full vector instruction support for the Reality Signal Processor [README.md:47-48](). |
| **PS1 GTE** | `RABBITIZER_INSTR_CATEGORY_R3000GTE` | Geometry Transformation Engine opcodes [README.md:49](). |
| **PSP Allegrex** | `RABBITIZER_INSTR_CATEGORY_R4000ALLEGREX` | Includes VFPU and FPU instruction sets [CHANGELOG.md:225-231](). |
| **PS2 R5900** | `RABBITIZER_INSTR_CATEGORY_R5900` | Emotion Engine specific opcodes and VU instructions [README.md:51](). |

For details on ISA specifics and category selection, see [Supported Architectures](#1.2).

---

### Multi-Language Support

The project provides official bindings for three major ecosystems, all backed by the same C core.

**Instruction Processing Flow**

```mermaid
sequenceDiagram
    participant User as "Application Code"
    participant Wrap as "Language Binding (Py/RS/CPP)"
    participant Core as "C Core (RabbitizerInstruction)"

    User->>Wrap: Initialize(word, vram)
    Wrap->>Core: RabbitizerInstruction_init()
    Core-->>Wrap: 
    User->>Wrap: Decode()
    Wrap->>Core: RabbitizerInstruction_processUniqueId()
    Note over Core: Identifies InstrId & Descriptor
    Core-->>Wrap: 
    User->>Wrap: Disassemble()
    Wrap->>Core: RabbitizerInstruction_getSizeForBuffer()
    Wrap->>Core: RabbitizerInstruction_disassemble()
    Core-->>User: "lw $t0, 0x0(sp)"
```
Sources: [docs/usage_c_api.md:15-35](), [include/instructions/RabbitizerInstruction.h:1-100]()

*   **Python:** A C-extension providing high-level access to decoding and analysis. Available via `pip install rabbitizer` [README.md:61-67]().
*   **Rust:** A crate providing safe wrappers around the C logic. Available via `cargo add rabbitizer` [README.md:102-114]().
*   **C++:** A header-only wrapper providing an object-oriented interface [include/rabbitizer.h:1-28]().

For installation and minimal examples in each language, see [Getting Started](#1.1).

---

### Navigation

*   [Getting Started](#1.1) — Installation and "Hello World" examples for C, Python, and Rust.
*   [Supported Architectures](#1.2) — Detailed breakdown of MIPS variants and `InstrCategory`.
*   [Core C Library Architecture](#2) — Deep dive into the internal allocation-less design and instruction lifecycle.
*   [Static Analysis: Register Tracking](#3) — Documentation on the `RegistersTracker` and data-flow features.
*   [Language Bindings](#4) — Specifics for Python, C++, and Rust integrations.
*   [Table Generation System](#5) — How the library generates instruction tables from `.inc` files.

Sources: [CHANGELOG.md:1-200](), [README.md:1-150](), [pyproject.toml:1-15](), [Cargo.toml:1-15](), [include/common/RabbitizerVersion.h:1-30]()

---

