<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



This document provides a high-level introduction to goblin, a cross-platform binary parsing library written in Rust. It covers the library's purpose, supported formats, design principles, and architectural foundations.

For detailed information about specific binary formats, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), and [Archive Format Support](#7). For practical usage guidance, see [Getting Started](#2).

## Purpose and Scope

Goblin is a cross-platform library for parsing and loading binary executable formats. It provides both low-level `#[repr(C)]` structure definitions for direct binary layout access and high-level parsing APIs with convenience methods. The library is designed to serve diverse use cases ranging from bare-metal kernel code to full-featured binary analysis tools.

**Sources:** [src/lib.rs:1-24](), [README.md:44-74](), [Cargo.toml:21]()

## Supported Binary Formats

Goblin provides comprehensive parsing support for four major binary format families:

| Format | Description | Architecture Support | Key Features |
|--------|-------------|---------------------|--------------|
| **ELF** | Executable and Linkable Format | 32-bit, 64-bit | Dynamic linking, relocations, GNU hash, symbol versioning |
| **PE** | Portable Executable | PE32, PE32+, COFF, TE | Import/export tables, debug data (PDB, CodeView), Authenticode |
| **Mach-O** | Mach Object Format | 32-bit, 64-bit, Fat binaries | Load commands, dyld info, multi-architecture containers |
| **Archive** | Unix/BSD Static Libraries | N/A | SysV/BSD/Windows symbol indexes, extended name tables |

**Sources:** [src/lib.rs:6-11](), [Cargo.toml:17](), [README.md:35-38]()

## Core Design Principles

### Zero-Copy Parsing

Goblin uses the `scroll` crate to enable zero-copy parsing, directly accessing binary data without intermediate allocations. Structure definitions use `#[repr(C)]` to match binary layouts exactly.

```mermaid
graph LR
    subgraph "Zero-Copy Pipeline"
        RawBytes["Raw Bytes<br/>(File/Memory)"]
        Scroll["scroll::Pread"]
        ReprC["#[repr(C)] Structs"]
        Unified["Unified Types"]
    end
    
    RawBytes --> Scroll
    Scroll --> ReprC
    ReprC --> Unified
    
    Note1["No intermediate<br/>allocations"]
    Note2["Direct memory<br/>access"]
    
    Scroll -.-> Note1
    ReprC -.-> Note2
```

**Diagram: Zero-Copy Parsing Architecture**

**Sources:** [src/lib.rs:8-10](), [README.md:35-36](), [Cargo.toml:31-33]()

### Endian-Aware Parsing

The library provides endianness-aware parsing through the `Container` and `Ctx` abstractions, enabling cross-platform binary analysis where host and target architectures differ.

```mermaid
graph TB
    subgraph "Parsing Context System"
        Container["container::Container<br/>Little (32-bit)<br/>Big (64-bit)"]
        Endian["scroll::Endian<br/>Little/Big"]
        Ctx["container::Ctx<br/>{ container, le }"]
    end
    
    subgraph "Usage"
        Detection["Magic Number<br/>Detection"]
        Parse["Format-Specific<br/>Parser"]
        Types["Architecture-Specific<br/>Types"]
    end
    
    Container --> Ctx
    Endian --> Ctx
    Detection --> Ctx
    Ctx --> Parse
    Parse --> Types
```

**Diagram: Endian-Aware Context System**

**Sources:** [src/lib.rs:117-206](), [README.md:59-62]()

### Configurable Compilation

Goblin's feature flag system enables fine-grained control over compiled functionality, supporting environments from bare-metal kernels to full-featured analysis tools.

**Sources:** [Cargo.toml:35-60](), [README.md:90-104](), [src/lib.rs:63-80]()

## Key Use Cases

Goblin is designed to support four primary use cases, each enabled by specific feature configurations:

### 1. No-std Core Structures

Minimal `#[repr(C)]` structure definitions without heap allocation. Suitable for kernel code and embedded systems.

**Features:** `elf64` or `elf32` (no `std`, no `alloc`)

**Sources:** [README.md:50](), [src/lib.rs:17]()

### 2. Type Punning

Generic code that works across 32-bit and 64-bit variants without duplication. Architecture-specific types convert to unified representations.

**Features:** `elf32 + elf64` or `pe32 + pe64`

**Sources:** [README.md:52-53](), [src/lib.rs:19]()

### 3. Standard Mode

Full parsing with file I/O, convenience allocations, and helper methods via `Pread`/`Pwrite` traits.

**Features:** `std` (includes `alloc`)

**Sources:** [README.md:55-57](), [src/lib.rs:21]()

### 4. Foreign Endianness Analysis

Cross-platform binary analysis with support for parsing binaries of different endianness than the host machine.

**Features:** `endian_fd`

**Sources:** [README.md:59-62](), [src/lib.rs:23](), [Cargo.toml:50]()

## Architecture Overview

### Unified Entry Point: Object::parse

The `Object` enum provides a unified interface for parsing any supported binary format through automatic format detection.

```mermaid
graph TB
    subgraph "Object Parsing Dispatch"
        Bytes["bytes: &[u8]"]
        Parse["Object::parse()"]
        Peek["peek_bytes()"]
        Hint["Hint enum"]
    end
    
    subgraph "Object Variants"
        ObjELF["Object::Elf"]
        ObjPE["Object::PE"]
        ObjTE["Object::TE"]
        ObjCOFF["Object::COFF"]
        ObjMach["Object::Mach"]
        ObjArchive["Object::Archive"]
        ObjUnknown["Object::Unknown"]
    end
    
    Bytes --> Parse
    Parse --> Peek
    Peek --> Hint
    Hint --> ObjELF
    Hint --> ObjPE
    Hint --> ObjTE
    Hint --> ObjCOFF
    Hint --> ObjMach
    Hint --> ObjArchive
    Hint --> ObjUnknown
```

**Diagram: Object::parse Dispatch Mechanism**

The `Object::parse` method at [src/lib.rs:309-323]() examines the first 16 bytes using `peek_bytes` [src/lib.rs:248-273]() to determine the binary format, then dispatches to the appropriate format-specific parser.

**Sources:** [src/lib.rs:286-324](), [src/lib.rs:224-236](), [src/lib.rs:248-284]()

### Format Detection: Magic Numbers

```mermaid
graph LR
    subgraph "Magic Number Detection"
        Bytes16["First 16 bytes"]
        ELFMagic["0x7F 'ELF'"]
        ArchMagic["'!<arch>\n'"]
        DOS["MZ (0x5A4D)"]
        TE["VZ (0x5A56)"]
        COFF["Machine codes"]
        Mach["Mach magic"]
    end
    
    subgraph "Hint Results"
        HintELF["Hint::Elf"]
        HintPE["Hint::PE"]
        HintTE["Hint::TE"]
        HintCOFF["Hint::COFF"]
        HintMach["Hint::Mach/MachFat"]
        HintArch["Hint::Archive"]
        HintUnk["Hint::Unknown"]
    end
    
    Bytes16 --> ELFMagic
    Bytes16 --> ArchMagic
    Bytes16 --> DOS
    Bytes16 --> TE
    Bytes16 --> COFF
    Bytes16 --> Mach
    
    ELFMagic --> HintELF
    ArchMagic --> HintArch
    DOS --> HintPE
    TE --> HintTE
    COFF --> HintCOFF
    Mach --> HintMach
```

**Diagram: Magic Number Detection Flow**

The `Hint` enum [src/lib.rs:224-236]() represents detected binary formats. The `HintData` struct [src/lib.rs:217-222]() captures endianness and architecture size information extracted from headers.

**Sources:** [src/lib.rs:248-273](), [src/lib.rs:217-236]()

## Feature Flag System

### Feature Layers

Goblin organizes features into three capability layers:

| Layer | Dependencies | Capabilities | Use Case |
|-------|--------------|--------------|----------|
| **Base** | None (no_std) | `#[repr(C)]` structs, constants | Bare-metal kernels |
| **alloc** | `alloc`, `scroll/derive`, `log` | Collections, traits, parsing functions | Embedded systems with heap |
| **std** | `std` (implies `alloc`) | File I/O, `Error` trait, convenience APIs | Desktop/server applications |

**Sources:** [Cargo.toml:48-49](), [README.md:103]()

### Format-Specific Features

Each binary format can be enabled independently:

```mermaid
graph TB
    subgraph "Format Features"
        ELF32["elf32<br/>(no dependencies)"]
        ELF64["elf64<br/>(no dependencies)"]
        MACH32["mach32<br/>(requires alloc + endian_fd)"]
        MACH64["mach64<br/>(requires alloc + endian_fd)"]
        PE32["pe32<br/>(requires alloc + endian_fd)"]
        PE64["pe64<br/>(requires alloc + endian_fd)"]
        TE["te<br/>(requires alloc + endian_fd)"]
        ARCH["archive<br/>(requires alloc)"]
    end
    
    subgraph "Dependencies"
        Alloc["alloc feature"]
        EndianFD["endian_fd feature"]
    end
    
    MACH32 --> Alloc
    MACH32 --> EndianFD
    MACH64 --> Alloc
    MACH64 --> EndianFD
    PE32 --> Alloc
    PE32 --> EndianFD
    PE64 --> Alloc
    PE64 --> EndianFD
    TE --> Alloc
    TE --> EndianFD
    ARCH --> Alloc
```

**Diagram: Format Feature Dependencies**

**Sources:** [Cargo.toml:51-60](), [README.md:94-102]()

### Default Features

The default feature set enables all formats with full functionality:

```rust
// From Cargo.toml:36-47
default = [
    "std",
    "elf32", "elf64",
    "mach32", "mach64",
    "pe32", "pe64", "te",
    "archive",
    "endian_fd",
]
```

**Sources:** [Cargo.toml:36-47]()

## Core Abstractions

### Container and Ctx

The `Container` enum distinguishes between 32-bit (`Little`) and 64-bit (`Big`) architectures. The `Ctx` struct combines container size with endianness information.

```mermaid
graph TB
    subgraph "container module"
        ContainerEnum["Container enum<br/>Little (32-bit)<br/>Big (64-bit)"]
        EndianEnum["Endian enum<br/>(from scroll)"]
        CtxStruct["Ctx struct<br/>{ container, le }"]
    end
    
    subgraph "Methods"
        IsBig["is_big() -> bool"]
        IsLE["is_little_endian() -> bool"]
        Size["size() -> usize<br/>(4 or 8)"]
    end
    
    subgraph "Usage in Parsers"
        ELFParse["Elf::parse<br/>uses Ctx"]
        PEParse["PE::parse<br/>uses Ctx"]
        MachParse["Mach::parse<br/>uses Ctx"]
    end
    
    ContainerEnum --> CtxStruct
    EndianEnum --> CtxStruct
    CtxStruct --> IsBig
    CtxStruct --> IsLE
    CtxStruct --> Size
    CtxStruct --> ELFParse
    CtxStruct --> PEParse
    CtxStruct --> MachParse
```

**Diagram: Container and Ctx Architecture**

**Sources:** [src/lib.rs:117-206]()

### Integration with scroll

Goblin uses the `scroll` crate for zero-copy parsing. The `Pread` and `Pwrite` traits enable reading/writing binary data with context:

```rust
// Example pattern used throughout goblin
use scroll::{Pread, ctx};

// Read with context
let value: Type = bytes.pread_with(offset, ctx)?;

// Architecture-specific types implement TryFromCtx
impl<'a> ctx::TryFromCtx<'a, Ctx> for SomeStruct { ... }
```

**Sources:** [Cargo.toml:31-33](), [src/lib.rs:8]()

### Common Data Structures

Several shared abstractions appear across formats:

| Structure | Module | Purpose |
|-----------|--------|---------|
| `Strtab` | `strtab` | String table parsing with lazy/preparsed modes |
| `Container` | `container` | Architecture size abstraction |
| `Ctx` | `container` | Parsing context (size + endianness) |
| `Error` | `error` | Unified error handling |

**Sources:** [src/lib.rs:114](), [src/lib.rs:112](), [src/lib.rs:117-206]()

## Type Punning Pattern

Goblin enables generic code across 32-bit and 64-bit variants through a unified type pattern:

```mermaid
graph LR
    subgraph "Architecture-Specific Types"
        Type32["sym32::Sym<br/>(32-bit fields)"]
        Type64["sym64::Sym<br/>(64-bit fields)"]
    end
    
    subgraph "Unified Type"
        Unified["Sym<br/>(uses u64 for all)"]
    end
    
    subgraph "Generic Code"
        Function["fn process_symbol<br/>(sym: &Sym)"]
    end
    
    Type32 --> Unified
    Type64 --> Unified
    Unified --> Function
    
    Note["Works with both<br/>32 and 64-bit<br/>without macros"]
    Function -.-> Note
```

**Diagram: Type Punning Architecture**

For ELF, architecture-specific types are re-exported under `elf32` and `elf64` modules [src/lib.rs:336-367](), while unified types like `elf::Sym` work across both variants.

**Sources:** [src/lib.rs:336-367](), [README.md:52-53]()

## Compilation Variants

The feature flag system enables dramatically different compilation profiles:

### Kernel Build (Minimal)
```toml
goblin = { version = "0.10", default-features = false, features = ["elf64"] }
```
Provides only ELF64 structure definitions, no allocations, no I/O.

### Embedded System (Selective)
```toml
goblin = { version = "0.10", default-features = false, 
          features = ["alloc", "elf32", "pe32"] }
```
Enables parsing with heap allocation but without file I/O.

### Analysis Tool (Full)
```toml
goblin = { version = "0.10" }  # Uses default features
```
All formats with full capabilities including cross-endian support.

**Sources:** [README.md:50-62](), [Makefile:26-50]()

## External Dependencies

Goblin has minimal external dependencies:

| Crate | Purpose | Required For |
|-------|---------|--------------|
| `scroll` | Zero-copy parsing traits (`Pread`, `Pwrite`) | All features |
| `plain` | POD type validation | Base (no_std) |
| `log` | Warning/debug logging | `alloc` feature |

**Sources:** [Cargo.toml:23-33]()

## Error Handling

The `error` module provides unified error handling with the `Error` enum. Parsers support two modes:
- **Strict mode**: Fail immediately on any malformed data
- **Permissive mode**: Log errors and continue best-effort parsing

For details, see [Error Handling and Parse Modes](#8).

**Sources:** [src/lib.rs:112](), [CHANGELOG.md:18-19]()

## Next Steps

- For basic usage patterns, see [Getting Started](#2)
- For architectural deep-dive, see [Core Architecture](#3)
- For format-specific documentation, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), or [Archive Format Support](#7)
- For advanced configuration, see [Feature Flags and no_std Support](#9.1)

---

