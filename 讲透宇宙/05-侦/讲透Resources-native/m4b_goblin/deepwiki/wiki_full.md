# Page: Overview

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

# Page: Getting Started

# Getting Started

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



This page guides you through adding goblin to your project, selecting the appropriate feature flags for your use case, and performing your first binary parse. It covers the basic installation process, the feature flag system, and the unified `Object::parse` entry point for format detection and parsing.

For detailed information about the core architecture and abstractions, see [Core Architecture](#3). For format-specific parsing details, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), and [Archive Format Support](#7).

## Installation

Add goblin to your `Cargo.toml` dependencies section:

```toml
[dependencies]
goblin = "0.10"
```

The library requires Rust 1.85.0 or later (Rust 2024 edition).

**Sources:** [Cargo.toml:1-30](), [README.md:23-30]()

## Understanding Feature Flags

Goblin uses a sophisticated feature flag system to enable compilation for dramatically different environments. The library has three capability layers and multiple format-specific flags that can be independently selected.

### Capability Layers

| Layer | Description | Enables |
|-------|-------------|---------|
| Base (no features) | `no_std` compatible | `#[repr(C)]` struct definitions, constants only |
| `alloc` | Heap allocation support | Collections, parsing functions, `Vec`/`String` types |
| `std` | Standard library support | File I/O, `Error` trait, convenience APIs |

### Format-Specific Features

| Feature | Description | Dependencies |
|---------|-------------|--------------|
| `elf32` | 32-bit ELF parsing | None (works with base layer) |
| `elf64` | 64-bit ELF parsing | None (works with base layer) |
| `mach32` | 32-bit Mach-O parsing | `alloc`, `endian_fd`, `archive` |
| `mach64` | 64-bit Mach-O parsing | `alloc`, `endian_fd`, `archive` |
| `pe32` | 32-bit PE parsing | `alloc`, `endian_fd` |
| `pe64` | 64-bit PE parsing | `alloc`, `endian_fd` |
| `te` | Terse Executable (TE) parsing | `alloc`, `endian_fd` |
| `archive` | Unix archive parsing | `alloc` |
| `endian_fd` | Foreign endianness support | `alloc` |

### Default Features

The default feature set includes all formats and capabilities:

```toml
default = ["std", "elf32", "elf64", "mach32", "mach64", 
           "pe32", "pe64", "te", "archive", "endian_fd"]
```

**Sources:** [Cargo.toml:35-59](), [README.md:90-104]()

### Common Feature Configurations

```mermaid
graph TB
    subgraph "Kernel Build"
        K1["no default features"]
        K2["elf64 only"]
        K3["no_std compatible"]
        K1 --> K2
        K2 --> K3
    end
    
    subgraph "Embedded Bootloader"
        E1["no default features"]
        E2["alloc + pe32"]
        E3["Heap but no I/O"]
        E1 --> E2
        E2 --> E3
    end
    
    subgraph "Analysis Tool"
        A1["default features"]
        A2["All formats"]
        A3["std + endian_fd"]
        A1 --> A2
        A2 --> A3
    end
    
    subgraph "Cross-Platform Tool"
        C1["std + endian_fd"]
        C2["elf32 + elf64"]
        C3["pe32 + pe64"]
        C1 --> C2
        C2 --> C3
    end
```

**Diagram: Common Feature Flag Combinations for Different Use Cases**

To disable default features and select only what you need:

```toml
[dependencies]
goblin = { version = "0.10", default-features = false, features = ["elf64"] }
```

**Sources:** [Cargo.toml:35-59](), [README.md:48-73](), [src/lib.rs:63-80]()

## Your First Parse

Goblin provides a unified entry point through `Object::parse()` that automatically detects the binary format and returns the appropriate parsed structure.

### Basic Parsing Example

```rust
use goblin::{Object, error};
use std::fs;

fn main() -> error::Result<()> {
    let buffer = fs::read("/bin/ls")?;
    
    match Object::parse(&buffer)? {
        Object::Elf(elf) => {
            println!("ELF binary with {} sections", elf.section_headers.len());
        },
        Object::PE(pe) => {
            println!("PE binary with {} sections", pe.sections.len());
        },
        Object::Mach(mach) => {
            println!("Mach-O binary");
        },
        Object::Archive(archive) => {
            println!("Archive with {} members", archive.len());
        },
        Object::COFF(coff) => {
            println!("COFF object file");
        },
        Object::TE(te) => {
            println!("TE (Terse Executable)");
        },
        Object::Unknown(magic) => {
            println!("Unknown format with magic: 0x{:x}", magic);
        },
    }
    
    Ok(())
}
```

**Sources:** [src/lib.rs:27-61](), [README.md:48-73]()

### Parsing Pipeline

```mermaid
flowchart LR
    Input["bytes: &[u8]"]
    Parse["Object::parse()"]
    Hint["peek_bytes()"]
    Magic["Read magic bytes<br/>(first 16 bytes)"]
    
    ElfParse["elf::Elf::parse()"]
    PEParse["pe::PE::parse()"]
    MachParse["mach::Mach::parse()"]
    ArchParse["archive::Archive::parse()"]
    COFFParse["pe::Coff::parse()"]
    TEParse["pe::TE::parse()"]
    
    ObjElf["Object::Elf"]
    ObjPE["Object::PE"]
    ObjMach["Object::Mach"]
    ObjArch["Object::Archive"]
    ObjCOFF["Object::COFF"]
    ObjTE["Object::TE"]
    ObjUnk["Object::Unknown"]
    
    Input --> Parse
    Parse --> Hint
    Hint --> Magic
    
    Magic -->|"0x7f 'ELF'"| ElfParse
    Magic -->|"'MZ'"| PEParse
    Magic -->|"'VZ'"| TEParse
    Magic -->|"Machine type"| COFFParse
    Magic -->|"0xfeedface<br/>0xfeedfacf<br/>0xcafebabe"| MachParse
    Magic -->|"'!<arch>'"| ArchParse
    Magic -->|"Other"| ObjUnk
    
    ElfParse --> ObjElf
    PEParse --> ObjPE
    MachParse --> ObjMach
    ArchParse --> ObjArch
    COFFParse --> ObjCOFF
    TEParse --> ObjTE
```

**Diagram: Object::parse() Format Detection and Dispatch Flow**

The parsing process involves:

1. **Format Detection**: `peek_bytes()` examines the first 16 bytes to identify the magic number
2. **Format Dispatch**: Based on the detected format, the appropriate parser is invoked
3. **Object Creation**: The parsed structure is wrapped in the corresponding `Object` enum variant

**Sources:** [src/lib.rs:245-284](), [src/lib.rs:307-324]()

## Understanding Object Variants

The `Object` enum provides a unified interface for all supported binary formats. Each variant contains a format-specific parsed structure.

### Object Enum Variants

```mermaid
graph TB
    Object["Object<'a>"]
    
    ElfVar["Object::Elf(elf::Elf<'a>)"]
    PEVar["Object::PE(pe::PE<'a>)"]
    TEVar["Object::TE(pe::TE<'a>)"]
    COFFVar["Object::COFF(pe::Coff<'a>)"]
    MachVar["Object::Mach(mach::Mach<'a>)"]
    ArchVar["Object::Archive(archive::Archive<'a>)"]
    UnkVar["Object::Unknown(u64)"]
    
    Object --> ElfVar
    Object --> PEVar
    Object --> TEVar
    Object --> COFFVar
    Object --> MachVar
    Object --> ArchVar
    Object --> UnkVar
    
    ElfVar --> ElfDesc["Unix/Linux executables<br/>ELF32/ELF64<br/>Shared libraries, cores"]
    PEVar --> PEDesc["Windows executables<br/>PE32/PE32+<br/>DLLs, EXEs"]
    TEVar --> TEDesc["UEFI firmware<br/>Terse Executable<br/>Compact PE variant"]
    COFFVar --> COFFDesc["Object files<br/>COFF format<br/>Unlinked code"]
    MachVar --> MachDesc["macOS/iOS binaries<br/>Mach-O 32/64<br/>Fat binaries"]
    ArchVar --> ArchDesc["Static libraries<br/>.a archives<br/>Multiple objects"]
    UnkVar --> UnkDesc["Unrecognized format<br/>Magic number value<br/>Raw u64"]
```

**Diagram: Object Enum Variants and Their Formats**

### Variant Details

| Variant | Type | Format | Common Extensions |
|---------|------|--------|-------------------|
| `Object::Elf` | `elf::Elf<'a>` | ELF32/ELF64 | `.so`, `.o`, (none) |
| `Object::PE` | `pe::PE<'a>` | PE32/PE32+ | `.exe`, `.dll`, `.sys` |
| `Object::TE` | `pe::TE<'a>` | Terse Executable | `.efi` |
| `Object::COFF` | `pe::Coff<'a>` | COFF object | `.obj`, `.o` |
| `Object::Mach` | `mach::Mach<'a>` | Mach-O 32/64/Fat | `.dylib`, `.bundle`, (none) |
| `Object::Archive` | `archive::Archive<'a>` | Unix archive | `.a`, `.lib` |
| `Object::Unknown` | `u64` | Unrecognized | N/A |

### Magic Number Detection

```mermaid
graph LR
    Bytes["First 16 bytes"]
    
    Check1{"bytes[0..4]<br/>== 0x7f 'ELF'?"}
    Check2{"bytes[0..8]<br/>== '!<arch>\n'?"}
    Check3{"bytes[0..2]<br/>== 'MZ'?"}
    Check4{"bytes[0..2]<br/>== 'VZ'?"}
    Check5{"bytes[0..4]<br/>Mach magic?"}
    Check6{"bytes[0..2]<br/>COFF machine?"}
    
    HintElf["Hint::Elf"]
    HintArch["Hint::Archive"]
    HintPE["Hint::PE"]
    HintTE["Hint::TE"]
    HintMach["Hint::Mach or<br/>Hint::MachFat"]
    HintCOFF["Hint::COFF"]
    HintUnk["Hint::Unknown"]
    
    Bytes --> Check1
    Check1 -->|Yes| HintElf
    Check1 -->|No| Check2
    Check2 -->|Yes| HintArch
    Check2 -->|No| Check3
    Check3 -->|Yes| HintPE
    Check3 -->|No| Check4
    Check4 -->|Yes| HintTE
    Check4 -->|No| Check5
    Check5 -->|Yes| HintMach
    Check5 -->|No| Check6
    Check6 -->|Yes| HintCOFF
    Check6 -->|No| HintUnk
```

**Diagram: Magic Number Detection Logic in peek_bytes()**

**Sources:** [src/lib.rs:286-324](), [src/lib.rs:245-273]()

## Accessing Parsed Data

Once you have an `Object` variant, you can access format-specific fields and methods.

### Common Access Patterns

```mermaid
graph TB
    subgraph "ELF Access"
        E1["Object::Elf(elf)"]
        E2["elf.header<br/>(file header)"]
        E3["elf.section_headers<br/>(sections)"]
        E4["elf.program_headers<br/>(segments)"]
        E5["elf.syms<br/>(symbols)"]
        E6["elf.dynstrtab<br/>(string table)"]
        E1 --> E2
        E1 --> E3
        E1 --> E4
        E1 --> E5
        E1 --> E6
    end
    
    subgraph "PE Access"
        P1["Object::PE(pe)"]
        P2["pe.header<br/>(headers)"]
        P3["pe.sections<br/>(section table)"]
        P4["pe.imports<br/>(import table)"]
        P5["pe.exports<br/>(export table)"]
        P1 --> P2
        P1 --> P3
        P1 --> P4
        P1 --> P5
    end
    
    subgraph "Mach-O Access"
        M1["Object::Mach(mach)"]
        M2["mach enum:<br/>Fat or Binary"]
        M3["Binary.header<br/>(mach header)"]
        M4["Binary.load_commands<br/>(LC_*)"]
        M5["Binary.segments<br/>(segments)"]
        M1 --> M2
        M2 --> M3
        M2 --> M4
        M2 --> M5
    end
    
    subgraph "Archive Access"
        A1["Object::Archive(archive)"]
        A2["archive.members()<br/>(iterator)"]
        A3["archive.get(name)<br/>(by name)"]
        A4["archive.len()<br/>(member count)"]
        A1 --> A2
        A1 --> A3
        A1 --> A4
    end
```

**Diagram: Common Field Access Patterns for Each Object Variant**

**Sources:** [src/lib.rs:27-61]()

## Error Handling

Goblin uses a `Result` type with a custom `Error` enum for error handling.

```rust
use goblin::error;

fn parse_binary(bytes: &[u8]) -> error::Result<()> {
    let obj = goblin::Object::parse(bytes)?;
    // ... work with obj
    Ok(())
}
```

Common error conditions include:
- Malformed binary structures
- Truncated or incomplete data
- Invalid magic numbers
- Out-of-bounds accesses

For more details on error handling modes (strict vs. permissive), see [Error Handling and Parse Modes](#8).

**Sources:** [src/lib.rs:27-61](), [src/error.rs]() (referenced indirectly)

## Minimal Examples

### Example 1: Detect Binary Format

```rust
use goblin::Object;

fn detect_format(bytes: &[u8]) -> &'static str {
    match Object::parse(bytes) {
        Ok(Object::Elf(_)) => "ELF",
        Ok(Object::PE(_)) => "PE",
        Ok(Object::Mach(_)) => "Mach-O",
        Ok(Object::Archive(_)) => "Archive",
        Ok(Object::COFF(_)) => "COFF",
        Ok(Object::TE(_)) => "TE",
        Ok(Object::Unknown(_)) => "Unknown",
        Err(_) => "Parse Error",
    }
}
```

### Example 2: List ELF Sections

```rust
use goblin::{Object, elf};

fn list_elf_sections(bytes: &[u8]) -> Result<Vec<String>, Box<dyn std::error::Error>> {
    if let Object::Elf(elf) = Object::parse(bytes)? {
        let mut sections = Vec::new();
        for section in &elf.section_headers {
            if let Some(name) = elf.shdr_strtab.get_at(section.sh_name) {
                sections.push(name.to_string());
            }
        }
        Ok(sections)
    } else {
        Err("Not an ELF file".into())
    }
}
```

**Sources:** [src/lib.rs:27-61](), [README.md:48-73]()

## Next Steps

After completing this guide, you should be able to:
- Add goblin to your project with appropriate features
- Parse binary files using `Object::parse()`
- Match on `Object` variants to access format-specific data

To learn more:

- **Core Architecture**: See [Core Architecture](#3) for details on `Container`, `Ctx`, and the scroll integration
- **Format-Specific Parsing**: See [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), or [Archive Format Support](#7)
- **Advanced Configuration**: See [Feature Flags and no_std Support](#9.1) for embedded/kernel use cases
- **Cross-Platform Analysis**: See [Cross-Platform Binary Analysis](#9.2) for foreign endianness handling
- **Practical Examples**: See [Examples and Usage Patterns](#10) for complete example programs

**Sources:** [README.md:1-336](), [src/lib.rs:1-397](), [Cargo.toml:1-67]()

---

# Page: Core Architecture

# Core Architecture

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



This document explains the core architectural components that provide goblin's unified binary parsing interface. It covers the main entry point (`Object::parse()`), the binary format detection system, and the context management that enables cross-platform parsing. For specific binary format parsing details, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), and [Archive Format Support](#7).

## Unified Parsing Interface

The goblin library provides a single entry point for parsing any supported binary format through the `Object::parse()` method. This method automatically detects the binary format and returns the appropriate parsed representation wrapped in an `Object` enum.

```mermaid
graph TB
    RawBytes["Raw Binary Data"] --> ParseMethod["Object::parse()"]
    ParseMethod --> HintSystem["Binary Format Detection"]
    HintSystem --> ObjectEnum["Object Enum Variants"]
    
    ObjectEnum --> ElfVariant["Object::Elf(elf::Elf)"]
    ObjectEnum --> PEVariant["Object::PE(pe::PE)"]
    ObjectEnum --> TEVariant["Object::TE(pe::TE)"]
    ObjectEnum --> COFFVariant["Object::COFF(pe::Coff)"]
    ObjectEnum --> MachVariant["Object::Mach(mach::Mach)"]
    ObjectEnum --> ArchiveVariant["Object::Archive(archive::Archive)"]
    ObjectEnum --> UnknownVariant["Object::Unknown(magic)"]
```

**Title: Unified Parsing Interface Flow**

The `Object` enum serves as the central abstraction, defined with variants for each supported format. The parsing method leverages the hint system to determine the correct format-specific parser to invoke.

Sources: [src/lib.rs:289-305](), [src/lib.rs:308-324]()

## Binary Format Detection System

Binary format detection relies on examining magic numbers and structural markers in the first 16 bytes of the binary data. The `Hint` system encapsulates this detection logic.

### Hint System Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `Hint` enum | Represents detected format with metadata | [src/lib.rs:224-236]() |
| `HintData` struct | Contains endianness and architecture info | [src/lib.rs:217-222]() |
| `peek_bytes()` function | Performs magic number detection | [src/lib.rs:248-273]() |
| `take_hint_bytes()` function | Safely extracts first 16 bytes | [src/lib.rs:211-215]() |

```mermaid
flowchart TD
    InputBytes["Raw Bytes"] --> TakeHint["take_hint_bytes()"]
    TakeHint --> Check16["Length >= 16?"]
    Check16 -->|No| TooShort["Error::Malformed"]
    Check16 -->|Yes| PeekBytes["peek_bytes()"]
    
    PeekBytes --> ElfCheck["ELF Magic?<br/>0x7F454C46"]
    PeekBytes --> ArchiveCheck["Archive Magic?<br/>!&lt;arch&gt;"]
    PeekBytes --> DOSCheck["DOS Magic?<br/>MZ"]
    PeekBytes --> TECheck["TE Magic?"]
    PeekBytes --> COFFCheck["COFF Machine?"]
    PeekBytes --> MachCheck["Mach-O Magic?"]
    
    ElfCheck -->|Yes| ElfHint["Hint::Elf(HintData)"]
    ArchiveCheck -->|Yes| ArchiveHint["Hint::Archive"]
    DOSCheck -->|Yes| PEHint["Hint::PE"]
    TECheck -->|Yes| TEHint["Hint::TE"]
    COFFCheck -->|Yes| COFFHint["Hint::COFF"]
    MachCheck -->|Yes| MachHint["Hint::Mach/MachFat"]
    
    PeekBytes -->|No Match| UnknownHint["Hint::Unknown(magic)"]
```

**Title: Binary Format Detection Logic Flow**

The detection system examines magic numbers in a specific order, with ELF and archive formats checked first, followed by PE-family formats, and finally Mach-O formats. Each hint carries format-specific metadata like endianness and architecture information.

Sources: [src/lib.rs:248-273](), [src/lib.rs:211-215](), [src/lib.rs:217-236]()

## Object Enum and Format Dispatch

The `Object` enum provides a unified interface while maintaining type safety for different binary formats. Each variant contains the format-specific parsed representation.

### Object Variants

| Variant | Contained Type | Description |
|---------|----------------|-------------|
| `Elf` | `elf::Elf<'a>` | ELF32/ELF64 binaries |
| `PE` | `pe::PE<'a>` | PE32/PE32+ executables |
| `TE` | `pe::TE<'a>` | Terse Executable format |
| `COFF` | `pe::Coff<'a>` | Common Object File Format |
| `Mach` | `mach::Mach<'a>` | Mach-O binaries and fat binaries |
| `Archive` | `archive::Archive<'a>` | Unix archive files |
| `Unknown` | `u64` | Unrecognized format with magic number |

The parsing dispatch occurs in `Object::parse()` where the hint determines which format-specific parser to invoke:

```mermaid
graph LR
    HintElf["Hint::Elf"] --> ElfParse["elf::Elf::parse()"]
    HintMach["Hint::Mach/MachFat"] --> MachParse["mach::Mach::parse()"]
    HintPE["Hint::PE"] --> PEParse["pe::PE::parse()"]
    HintTE["Hint::TE"] --> TEParse["pe::TE::parse()"]
    HintCOFF["Hint::COFF"] --> COFFParse["pe::Coff::parse()"]
    HintArchive["Hint::Archive"] --> ArchiveParse["archive::Archive::parse()"]
    HintUnknown["Hint::Unknown"] --> UnknownObject["Object::Unknown"]
```

**Title: Hint to Parser Dispatch Mapping**

Sources: [src/lib.rs:289-305](), [src/lib.rs:311-319]()

## Context System

The context system provides endianness and architecture information needed for cross-platform binary parsing. It consists of two main components working together to drive the scroll-based parsing infrastructure.

### Container and Context Types

The `Container` enum represents architecture width (32-bit vs 64-bit), while the `Ctx` struct combines container information with endianness data:

| Type | Definition | Purpose |
|------|------------|---------|
| `Container` | `enum { Little, Big }` | Encodes 32-bit vs 64-bit architecture |
| `Ctx` | `struct { container, le }` | Combines container + endianness for parsing |
| `CONTAINER` | Platform-dependent constant | Default container based on target pointer width |

```mermaid
graph TB
    TargetWidth["target_pointer_width"] --> ContainerDefault["CONTAINER constant<br/>Little: 32-bit<br/>Big: 64-bit"]
    
    ContainerEnum["Container enum"] --> CtxStruct["Ctx struct"]
    ScrollEndian["scroll::Endian"] --> CtxStruct
    
    ContainerDefault --> ContainerEnum
    
    CtxStruct --> CtxMethods["Ctx methods:<br/>is_big()<br/>is_little_endian()<br/>size()"]
    
    CtxStruct --> ScrollParsing["Drives scroll::Pread<br/>scroll::Pwrite"]
    
    CtxMethods --> SizeCalculation["Address/pointer size<br/>Little: 4 bytes<br/>Big: 8 bytes"]
```

**Title: Context System Architecture**

The `Ctx` type implements `From<Container>` and `From<scroll::Endian>`, allowing flexible construction. The `size()` method returns 4 bytes for 32-bit or 8 bytes for 64-bit contexts, which is used throughout the parsing infrastructure. This context is propagated to all parsing operations via scroll's context parameter.

Sources: [src/lib.rs:117-206](), [src/lib.rs:149-177](), [src/lib.rs:169-176]()

## Scroll Integration and Zero-Copy Parsing

Goblin relies heavily on the `scroll` crate for zero-copy, context-aware binary parsing. The scroll integration enables efficient parsing without intermediate allocations while respecting endianness and architecture differences.

### Scroll Trait Integration

```mermaid
graph LR
    subgraph "scroll Crate Traits"
        Pread["scroll::Pread<br/>Read with context"]
        Pwrite["scroll::Pwrite<br/>Write with context"]
        IOread["scroll::IOread<br/>Read from io::Read"]
        IOwrite["scroll::IOwrite<br/>Write to io::Write"]
    end
    
    subgraph "Goblin Types"
        CtxType["Ctx type<br/>(Container + Endian)"]
        ElfStructs["ELF structs<br/>(Header, Sym, etc.)"]
        MachStructs["Mach-O structs<br/>(Header, Segment, etc.)"]
        PEStructs["PE structs<br/>(DosHeader, etc.)"]
    end
    
    CtxType --> Pread
    CtxType --> Pwrite
    
    Pread --> ElfStructs
    Pread --> MachStructs
    Pread --> PEStructs
    
    Pwrite --> ElfStructs
    Pwrite --> MachStructs
    Pwrite --> PEStructs
```

**Title: Scroll Trait Integration with Goblin Types**

The scroll crate provides the `Pread` and `Pwrite` traits that goblin's binary format structures implement. These traits accept a `Ctx` parameter that determines how to interpret bytes:

| Scroll Component | Goblin Usage | Purpose |
|------------------|--------------|---------|
| `scroll::Pread` | Implemented by format structs | Zero-copy reads with context |
| `scroll::Pwrite` | Implemented by format structs | Zero-copy writes with context |
| `scroll::Endian` | Embedded in `Ctx` | Endianness handling |
| `scroll/derive` | Via `alloc` feature | Automatic trait derivation |

The scroll dependency is configured with `default-features = false` in [Cargo.toml:31-33](), allowing goblin to work in `no_std` environments. When the `std` or `alloc` features are enabled, scroll provides additional functionality through its `derive` feature [Cargo.toml:49]().

Sources: [Cargo.toml:31-33](), [Cargo.toml:48-49](), [src/lib.rs:149-177]()

### Zero-Copy Parsing Pattern

```mermaid
flowchart TD
    RawBytes["Raw byte slice<br/>&[u8]"] --> PreadCall["bytes.pread_with::&lt;T&gt;(offset, ctx)"]
    
    CtxParam["Ctx parameter<br/>(Container + Endian)"] --> PreadCall
    
    PreadCall --> EndianCheck{"Endianness<br/>matches?"}
    
    EndianCheck -->|"Native"| DirectCast["Direct memory cast<br/>(zero-copy)"]
    EndianCheck -->|"Foreign"| ByteSwap["Byte swap during read<br/>(endian_fd feature)"]
    
    DirectCast --> TypedStruct["Typed struct<br/>(e.g., Sym, Header)"]
    ByteSwap --> TypedStruct
    
    TypedStruct --> Validation["plain crate validation<br/>(POD safety check)"]
```

**Title: Zero-Copy Parsing Flow with Scroll**

The parsing pattern uses scroll's `pread_with` method to extract typed structures directly from byte slices. The context parameter controls how bytes are interpreted, enabling cross-platform parsing while maintaining zero-copy performance when endianness matches the host.

Sources: [src/lib.rs:117-206](), [Cargo.toml:24]() (plain dependency)

## Unified vs Architecture-Specific Type Pattern

Goblin employs a dual-type pattern to handle 32-bit and 64-bit binary variants. Each format defines architecture-specific types that match binary layouts exactly, along with unified types that work across architectures.

### Type Hierarchy Pattern

```mermaid
graph TB
    subgraph "Architecture-Specific Types (repr(C))"
        Sym32["sym32::Sym<br/>(32-bit layout)"]
        Sym64["sym64::Sym<br/>(64-bit layout)"]
        Header32["header32::Header<br/>(32-bit layout)"]
        Header64["header64::Header<br/>(64-bit layout)"]
    end
    
    subgraph "Unified Types"
        UnifiedSym["Sym struct<br/>(64-bit fields)"]
        UnifiedHeader["Header struct<br/>(64-bit fields)"]
    end
    
    subgraph "Parsing Context"
        ContainerLittle["Container::Little"] --> ParseAs32["Parse as 32-bit"]
        ContainerBig["Container::Big"] --> ParseAs64["Parse as 64-bit"]
    end
    
    ParseAs32 --> Sym32
    ParseAs32 --> Header32
    ParseAs64 --> Sym64
    ParseAs64 --> Header64
    
    Sym32 --> ConvertTo["From/Into traits"] --> UnifiedSym
    Sym64 --> ConvertTo
    Header32 --> ConvertTo --> UnifiedHeader
    Header64 --> ConvertTo
```

**Title: Architecture-Specific to Unified Type Conversion**

### ELF Type Re-exports

The `elf32` and `elf64` modules re-export architecture-specific types, demonstrating the pattern:

| Module | Re-exported Types | Source Modules |
|--------|-------------------|----------------|
| `elf32` | `sym32`, `header32`, `reloc32`, `dyn32` | Feature-gated `#[cfg(feature = "elf32")]` |
| `elf64` | `sym64`, `header64`, `reloc64`, `dyn64` | Feature-gated `#[cfg(feature = "elf64")]` |

```mermaid
graph LR
    subgraph "Public API (elf32 module)"
        Elf32Sym["pub use sym::sym32"]
        Elf32Header["pub use header::header32"]
        Elf32Reloc["pub use reloc::reloc32"]
    end
    
    subgraph "Public API (elf64 module)"
        Elf64Sym["pub use sym::sym64"]
        Elf64Header["pub use header::header64"]
        Elf64Reloc["pub use reloc::reloc64"]
    end
    
    subgraph "Internal Implementation"
        SymImpl["sym module<br/>(sym32 + sym64 + Sym)"]
        HeaderImpl["header module<br/>(header32 + header64)"]
        RelocImpl["reloc module<br/>(reloc32 + reloc64)"]
    end
    
    SymImpl --> Elf32Sym
    SymImpl --> Elf64Sym
    HeaderImpl --> Elf32Header
    HeaderImpl --> Elf64Header
    RelocImpl --> Elf32Reloc
    RelocImpl --> Elf64Reloc
```

**Title: ELF Type Re-export Pattern**

This pattern allows users to write generic code that operates on `elf::Sym` while the parser automatically uses `sym32::Sym` or `sym64::Sym` based on the `Ctx` parameter.

Sources: [src/lib.rs:335-367](), [src/lib.rs:337-344](), [src/lib.rs:354-361]()

### Type Punning and Generic Functions

The unified type pattern enables "type punning" - writing a single function that works across architectures:

```mermaid
flowchart TD
    GenericFn["Generic function<br/>fn process(sym: &Sym)"] --> UsesUnified["Uses unified Sym type<br/>(u64 fields)"]
    
    Call32["Call with 32-bit binary"] --> Parse32["Parse creates sym32::Sym"]
    Call64["Call with 64-bit binary"] --> Parse64["Parse creates sym64::Sym"]
    
    Parse32 --> Convert32["Convert to unified Sym<br/>(u32 → u64 widening)"]
    Parse64 --> Convert64["Convert to unified Sym<br/>(u64 fields stay)"]
    
    Convert32 --> GenericFn
    Convert64 --> GenericFn
```

**Title: Type Punning Pattern for Cross-Architecture Functions**

The unified types use larger integer types (e.g., `u64` for addresses) that can represent both 32-bit and 64-bit values. This allows a single implementation to handle both architectures without macros or code duplication.

Sources: [README.md:50-53](), [src/lib.rs:335-367]()

## Lazy Parsing Containers

Goblin provides lazy-parsing container types that avoid upfront allocation and enable efficient iteration over large structures.

| Container Type | Purpose | Allocation Strategy |
|----------------|---------|---------------------|
| `Strtab` | String table access | Preparsed (validates offsets) or unparsed (lazy) |
| `Symtab` | Symbol table iteration | Lazy access via index |
| `RelocSection` | Relocation iteration | Lazy iteration over entries |

```mermaid
graph LR
    RawBytes["Raw binary bytes"] --> StrtabPreparsed["Strtab (preparsed)<br/>Validates all offsets"]
    RawBytes --> StrtabUnparsed["Strtab (unparsed)<br/>No upfront work"]
    
    RawBytes --> SymtabLazy["Symtab<br/>Lazy symbol access"]
    RawBytes --> RelocLazy["RelocSection<br/>Lazy reloc iteration"]
    
    StrtabPreparsed --> SafeAccess["Safe string access<br/>Prevents DoS"]
    StrtabUnparsed --> UnsafeAccess["Faster but unsafe<br/>get_unsafe()"]
    
    SymtabLazy --> OnDemandParse["Parse on access<br/>No upfront allocation"]
    RelocLazy --> IterParse["Parse during iteration<br/>No buffering"]
```

**Title: Lazy Parsing Container Strategies**

These containers use the scroll traits to parse structures on-demand rather than eagerly allocating and copying data. This design is critical for performance in scenarios like kernel loaders or malware analysis tools.

Sources: [src/strtab.rs:1]() (implied from imports), [CHANGELOG.md:208]() (strtab preparsing)

## Complete Architecture Overview

```mermaid
graph TB
    subgraph "Public API Layer"
        ObjectParse["Object::parse()"]
        ObjectEnum["Object enum variants"]
    end
    
    subgraph "Detection Layer"
        TakeHintBytes["take_hint_bytes()"]
        PeekBytes["peek_bytes()"]
        HintEnum["Hint enum"]
        HintData["HintData struct"]
    end
    
    subgraph "Format Parsers"
        ElfParser["elf::Elf::parse()"]
        PeParser["pe::PE::parse()"]
        MachParser["mach::Mach::parse()"]
        ArchiveParser["archive::Archive::parse()"]
        COFFParser["pe::Coff::parse()"]
        TEParser["pe::TE::parse()"]
    end
    
    subgraph "Context System"
        ContainerEnum["Container enum"]
        CtxStruct["Ctx struct"]
        EndianSupport["Endian support"]
    end
    
    subgraph "Error Handling"
        ErrorEnum["Error enum"]
        ResultType["Result<T> type"]
    end
    
    subgraph "Feature System"
        FeatureGates["Conditional compilation"]
        FormatFeatures["Format-specific features"]
    end
    
    RawBytes["Raw Binary Data"] --> ObjectParse
    ObjectParse --> TakeHintBytes
    TakeHintBytes --> PeekBytes
    PeekBytes --> HintEnum
    HintEnum --> ElfParser
    HintEnum --> PeParser
    HintEnum --> MachParser
    HintEnum --> ArchiveParser
    HintEnum --> COFFParser
    HintEnum --> TEParser
    
    ElfParser --> ObjectEnum
    PeParser --> ObjectEnum
    MachParser --> ObjectEnum
    ArchiveParser --> ObjectEnum
    COFFParser --> ObjectEnum
    TEParser --> ObjectEnum
    
    ContainerEnum --> CtxStruct
    EndianSupport --> CtxStruct
    CtxStruct -.-> ElfParser
    CtxStruct -.-> PeParser
    CtxStruct -.-> MachParser
    
    ErrorEnum -.-> ObjectParse
    ErrorEnum -.-> PeekBytes
    ResultType -.-> ObjectParse
    
    FeatureGates -.-> ElfParser
    FeatureGates -.-> PeParser
    FeatureGates -.-> MachParser
    FeatureGates -.-> ArchiveParser
    FormatFeatures -.-> FeatureGates
```

**Title: Complete Core Architecture Overview**

This architecture enables goblin to provide a unified interface while maintaining modularity and supporting various compilation configurations through feature flags. The design separates concerns between format detection, parsing dispatch, and format-specific implementations.

Sources: [src/lib.rs:289-324](), [src/lib.rs:117-206](), [src/lib.rs:211-273](), [src/error.rs:9-24]()

---

# Page: ELF Format Support

# ELF Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf/mod.rs](src/elf/mod.rs)

</details>



This document covers goblin's comprehensive support for parsing ELF (Executable and Linkable Format) files, which is the most complex and feature-rich binary format supported by the library. ELF format support includes parsing of executables, shared libraries, relocatable object files, and core dumps for both 32-bit and 64-bit architectures.

For specific details about ELF headers and file structure, see [ELF Headers and Structure](#4.1). For symbol tables and program headers, see [ELF Symbols and Program Headers](#4.2). For dynamic linking information, see [ELF Dynamic Linking and Relocations](#4.3). For note sections and auxiliary data, see [ELF Notes and Auxiliary Data](#4.4).

## Unified ELF Parsing Interface

The ELF module provides a unified parsing interface through the `Elf` struct that automatically handles both 32-bit and 64-bit ELF binaries. The main entry point is the `Elf::parse()` method, which performs comprehensive parsing and populates all relevant data structures.

```mermaid
graph TB
    subgraph "ELF Parsing Interface"
        parse_header["Elf::parse_header()"]
        parse_full["Elf::parse()"]
        lazy_parse["Elf::lazy_parse()"]
        
        subgraph "Core Data Structures"
            elf_struct["Elf<'a> struct"]
            header["Header"]
            program_headers["ProgramHeaders"]
            section_headers["SectionHeaders"]
            symtab["Symtab<'a>"]
            dynamic["Dynamic"]
        end
        
        subgraph "32/64-bit Headers"
            header32["header32::Header"]
            header64["header64::Header"]
        end
        
        subgraph "String Tables"
            shdr_strtab["shdr_strtab: Strtab<'a>"]
            dynstrtab["dynstrtab: Strtab<'a>"]
            strtab["strtab: Strtab<'a>"]
        end
        
        subgraph "Relocation Data"
            dynrelas["dynrelas: RelocSection<'a>"]
            dynrels["dynrels: RelocSection<'a>"]
            pltrelocs["pltrelocs: RelocSection<'a>"]
            shdr_relocs["shdr_relocs: Vec<(ShdrIdx, RelocSection<'a>)>"]
        end
    end
    
    parse_header --> header32
    parse_header --> header64
    parse_full --> elf_struct
    lazy_parse --> elf_struct
    
    elf_struct --> header
    elf_struct --> program_headers
    elf_struct --> section_headers
    elf_struct --> symtab
    elf_struct --> dynamic
    elf_struct --> shdr_strtab
    elf_struct --> dynstrtab
    elf_struct --> strtab
    elf_struct --> dynrelas
    elf_struct --> dynrels
    elf_struct --> pltrelocs
    elf_struct --> shdr_relocs
```

**ELF Parsing Architecture**

Sources: [src/elf/mod.rs:89-152](), [src/elf/mod.rs:223-415](), [src/elf/header.rs:203-297]()

## ELF Struct Components

The main `Elf` struct contains all parsed components of an ELF binary, providing a comprehensive view of the file's structure and contents.

| Component | Type | Purpose |
|-----------|------|---------|
| `header` | `Header` | ELF file header with basic metadata |
| `program_headers` | `ProgramHeaders` | Segments for runtime loading |
| `section_headers` | `SectionHeaders` | Sections for linking and debugging |
| `shdr_strtab` | `Strtab<'a>` | Section header string table |
| `dynstrtab` | `Strtab<'a>` | Dynamic string table |
| `dynsyms` | `Symtab<'a>` | Dynamic symbol table |
| `syms` | `Symtab<'a>` | Static symbol table |
| `strtab` | `Strtab<'a>` | Static string table |
| `dynamic` | `Option<Dynamic>` | Dynamic linking information |
| `dynrelas` | `RelocSection<'a>` | Dynamic relocations with addend |
| `dynrels` | `RelocSection<'a>` | Dynamic relocations without addend |
| `pltrelocs` | `RelocSection<'a>` | PLT relocation entries |
| `shdr_relocs` | `Vec<(ShdrIdx, RelocSection<'a>)>` | Section relocations by index |
| `libraries` | `Vec<&'a str>` | Dynamic library dependencies |
| `interpreter` | `Option<&'a str>` | Dynamic linker path |
| `is_64` | `bool` | Whether binary is 64-bit |
| `is_lib` | `bool` | Whether binary is shared library |
| `entry` | `u64` | Entry point address |

Sources: [src/elf/mod.rs:89-152]()

## Parsing Flow and Data Population

The parsing process follows a structured flow that builds up the `Elf` struct with all available information from the binary.

```mermaid
flowchart TD
    raw_bytes["Raw ELF Bytes"] --> parse_header["Elf::parse_header()"]
    parse_header --> header_validation["Header Validation & Magic Check"]
    
    header_validation --> parse_misc["parse_misc() - Extract basic info"]
    parse_misc --> ctx_creation["Create parsing context (Ctx)"]
    
    ctx_creation --> parse_program_headers["ProgramHeader::parse()"]
    parse_program_headers --> parse_interpreter["Extract PT_INTERP interpreter"]
    
    parse_interpreter --> parse_section_headers["SectionHeader::parse()"]
    parse_section_headers --> build_strtabs["Build string tables (get_strtab)"]
    
    build_strtabs --> parse_symbols["Parse symbol tables (SHT_SYMTAB)"]
    parse_symbols --> parse_dynamic["Dynamic::parse() - Process PT_DYNAMIC"]
    
    parse_dynamic --> extract_dynamic_info["Extract libraries, soname, rpaths"]
    extract_dynamic_info --> parse_relocations["Parse relocation sections"]
    
    parse_relocations --> parse_section_relocs["Parse section relocations (SHT_REL/SHT_RELA)"]
    parse_section_relocs --> parse_versioning["Parse version sections (symver)"]
    
    parse_versioning --> create_elf_struct["Create fully populated Elf struct"]
    
    subgraph "Context Information"
        misc_info["Misc { is_64, is_lib, entry, little_endian, ctx }"]
    end
    
    subgraph "Dynamic Information Processing"
        hash_len_calc["Calculate symbol count from hash tables"]
        reloc_sym_calc["Calculate max relocation symbol index"]
        dynsym_parse["Parse dynamic symbols with calculated count"]
    end
    
    parse_misc --> misc_info
    parse_dynamic --> hash_len_calc
    hash_len_calc --> reloc_sym_calc
    reloc_sym_calc --> dynsym_parse
    dynsym_parse --> extract_dynamic_info
```

**ELF Parsing Flow from Raw Bytes to Populated Structure**

Sources: [src/elf/mod.rs:262-415](), [src/elf/mod.rs:477-499](), [src/elf/mod.rs:426-467]()

## 32/64-bit Architecture Support

The ELF module provides transparent support for both 32-bit and 64-bit ELF binaries through a unified interface that automatically detects the architecture and uses appropriate parsing logic.

```mermaid
graph TB
    subgraph "Architecture Detection"
        ident_check["e_ident[EI_CLASS] check"]
        elfclass32["ELFCLASS32 = 1"]
        elfclass64["ELFCLASS64 = 2"]
    end
    
    subgraph "Container and Context"
        container_little["Container::Little (32-bit)"]
        container_big["Container::Big (64-bit)"]
        ctx_creation["Ctx::new(container, endianness)"]
    end
    
    subgraph "Header Types"
        header32_struct["header32::Header (u32 fields)"]
        header64_struct["header64::Header (u64 fields)"]
        unified_header["Unified Header (u64 fields)"]
    end
    
    subgraph "Size Constants"
        sizeof_ehdr_32["header32::SIZEOF_EHDR = 52"]
        sizeof_ehdr_64["header64::SIZEOF_EHDR = 64"]
    end
    
    ident_check --> elfclass32
    ident_check --> elfclass64
    
    elfclass32 --> container_little
    elfclass64 --> container_big
    
    container_little --> header32_struct
    container_big --> header64_struct
    
    header32_struct --> unified_header
    header64_struct --> unified_header
    
    container_little --> sizeof_ehdr_32
    container_big --> sizeof_ehdr_64
    
    container_little --> ctx_creation
    container_big --> ctx_creation
```

**32/64-bit Architecture Support Architecture**

The parsing logic automatically upcasts 32-bit values to 64-bit equivalents in the unified `Header` struct, ensuring consistent interfaces regardless of the underlying architecture.

Sources: [src/elf/header.rs:102-110](), [src/elf/header.rs:610-630](), [src/elf/mod.rs:477-499]()

## Feature Flag System

ELF parsing capabilities are controlled by feature flags that enable conditional compilation of specific functionality.

| Feature Flag | Dependencies | Purpose |
|--------------|--------------|---------|
| `elf32` | `alloc`, `endian_fd` | Enable 32-bit ELF support |
| `elf64` | `alloc`, `endian_fd` | Enable 64-bit ELF support |
| `endian_fd` | `alloc` | Enable foreign endianness support |
| `alloc` | - | Enable heap allocation for collections |

The unified ELF parser requires all three flags (`elf32`, `elf64`, `endian_fd`) to be enabled, controlled by the `if_sylvan!` macro:

```rust
// Lines 59-64 in src/elf/mod.rs
macro_rules! if_sylvan {
    ($($i:item)*) => ($(
        #[cfg(all(feature = "elf32", feature = "elf64", feature = "endian_fd"))]
        $i
    )*)
}
```

Sources: [src/elf/mod.rs:59-64](), [src/elf/mod.rs:66-84]()

## Note Section Iteration

The ELF parser provides specialized iterators for processing note sections, which contain auxiliary information like build IDs and ABI data.

```mermaid
graph LR
    subgraph "Note Iteration Interface"
        iter_note_headers["iter_note_headers()"]
        iter_note_sections["iter_note_sections()"]
        note_iterator["NoteIterator<'a>"]
    end
    
    subgraph "Program Header Notes"
        pt_note_search["Search for PT_NOTE in program_headers"]
        note_data_iter_ph["NoteDataIterator from p_offset/p_filesz"]
    end
    
    subgraph "Section Header Notes" 
        sht_note_search["Search for SHT_NOTE in section_headers"]
        section_name_filter["Optional section_name filtering"]
        note_data_iter_sh["NoteDataIterator from sh_offset/sh_size"]
    end
    
    iter_note_headers --> pt_note_search
    pt_note_search --> note_data_iter_ph
    note_data_iter_ph --> note_iterator
    
    iter_note_sections --> sht_note_search
    sht_note_search --> section_name_filter
    section_name_filter --> note_data_iter_sh
    note_data_iter_sh --> note_iterator
```

**Note Section Iteration Architecture**

Sources: [src/elf/mod.rs:155-217]()

## Error Handling and Validation

The ELF parser implements comprehensive error handling with validation of file structure and bounds checking.

| Validation Check | Error Type | Purpose |
|------------------|------------|---------|
| Magic number verification | `Error::BadMagic` | Ensure valid ELF file |
| Class validation | `Error::Malformed` | Validate 32/64-bit class |
| Endianness validation | `Error::Malformed` | Validate byte order |
| Size bounds checking | `Error::Malformed` | Prevent buffer overruns |
| Hash table validation | `Error::Malformed` | Validate symbol hash tables |

The parser uses the `scroll` crate's context system (`Ctx`) to handle endianness and container size consistently throughout the parsing process.

Sources: [src/elf/header.rs:333-358](), [src/elf/mod.rs:426-467](), [src/elf/mod.rs:459-467]()

---

# Page: ELF Headers and Sections

# ELF Headers and Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf/mod.rs](src/elf/mod.rs)
- [src/elf/section_header.rs](src/elf/section_header.rs)
- [src/strtab.rs](src/strtab.rs)

</details>



This page documents ELF header parsing, section header structures, program header structures, section types and flags, and the various parsing methods (`parse_header`, `lazy_parse`, `parse`) available in goblin's ELF parser.

For information about symbol tables and string tables, see [ELF Symbols and String Tables](#4.2). For dynamic linking structures and relocations, see [ELF Dynamic Linking and Relocations](#4.3).

## Overview

The ELF parser provides three levels of parsing granularity: header-only parsing, lazy parsing (header with minimal setup), and full parsing (all structures). All parsing is architecture-agnostic, automatically handling both 32-bit and 64-bit ELF files through the unified `Elf` struct.

**Sources:** [src/elf/mod.rs:92-153](), [src/elf/mod.rs:224-465]()

## Parsing Methods

### Three-Level Parsing API

```mermaid
graph LR
    Input["Raw Bytes<br/>&[u8]"]
    
    subgraph "Level 1: Header Only"
        ParseHeader["Elf::parse_header()"]
        Header["Header struct<br/>e_entry, e_phoff<br/>e_shoff, e_machine"]
    end
    
    subgraph "Level 2: Lazy Parse"
        LazyParse["Elf::lazy_parse()"]
        LazyElf["Elf struct<br/>header + metadata<br/>empty collections"]
    end
    
    subgraph "Level 3: Full Parse"
        Parse["Elf::parse()"]
        FullElf["Elf struct<br/>all sections<br/>all symbols<br/>all relocations"]
    end
    
    Input --> ParseHeader
    ParseHeader --> Header
    
    Input --> Parse
    Parse --> FullElf
    
    Header --> LazyParse
    LazyParse --> LazyElf
    
    style ParseHeader fill:#e1f5ff
    style LazyParse fill:#fff3e0
    style Parse fill:#c8e6c9
```

**Sources:** [src/elf/mod.rs:224-226](), [src/elf/mod.rs:229-260](), [src/elf/mod.rs:263-465]()

### Elf::parse_header()

The `parse_header` method parses only the ELF header structure, returning a `Header` without any additional parsing. This is useful for quickly inspecting file type, architecture, or entry point without loading the entire binary.

```rust
pub fn parse_header(bytes: &'a [u8]) -> error::Result<Header>
```

The method reads the header starting at offset 0 using the `scroll` crate's `Pread` trait. The header contains essential metadata including:

| Field | Description | Type |
|-------|-------------|------|
| `e_entry` | Entry point address | `u64` |
| `e_phoff` | Program header table offset | `u64` |
| `e_phnum` | Number of program headers | `u16` |
| `e_shoff` | Section header table offset | `u64` |
| `e_shnum` | Number of section headers | `u16` |
| `e_shstrndx` | Section header string table index | `u16` |
| `e_type` | Object file type (ET_REL, ET_EXEC, ET_DYN) | `u16` |
| `e_machine` | Target architecture | `u16` |

**Sources:** [src/elf/mod.rs:224-226]()

### Elf::lazy_parse()

The `lazy_parse` method takes a parsed `Header` and constructs an `Elf` struct with empty collections. This creates the parsing context (`Ctx`) but defers actual structure parsing.

```rust
pub fn lazy_parse(header: Header) -> error::Result<Self>
```

The method calls `parse_misc` to extract:
- Architecture size (`is_64`): determined from `header.e_ident[EI_CLASS]`
- Endianness (`little_endian`): determined from `header.e_ident[EI_DATA]`
- Library type (`is_lib`): whether `e_type == ET_DYN`
- Parsing context (`ctx`): `Ctx::new(container, endianness)`

All collection fields are initialized to empty:
- `program_headers: vec![]`
- `section_headers: Default::default()`
- `dynsyms: Default::default()`
- `shdr_relocs: Default::default()`

**Sources:** [src/elf/mod.rs:229-260](), [src/elf/mod.rs:527-549]()

### Elf::parse()

The full `parse` method is the recommended entry point. It parses all structures including program headers, section headers, symbol tables, relocations, and dynamic linking information.

```rust
pub fn parse(bytes: &'a [u8]) -> error::Result<Self>
pub fn parse_with_opts(bytes: &'a [u8], opts: &ParseOptions) -> error::Result<Self>
```

**Sources:** [src/elf/mod.rs:263-465]()

## The Unified Elf Struct

### Structure Layout

The `Elf` struct provides a unified view of both 32-bit and 64-bit ELF binaries. All pointer-sized values are upcasted to 64-bit types for consistency.

```mermaid
graph TB
    ElfStruct["Elf&lt;'a&gt; struct"]
    
    subgraph "Header Information"
        Header["header: Header<br/>File metadata"]
        Metadata["is_64: bool<br/>is_lib: bool<br/>entry: u64<br/>little_endian: bool"]
    end
    
    subgraph "Program Structure"
        ProgHeaders["program_headers: ProgramHeaders<br/>Vec&lt;ProgramHeader&gt;"]
        Interpreter["interpreter: Option&lt;&str&gt;<br/>PT_INTERP path"]
    end
    
    subgraph "Section Structure"
        SectHeaders["section_headers: SectionHeaders<br/>Vec&lt;SectionHeader&gt;"]
        ShdrStrtab["shdr_strtab: Strtab&lt;'a&gt;<br/>Section name strings"]
    end
    
    subgraph "Symbol Tables"
        Syms["syms: Symtab&lt;'a&gt;<br/>Static symbols"]
        Strtab["strtab: Strtab&lt;'a&gt;<br/>Symbol strings"]
        Dynsyms["dynsyms: Symtab&lt;'a&gt;<br/>Dynamic symbols"]
        Dynstrtab["dynstrtab: Strtab&lt;'a&gt;<br/>Dynamic strings"]
    end
    
    subgraph "Dynamic Linking"
        Dynamic["dynamic: Option&lt;Dynamic&gt;<br/>DT_* entries"]
        Libraries["libraries: Vec&lt;&str&gt;<br/>DT_NEEDED"]
        Soname["soname: Option&lt;&str&gt;<br/>DT_SONAME"]
    end
    
    subgraph "Relocations"
        Dynrelas["dynrelas: RelocSection&lt;'a&gt;<br/>RELA relocations"]
        Dynrels["dynrels: RelocSection&lt;'a&gt;<br/>REL relocations"]
        Pltrelocs["pltrelocs: RelocSection&lt;'a&gt;<br/>PLT relocations"]
        ShdrRelocs["shdr_relocs: Vec&lt;(ShdrIdx, RelocSection)&gt;<br/>Section relocations"]
    end
    
    subgraph "Version Information"
        Versym["versym: Option&lt;VersymSection&gt;"]
        Verdef["verdef: Option&lt;VerdefSection&gt;"]
        Verneed["verneed: Option&lt;VerneedSection&gt;"]
    end
    
    ElfStruct --> Header
    ElfStruct --> Metadata
    ElfStruct --> ProgHeaders
    ElfStruct --> Interpreter
    ElfStruct --> SectHeaders
    ElfStruct --> ShdrStrtab
    ElfStruct --> Syms
    ElfStruct --> Strtab
    ElfStruct --> Dynsyms
    ElfStruct --> Dynstrtab
    ElfStruct --> Dynamic
    ElfStruct --> Libraries
    ElfStruct --> Soname
    ElfStruct --> Dynrelas
    ElfStruct --> Dynrels
    ElfStruct --> Pltrelocs
    ElfStruct --> ShdrRelocs
    ElfStruct --> Versym
    ElfStruct --> Verdef
    ElfStruct --> Verneed
```

**Sources:** [src/elf/mod.rs:92-153]()

## Program Headers

Program headers describe segments that are loaded into memory at runtime. They are primarily used by the kernel and dynamic linker, not by static linkers.

### Program Header Parsing

Program headers are parsed early in the `parse` method:

```rust
let program_headers = ProgramHeader::parse(
    bytes, 
    header.e_phoff as usize, 
    header.e_phnum as usize, 
    ctx
)?;
```

### Interpreter Extraction

The `PT_INTERP` program header is specially handled to extract the dynamic linker path:

```rust
for ph in &program_headers {
    if ph.p_type == program_header::PT_INTERP && ph.p_filesz != 0 {
        let count = (ph.p_filesz - 1) as usize;
        let offset = ph.p_offset as usize;
        interpreter = bytes.pread_with::<&str>(offset, ::scroll::ctx::StrCtx::Length(count)).ok();
    }
}
```

### Key Program Header Types

| Constant | Value | Description |
|----------|-------|-------------|
| `PT_LOAD` | 1 | Loadable segment |
| `PT_DYNAMIC` | 2 | Dynamic linking information |
| `PT_INTERP` | 3 | Interpreter path string |
| `PT_NOTE` | 4 | Auxiliary information |
| `PT_PHDR` | 6 | Program header table itself |
| `PT_TLS` | 7 | Thread-Local Storage template |
| `PT_GNU_STACK` | 0x6474e551 | Stack executability flags |
| `PT_GNU_RELRO` | 0x6474e552 | Read-only after relocation |

**Sources:** [src/elf/mod.rs:274-283]()

## Section Headers

Section headers describe sections used primarily for linking and debugging. Unlike program headers, section headers can be stripped from executables without affecting runtime behavior.

### Section Header Structure

The unified `SectionHeader` struct handles both 32-bit and 64-bit variants:

```mermaid
graph TB
    SectionHeader["SectionHeader struct"]
    
    Identification["sh_name: usize<br/>Index into shdr_strtab"]
    Type["sh_type: u32<br/>Section type (SHT_*)"]
    Flags["sh_flags: u64<br/>Section attributes"]
    
    Location["sh_addr: u64<br/>Virtual address<br/>sh_offset: u64<br/>File offset<br/>sh_size: u64<br/>Section size"]
    
    Links["sh_link: u32<br/>Related section index<br/>sh_info: u32<br/>Extra information"]
    
    Alignment["sh_addralign: u64<br/>Address alignment<br/>sh_entsize: u64<br/>Entry size (if table)"]
    
    SectionHeader --> Identification
    SectionHeader --> Type
    SectionHeader --> Flags
    SectionHeader --> Location
    SectionHeader --> Links
    SectionHeader --> Alignment
```

**Sources:** [src/elf/section_header.rs:384-407]()

### Section Header Parsing

Section headers are parsed with permissive error handling:

```rust
let section_headers = SectionHeader::parse(
    bytes, 
    header.e_shoff as usize, 
    header.e_shnum as usize, 
    ctx
).or_permissive_and_default(permissive, "Failed to parse section headers")?;
```

The parsing handles special cases:
- Zero offset means no section headers (not even the null section)
- Zero count means count is in `section_headers[0].sh_size`
- `SHN_XINDEX` (0xffff) means extended numbering

**Sources:** [src/elf/mod.rs:285-286](), [src/elf/section_header.rs:448-479]()

### Section Header String Table

The section header string table (`shdr_strtab`) provides names for sections. Its index is stored in `header.e_shstrndx`:

```rust
let strtab_idx = header.e_shstrndx as usize;
let shdr_strtab = get_strtab(&section_headers, strtab_idx)?;
```

The helper function `get_strtab` handles:
- `SHN_XINDEX` redirects to `section_headers[0].sh_link`
- Bounds checking with permissive fallback to empty `Strtab`
- Size validation via `shdr.check_size_with_opts()`

**Sources:** [src/elf/mod.rs:288-308]()

### Section Types

Section types are defined as `SHT_*` constants. The most common types:

```mermaid
graph LR
    subgraph "Code and Data"
        NULL["SHT_NULL (0)<br/>Inactive entry"]
        PROGBITS["SHT_PROGBITS (1)<br/>Program data"]
        NOBITS["SHT_NOBITS (8)<br/>Uninitialized data (BSS)"]
    end
    
    subgraph "Symbol Information"
        SYMTAB["SHT_SYMTAB (2)<br/>Static symbol table"]
        DYNSYM["SHT_DYNSYM (11)<br/>Dynamic symbol table"]
        STRTAB["SHT_STRTAB (3)<br/>String table"]
    end
    
    subgraph "Relocation"
        REL["SHT_REL (9)<br/>Relocations without addend"]
        RELA["SHT_RELA (4)<br/>Relocations with addend"]
    end
    
    subgraph "Dynamic Linking"
        DYNAMIC["SHT_DYNAMIC (6)<br/>Dynamic linking information"]
        HASH["SHT_HASH (5)<br/>Symbol hash table"]
        GNU_HASH["SHT_GNU_HASH (0x6ffffff6)<br/>GNU hash table"]
    end
    
    subgraph "Version Information"
        GNU_VERSYM["SHT_GNU_VERSYM (0x6fffffff)<br/>Version symbol table"]
        GNU_VERDEF["SHT_GNU_VERDEF (0x6ffffffd)<br/>Version definitions"]
        GNU_VERNEED["SHT_GNU_VERNEED (0x6ffffffe)<br/>Version requirements"]
    end
    
    subgraph "Other"
        NOTE["SHT_NOTE (7)<br/>Auxiliary notes"]
        GROUP["SHT_GROUP (17)<br/>Section group"]
        INIT_ARRAY["SHT_INIT_ARRAY (14)<br/>Constructor array"]
        FINI_ARRAY["SHT_FINI_ARRAY (15)<br/>Destructor array"]
    end
```

**Sources:** [src/elf/section_header.rs:88-157]()

### Section Flags

Section flags (`SHF_*` constants) describe section attributes:

| Flag | Bit Value | Description |
|------|-----------|-------------|
| `SHF_WRITE` | 0x1 | Section is writable |
| `SHF_ALLOC` | 0x2 | Section occupies memory during execution |
| `SHF_EXECINSTR` | 0x4 | Section contains executable instructions |
| `SHF_MERGE` | 0x10 | Section data may be merged to eliminate duplication |
| `SHF_STRINGS` | 0x20 | Section contains null-terminated strings |
| `SHF_INFO_LINK` | 0x40 | `sh_info` contains section header table index |
| `SHF_LINK_ORDER` | 0x80 | Special ordering requirements |
| `SHF_OS_NONCONFORMING` | 0x100 | Non-standard OS-specific handling required |
| `SHF_GROUP` | 0x200 | Section is member of a section group |
| `SHF_TLS` | 0x400 | Section contains thread-local storage |
| `SHF_COMPRESSED` | 0x800 | Section data is compressed |
| `SHF_ORDERED` | 0x40000000 | Special ordering (Solaris) |
| `SHF_EXCLUDE` | 0x80000000 | Excluded unless referenced (Solaris) |

The `SectionHeader` provides convenience methods:
- `is_alloc()`: checks `SHF_ALLOC` flag
- `is_executable()`: checks `SHF_ALLOC | SHF_EXECINSTR`
- `is_writable()`: checks `SHF_ALLOC | SHF_WRITE`

**Sources:** [src/elf/section_header.rs:159-206](), [src/elf/section_header.rs:504-515]()

## Section Header Parsing Flow

```mermaid
flowchart TD
    Start["Elf::parse() entry"]
    Header["Parse Header<br/>e_shoff, e_shnum, e_shstrndx"]
    
    ParseSections["SectionHeader::parse()<br/>offset=e_shoff, count=e_shnum"]
    
    CheckEmpty{"offset == 0?"}
    ReturnEmpty["Return Vec::new()"]
    
    ParseNullSection["Parse null section header<br/>(first entry)"]
    
    CheckCount{"count == 0?"}
    UseShSize["count = null_section.sh_size"]
    UseHeader["count = e_shnum"]
    
    SanityCheck{"count > bytes.len() /<br/>SIZEOF_SHDR?"}
    Error["Return BufferTooShort error"]
    
    LoopParse["Loop: parse each<br/>SectionHeader via scroll"]
    
    GetStrtab["get_strtab(e_shstrndx)<br/>Parse section name string table"]
    
    HandleXIndex{"strtab_idx ==<br/>SHN_XINDEX?"}
    RedirectXIndex["strtab_idx = section_headers[0].sh_link"]
    
    CheckBounds{"strtab_idx >=<br/>section_headers.len()?"}
    DefaultStrtab["Return Strtab::default()"]
    
    ValidateSize["shdr.check_size_with_opts()<br/>Validate offset + size"]
    
    ParseStrtab["Strtab::parse_with_opts()<br/>Parse string table bytes"]
    
    Complete["Section headers + shdr_strtab ready"]
    
    Start --> Header
    Header --> ParseSections
    ParseSections --> CheckEmpty
    CheckEmpty -->|Yes| ReturnEmpty
    CheckEmpty -->|No| ParseNullSection
    ParseNullSection --> CheckCount
    CheckCount -->|Yes| UseShSize
    CheckCount -->|No| UseHeader
    UseShSize --> SanityCheck
    UseHeader --> SanityCheck
    SanityCheck -->|Fail| Error
    SanityCheck -->|Pass| LoopParse
    LoopParse --> GetStrtab
    GetStrtab --> HandleXIndex
    HandleXIndex -->|Yes| RedirectXIndex
    HandleXIndex -->|No| CheckBounds
    RedirectXIndex --> CheckBounds
    CheckBounds -->|Yes| DefaultStrtab
    CheckBounds -->|No| ValidateSize
    ValidateSize --> ParseStrtab
    ParseStrtab --> Complete
    
    style ParseSections fill:#e1f5ff
    style GetStrtab fill:#fff3e0
    style Complete fill:#c8e6c9
```

**Sources:** [src/elf/mod.rs:285-308](), [src/elf/section_header.rs:448-479]()

## Section Size Validation

The `SectionHeader` provides size validation methods to detect malformed binaries:

### check_size() and check_size_with_opts()

```rust
pub fn check_size(&self, size: usize) -> error::Result<()>
pub(crate) fn check_size_with_opts(&self, size: usize, permissive: bool) -> error::Result<()>
```

These methods validate:
1. Sections with type `SHT_NOBITS` or size 0 are always valid (no file data)
2. `sh_offset + sh_size` doesn't overflow or exceed file size
3. `sh_addr + sh_size` doesn't overflow in virtual memory

Permissive mode logs warnings and continues; strict mode returns errors.

**Sources:** [src/elf/section_header.rs:480-503]()

### Section Range Methods

```rust
pub fn file_range(&self) -> Option<Range<usize>>
pub fn vm_range(&self) -> Range<usize>
```

- `file_range()`: returns `None` for `SHT_NOBITS` sections (no file data), otherwise returns `sh_offset..sh_offset+sh_size`
- `vm_range()`: always returns `sh_addr..sh_addr+sh_size` for virtual memory range

**Sources:** [src/elf/section_header.rs:430-444]()

## Special Section Indexes

ELF defines special section header table indexes with semantic meaning:

| Constant | Value | Meaning |
|----------|-------|---------|
| `SHN_UNDEF` | 0 | Undefined section |
| `SHN_LORESERVE` | 0xff00 | Start of reserved indices |
| `SHN_LOPROC` | 0xff00 | Start of processor-specific |
| `SHN_HIPROC` | 0xff1f | End of processor-specific |
| `SHN_LOOS` | 0xff20 | Start of OS-specific |
| `SHN_HIOS` | 0xff3f | End of OS-specific |
| `SHN_ABS` | 0xfff1 | Absolute values (not relocated) |
| `SHN_COMMON` | 0xfff2 | Common symbols (e.g., uninitialized C globals) |
| `SHN_XINDEX` | 0xffff | Escape value for extended section index |
| `SHN_HIRESERVE` | 0xffff | End of reserved indices |

**Sources:** [src/elf/section_header.rs:61-84]()

## Architecture-Specific Types

The section header implementation uses macros to generate both 32-bit and 64-bit variants:

### 32-bit Section Header

Located in `section_header32` module:
- Type: `u32` for address/offset/size fields
- Size: `SIZEOF_SHDR = 40` bytes
- Derives: `Pread`, `Pwrite`, `SizeWith` (with `alloc` feature)
- Safety: Implements `plain::Plain` for zero-copy parsing

### 64-bit Section Header

Located in `section_header64` module:
- Type: `u64` for address/offset/size fields
- Size: `SIZEOF_SHDR = 64` bytes
- Derives: `Pread`, `Pwrite`, `SizeWith` (with `alloc` feature)
- Safety: Implements `plain::Plain` for zero-copy parsing

Both convert to/from the unified `SectionHeader` type via `From` trait implementations.

**Sources:** [src/elf/section_header.rs:1-366]()

## String Table Integration

Section headers rely heavily on string tables for name resolution. The `Strtab` type provides two modes:

### Preparsed Mode (Recommended)

```rust
Strtab::parse(bytes, offset, len, delim) // Validates UTF-8, indexes strings
strtab.get_at(offset) // O(log n) binary search lookup
```

The preparsed mode:
- Validates all strings as UTF-8 during parsing
- Builds an index of `(offset, &str)` pairs
- Enables efficient `get_at()` lookups via binary search
- Supports substring lookups within strings

### Unparsed Mode (no_std/Performance)

```rust
Strtab::from_slice_unparsed(bytes, offset, len, delim) // No validation
strtab.get_unsafe(offset) // Direct byte slice, panics on invalid UTF-8
```

The unparsed mode:
- Defers validation until access time
- No heap allocation for index
- Suitable for `no_std` environments
- May panic on malformed strings

**Sources:** [src/strtab.rs:42-91](), [src/strtab.rs:221-235]()

## Usage Examples

### Parsing Just the Header

```rust
let header = Elf::parse_header(bytes)?;
println!("Entry point: 0x{:x}", header.e_entry);
println!("Architecture: {}-bit", if header.e_ident[EI_CLASS] == ELFCLASS64 { 64 } else { 32 });
```

### Iterating Section Headers

```rust
let elf = Elf::parse(bytes)?;
for section in &elf.section_headers {
    if let Some(name) = elf.shdr_strtab.get_at(section.sh_name) {
        println!("Section '{}' type={} flags=0x{:x} size={}",
                 name,
                 sht_to_str(section.sh_type),
                 section.sh_flags,
                 section.sh_size);
    }
}
```

### Finding Specific Sections

```rust
let text_section = elf.section_headers.iter()
    .find(|sh| elf.shdr_strtab.get_at(sh.sh_name) == Some(".text"));

if let Some(text) = text_section {
    if text.is_executable() {
        println!("Code section at offset 0x{:x}", text.sh_offset);
    }
}
```

### Checking Section Properties

```rust
for section in &elf.section_headers {
    if section.is_alloc() && section.is_writable() {
        println!("Writable data section at 0x{:x}", section.sh_addr);
    }
}
```

**Sources:** [src/elf/mod.rs:6-25]()

---

# Page: ELF Symbols and String Tables

# ELF Symbols and String Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf/program_header.rs](src/elf/program_header.rs)
- [src/elf/section_header.rs](src/elf/section_header.rs)
- [src/elf/sym.rs](src/elf/sym.rs)
- [src/strtab.rs](src/strtab.rs)

</details>



## Purpose and Scope

This page documents the parsing and representation of ELF symbol tables and string tables in goblin. Symbol tables contain metadata about functions, variables, and other program entities, while string tables provide the actual text names for these symbols. Together, they enable dynamic linking, debugging, and binary analysis.

For information about ELF headers and section discovery, see [ELF Headers and Sections](#4.1). For dynamic linking features that utilize symbols (relocations, GNU hash, versioning), see [ELF Dynamic Linking and Relocations](#4.3).

---

## Symbol Tables in ELF Binaries

ELF binaries can contain two primary symbol tables:

| Symbol Table | Section Type | Purpose | Strippability |
|--------------|--------------|---------|---------------|
| `.symtab` | `SHT_SYMTAB` (2) | Static symbol table with all symbols including local ones | Can be stripped without affecting execution |
| `.dynsym` | `SHT_DYNSYM` (11) | Dynamic symbol table with only globally visible symbols | Required for dynamic linking |

Each symbol table is paired with a corresponding string table (`.strtab` or `.dynstr`) that stores the actual symbol names. The symbol table contains offsets into this string table rather than storing names inline.

**Symbol Table Location and Structure**

```mermaid
graph TB
    ElfBinary["ELF Binary"]
    SectionHeaders["Section Headers"]
    
    SymtabSection["Section Header<br/>(sh_type=SHT_SYMTAB)"]
    DynsymSection["Section Header<br/>(sh_type=SHT_DYNSYM)"]
    
    SymtabData["Symbol Table Data<br/>(array of Sym entries)"]
    DynsymData["Dynamic Symbol Table<br/>(array of Sym entries)"]
    
    StrtabSection["Section Header<br/>(sh_type=SHT_STRTAB)"]
    DynstrSection["Section Header<br/>(sh_type=SHT_STRTAB)"]
    
    StrtabData["String Table<br/>null-delimited strings"]
    DynstrData["Dynamic String Table<br/>null-delimited strings"]
    
    ElfBinary --> SectionHeaders
    SectionHeaders --> SymtabSection
    SectionHeaders --> DynsymSection
    SectionHeaders --> StrtabSection
    SectionHeaders --> DynstrSection
    
    SymtabSection -->|"sh_offset, sh_size"| SymtabData
    DynsymSection -->|"sh_offset, sh_size"| DynsymData
    SymtabSection -.->|"sh_link points to<br/>string table section"| StrtabSection
    DynsymSection -.->|"sh_link"| DynstrSection
    
    StrtabSection -->|"sh_offset, sh_size"| StrtabData
    DynstrSection -->|"sh_offset, sh_size"| DynstrData
    
    SymtabData -->|"st_name offset"| StrtabData
    DynsymData -->|"st_name offset"| DynstrData
```

Sources: [src/elf/section_header.rs:88-111](), [src/elf/sym.rs:1-329]()

---

## Symbol Structure and Architecture Variants

Goblin defines three symbol representations to handle both 32-bit and 64-bit ELF files:

**Architecture-Specific Symbol Structures**

| Structure | Module | Size | Field Layout |
|-----------|--------|------|--------------|
| `sym32::Sym` | [src/elf/sym.rs:270-298]() | 16 bytes | `st_name, st_value, st_size, st_info, st_other, st_shndx` |
| `sym64::Sym` | [src/elf/sym.rs:300-328]() | 24 bytes | `st_name, st_info, st_other, st_shndx, st_value, st_size` |
| `Sym` (unified) | [src/elf/sym.rs:340-428]() | N/A | Uses `usize` and `u64` for architecture independence |

Note that 32-bit and 64-bit symbol structures have different field orderings in the binary format. The unified `Sym` type provides a consistent interface across both architectures.

**Symbol Type Hierarchy**

```mermaid
graph TB
    Bytes["Raw Binary Bytes"]
    
    subgraph "Architecture-Specific Types"
        Sym32["sym32::Sym<br/>#[repr(C)]<br/>16 bytes"]
        Sym64["sym64::Sym<br/>#[repr(C)]<br/>24 bytes"]
    end
    
    UnifiedSym["Sym (unified)<br/>st_name: usize<br/>st_value: u64<br/>st_size: u64"]
    
    Bytes -->|"Pread with Container::Little"| Sym32
    Bytes -->|"Pread with Container::Big"| Sym64
    
    Sym32 -->|"From trait"| UnifiedSym
    Sym64 -->|"From trait"| UnifiedSym
    
    UnifiedSym -->|"Into trait"| Sym32
    UnifiedSym -->|"Into trait"| Sym64
```

The architecture-specific types use `#[repr(C)]` and implement `plain::Plain` to enable zero-copy parsing directly from binary data. The conversion to/from the unified type is implemented via standard `From`/`Into` traits.

Sources: [src/elf/sym.rs:153-265](), [src/elf/sym.rs:330-439]()

---

## Symbol Fields and Semantics

Each symbol contains six primary fields:

```mermaid
graph LR
    Sym["Sym Structure"]
    
    st_name["st_name: usize<br/>Offset into string table"]
    st_info["st_info: u8<br/>Type (4 bits) + Bind (4 bits)"]
    st_other["st_other: u8<br/>Visibility (3 bits)"]
    st_shndx["st_shndx: usize<br/>Section index or special value"]
    st_value["st_value: u64<br/>Symbol value/address"]
    st_size["st_size: u64<br/>Symbol size in bytes"]
    
    Sym --> st_name
    Sym --> st_info
    Sym --> st_other
    Sym --> st_shndx
    Sym --> st_value
    Sym --> st_size
    
    st_info --> Type["st_type()<br/>STT_FUNC, STT_OBJECT, etc."]
    st_info --> Bind["st_bind()<br/>STB_GLOBAL, STB_LOCAL, etc."]
    st_other --> Vis["st_visibility()<br/>STV_DEFAULT, STV_HIDDEN, etc."]
```

| Field | Type | Purpose |
|-------|------|---------|
| `st_name` | `usize` | Byte offset into the associated string table containing the symbol's name |
| `st_info` | `u8` | Packed field containing symbol type (lower 4 bits) and binding (upper 4 bits) |
| `st_other` | `u8` | Packed field containing visibility (lower 3 bits) |
| `st_shndx` | `usize` | Section header index where the symbol is defined, or special value (e.g., `SHN_UNDEF=0` for undefined symbols) |
| `st_value` | `u64` | Symbol value, typically a virtual address for functions/variables or zero for imports |
| `st_size` | `u64` | Size of the symbol in bytes (e.g., function size, object size) |

Sources: [src/elf/sym.rs:340-349]()

---

## Symbol Types

The symbol type identifies what kind of entity the symbol represents. Types are encoded in the lower 4 bits of `st_info` and extracted using `st_type()`:

**Standard Symbol Types**

| Constant | Value | Meaning | Usage |
|----------|-------|---------|-------|
| `STT_NOTYPE` | 0 | Unspecified type | Default for undefined symbols |
| `STT_OBJECT` | 1 | Data object | Variables, constants, data structures |
| `STT_FUNC` | 2 | Function | Executable code |
| `STT_SECTION` | 3 | Section | Associated with a section (used in relocations) |
| `STT_FILE` | 4 | Source file name | Debug information |
| `STT_COMMON` | 5 | Common data object | Uninitialized global variables |
| `STT_TLS` | 6 | Thread-local storage | Per-thread variables |
| `STT_GNU_IFUNC` | 10 | Indirect function | GNU extension for runtime function selection |

**Type Extraction and Utility Functions**

```mermaid
graph LR
    st_info["st_info byte<br/>0xXY"]
    
    UpperNibble["Upper 4 bits (X)<br/>st_bind()"]
    LowerNibble["Lower 4 bits (Y)<br/>st_type()"]
    
    st_info --> UpperNibble
    st_info --> LowerNibble
    
    LowerNibble --> type_to_str["type_to_str(typ)<br/>Returns &'static str"]
    
    Sym --> is_function["is_function()<br/>Returns bool"]
    is_function -.-> Check["st_type() == STT_FUNC"]
```

The helper functions are defined at:
- `st_type()`: [src/elf/sym.rs:82-85]()
- `type_to_str()`: [src/elf/sym.rs:121-136]()
- `Sym::is_function()`: [src/elf/sym.rs:362-366]()

Sources: [src/elf/sym.rs:21-47](), [src/elf/sym.rs:71-93](), [src/elf/sym.rs:102-136]()

---

## Symbol Bindings

The symbol binding determines the symbol's scope and linkage behavior. Bindings are encoded in the upper 4 bits of `st_info` and extracted using `st_bind()`:

**Standard Symbol Bindings**

| Constant | Value | Scope | Meaning |
|----------|-------|-------|---------|
| `STB_LOCAL` | 0 | File | Symbol is local to the object file, not visible to linker |
| `STB_GLOBAL` | 1 | Global | Symbol is globally visible, can be referenced from other files |
| `STB_WEAK` | 2 | Global | Weak symbol, can be overridden by global symbol with same name |
| `STB_GNU_UNIQUE` | 10 | Global | GNU extension: one instance per process |

**Import Detection Logic**

```mermaid
graph TD
    Symbol["Symbol Entry"]
    
    CheckBind["Check st_bind()"]
    CheckValue["Check st_value"]
    
    Symbol --> CheckBind
    
    CheckBind -->|"STB_GLOBAL or<br/>STB_WEAK"| CheckValue
    CheckBind -->|"Other"| NotImport["Not an Import"]
    
    CheckValue -->|"st_value == 0"| IsImport["Import<br/>(undefined symbol)"]
    CheckValue -->|"st_value != 0"| NotImport
```

The `is_import()` method identifies undefined symbols that will be resolved by the dynamic linker:

```
Sym::is_import() returns true when:
  - (st_bind() == STB_GLOBAL OR st_bind() == STB_WEAK) AND
  - st_value == 0
```

This is implemented at [src/elf/sym.rs:356-361]() for the unified `Sym` type, and [src/elf/sym.rs:96-100]() as a standalone function.

Sources: [src/elf/sym.rs:1-19](), [src/elf/sym.rs:71-77](), [src/elf/sym.rs:109-119](), [src/elf/sym.rs:356-361]()

---

## Symbol Visibility

Symbol visibility controls how the symbol is exposed during dynamic linking. Visibility is encoded in the lower 3 bits of `st_other` and extracted using `st_visibility()`:

**Visibility Attributes**

| Constant | Value | Meaning |
|----------|-------|---------|
| `STV_DEFAULT` | 0 | Default visibility; binding determines scope |
| `STV_INTERNAL` | 1 | Reserved for processor-specific use |
| `STV_HIDDEN` | 2 | Not visible to other components; effectively local when linked into executable |
| `STV_PROTECTED` | 3 | Visible but cannot be preempted; references within component must resolve locally |
| `STV_EXPORTED` | 4 | Cannot be demoted or eliminated |
| `STV_SINGLETON` | 5 | Single instance per process |
| `STV_ELIMINATE` | 6 | Extended hidden; not written to dynamic symbol table |

**Visibility Extraction**

```mermaid
graph LR
    st_other["st_other byte<br/>0xAB"]
    
    Lower3Bits["Lower 3 bits<br/>st_visibility()"]
    
    st_other --> Lower3Bits
    Lower3Bits --> visibility_to_str["visibility_to_str(vis)<br/>Returns &'static str"]
```

The extraction function masks the lower 3 bits: [src/elf/sym.rs:90-93]()

The string conversion function: [src/elf/sym.rs:138-151]()

Sources: [src/elf/sym.rs:49-69](), [src/elf/sym.rs:87-93](), [src/elf/sym.rs:138-151]()

---

## String Tables (Strtab)

String tables store null-terminated strings at byte offsets. They are used throughout ELF binaries for symbol names, section names, and other textual data.

**String Table Structure**

```mermaid
graph TB
    Bytes["Raw Byte Array<br/>offset: 0 ... N"]
    
    subgraph "String Table Layout"
        Null0["offset 0: null byte"]
        String1["offset 1: 'p','r','i','n','t','f',0"]
        String2["offset 8: 'm','a','l','l','o','c',0"]
        String3["offset 15: 'm','a','i','n',0"]
    end
    
    Bytes --> Null0
    Bytes --> String1
    Bytes --> String2
    Bytes --> String3
    
    Lookup["get_at(offset)<br/>Binary search or<br/>direct offset lookup"]
    
    String1 --> Lookup
    String2 --> Lookup
    String3 --> Lookup
```

**Strtab Parsing Modes**

The `Strtab` type supports two operating modes:

| Mode | Feature Requirements | Memory | Access Pattern | Use Case |
|------|---------------------|---------|----------------|----------|
| **Unparsed** | None (no_std) | Minimal | O(n) string scan from offset | Embedded systems, kernel use |
| **Preparsed** | `alloc` | Vector of `(offset, &str)` | O(log n) binary search | General-purpose parsing |

**Strtab Type Definition**

```mermaid
graph TB
    Strtab["Strtab&lt;'a&gt;"]
    
    Delim["delim: StrCtx<br/>Delimiter byte (usually 0)"]
    Bytes["bytes: &'a [u8]<br/>Backing string data"]
    Strings["strings: Vec&lt;(usize, &'a str)&gt;<br/>(only with alloc feature)"]
    
    Strtab --> Delim
    Strtab --> Bytes
    Strtab --> Strings
    
    Strings -.->|"Preparsed mode"| BinarySearch["Binary search on offset"]
    Bytes -.->|"Unparsed mode"| DirectScan["Direct scan from offset"]
```

**Key Methods**

| Method | Feature | Purpose |
|--------|---------|---------|
| `new(bytes, delim)` | Any | Creates unparsed strtab (lazy lookup) |
| `parse(bytes, offset, len, delim)` | `alloc` | Creates preparsed strtab with validation |
| `get_at(offset)` | `alloc` | Returns `Option<&str>` via binary search |
| `get_unsafe(offset)` | Any | Returns `Option<&str>` via direct scan, panics on invalid UTF-8 |
| `to_vec()` | `alloc` | Converts to `Vec<&str>` of all strings |

Sources: [src/strtab.rs:14-277]()

**Strtab Parsing with Error Handling**

The `parse()` method performs several validation checks:

1. **Offset bounds checking**: Validates that `offset` is within the file [src/strtab.rs:109-134]()
2. **Size overflow checking**: Ensures `offset + len` doesn't overflow [src/strtab.rs:106-156]()
3. **UTF-8 validation**: Each string is validated during parsing [src/strtab.rs:160-171]()
4. **Permissive mode**: Can truncate or skip invalid data if permissive parsing is enabled

The preparsed mode builds an index during construction:

```
while i < bytes.len():
    string = parse string at offset i
    strings.push((i, string))
    i += string.len() + 1
```

This enables O(log n) lookups via binary search in `get_at()` [src/strtab.rs:221-235]().

Sources: [src/strtab.rs:79-172](), [src/strtab.rs:217-235]()

---

## Symbol Table Lazy Parsing (Symtab)

The `Symtab` type provides lazy, zero-copy iteration over symbol table entries without loading all symbols into memory at once.

**Symtab Structure**

```mermaid
graph TB
    Symtab["Symtab&lt;'a&gt;"]
    
    Fields["bytes: &'a [u8]<br/>count: usize<br/>ctx: Ctx<br/>start: usize<br/>end: usize"]
    
    Symtab --> Fields
    
    Parse["Symtab::parse(bytes, offset, count, ctx)"]
    
    Parse --> Validate1["Validate offset in bounds"]
    Validate1 --> Validate2["Check count doesn't overflow"]
    Validate2 --> Validate3["Ensure requested_size fits in file"]
    Validate3 --> Create["Create Symtab<br/>(doesn't parse symbols yet)"]
    
    Create --> Iter["iter() / into_iter()"]
    Iter --> SymIterator["SymIterator<br/>Lazy symbol parsing"]
```

**Symtab Lifecycle**

| Phase | Method | Action |
|-------|--------|--------|
| Construction | `Symtab::parse()` | Validates bounds, stores slice reference, no symbol parsing |
| Access | `get(index)` | Parses single symbol at index on-demand |
| Iteration | `iter()` / `into_iter()` | Returns iterator that parses symbols lazily |
| Conversion | `to_vec()` | Forces parsing of all symbols into a `Vec<Sym>` |

**Parsing and Validation**

The `parse()` method at [src/elf/sym.rs:518-590]() performs comprehensive validation:

1. **Offset validation**: Checks if `offset >= bytes.len()` [src/elf/sym.rs:526-534]()
2. **Count validation**: Ensures count doesn't exceed `usize::MAX` [src/elf/sym.rs:537-548]()
3. **Size calculation**: Computes `requested_size = count * Sym::size_with(ctx)` with overflow checking [src/elf/sym.rs:550-554]()
4. **Truncation handling**: If requested size exceeds available bytes, truncates in permissive mode [src/elf/sym.rs:556-574]()
5. **Slice extraction**: Uses `pread_with()` to extract the byte slice [src/elf/sym.rs:576-590]()

**Symbol Access Methods**

```mermaid
graph LR
    Symtab["Symtab"]
    
    Get["get(index)<br/>Parse single symbol"]
    Iter["iter()<br/>Returns SymIterator"]
    ToVec["to_vec()<br/>Collect all symbols"]
    
    Symtab --> Get
    Symtab --> Iter
    Symtab --> ToVec
    
    Get --> CheckBounds["if index >= count:<br/>return None"]
    CheckBounds --> Parse["pread_with(offset, ctx)"]
    
    Iter --> CreateIter["SymIterator::new"]
    ToVec --> Collect["iter().collect()"]
```

The `get()` method at [src/elf/sym.rs:593-600]() provides indexed access:
```
pub fn get(&self, index: usize) -> Option<Sym> {
    if index >= self.count {
        None
    } else {
        Some(self.bytes.pread_with(index * Sym::size_with(&self.ctx), self.ctx).unwrap())
    }
}
```

**SymIterator: Lazy Symbol Iteration**

The `SymIterator` type [src/elf/sym.rs:654-683]() implements efficient sequential access:

```mermaid
graph TB
    SymIterator["SymIterator&lt;'a&gt;"]
    
    State["bytes: &'a [u8]<br/>offset: usize (current position)<br/>index: usize (current symbol)<br/>count: usize (total symbols)<br/>ctx: Ctx"]
    
    SymIterator --> State
    
    Next["next() -> Option&lt;Sym&gt;"]
    Next --> Check["if index >= count"]
    Check -->|"True"| ReturnNone["return None"]
    Check -->|"False"| ParseSym["gread_with(&mut offset, ctx)"]
    ParseSym --> IncrIndex["index += 1"]
    IncrIndex --> ReturnSym["return Some(sym)"]
```

The iterator maintains a mutable offset that advances as symbols are parsed, enabling zero-copy sequential access. It implements `ExactSizeIterator` [src/elf/sym.rs:677-682](), allowing `len()` to return the number of remaining symbols.

Sources: [src/elf/sym.rs:493-683]()

---

## Integration: Resolving Symbol Names

Symbol names are stored separately from symbol data. The resolution process involves:

**Symbol Name Resolution Workflow**

```mermaid
graph TB
    Sym["Sym<br/>st_name = 42"]
    
    SectionHeaders["Section Headers"]
    SymtabHeader["Symbol Table Header<br/>sh_link = 5"]
    StrtabHeader["String Table Header<br/>(index 5)<br/>sh_offset, sh_size"]
    
    Strtab["Strtab<br/>(parsed from bytes)"]
    
    GetName["strtab.get_at(42)"]
    Result["Some('malloc')"]
    
    Sym -->|"Need to resolve<br/>st_name offset"| SectionHeaders
    SectionHeaders --> SymtabHeader
    SymtabHeader -.->|"sh_link identifies<br/>string table"| StrtabHeader
    StrtabHeader --> Strtab
    Sym --> GetName
    Strtab --> GetName
    GetName --> Result
```

**Typical Usage Pattern**

```
1. Parse section headers to locate symbol table and string table sections
2. For symbol table section: sh_link field points to its string table section
3. Parse Strtab from string table section's bytes
4. Parse Symtab from symbol table section's bytes
5. Iterate symbols: for each symbol in symtab:
     name = strtab.get_at(symbol.st_name)
```

**Section Header Link Field**

The `sh_link` field in symbol table section headers serves different purposes based on section type:

| Section Type | `sh_link` Points To |
|--------------|---------------------|
| `SHT_SYMTAB` / `SHT_DYNSYM` | String table section index for symbol names |
| `SHT_HASH` / `SHT_GNU_HASH` | Symbol table section index that the hash applies to |
| `SHT_DYNAMIC` | String table section index for dynamic entries |
| `SHT_REL` / `SHT_RELA` | Symbol table section index for relocation symbols |

Sources: [src/elf/section_header.rs:16-36](), [src/elf/sym.rs:493-636](), [src/strtab.rs:217-235]()

**Example: Complete Symbol Name Lookup**

```mermaid
sequenceDiagram
    participant Client
    participant SectionHeaders
    participant Symtab
    participant Strtab
    
    Client->>SectionHeaders: Find SHT_DYNSYM section
    SectionHeaders-->>Client: Section at index 3, sh_link=4
    
    Client->>Symtab: Parse from section 3 data
    Symtab-->>Client: Symtab instance
    
    Client->>Strtab: Parse from section 4 data
    Strtab-->>Client: Strtab instance
    
    Client->>Symtab: iter().next()
    Symtab-->>Client: Sym { st_name: 15, ... }
    
    Client->>Strtab: get_at(15)
    Strtab-->>Client: Some("printf")
```

The ELF parser in goblin typically constructs these relationships during the `Elf::parse()` method, storing both the symbol tables and string tables in the `Elf` struct for convenient access.

Sources: [src/elf/section_header.rs:386-407](), [src/elf/sym.rs:516-636](), [src/strtab.rs:78-172]()

---

## Practical Considerations

**Performance Characteristics**

| Operation | Symtab | Strtab (preparsed) | Strtab (unparsed) |
|-----------|--------|-------------------|------------------|
| Parse/construct | O(1) slice validation | O(n) full string scan | O(1) no parsing |
| Random access | O(1) indexed lookup | O(log n) binary search | O(n) scan from offset |
| Sequential access | O(n) via iterator | O(1) if already parsed | O(n) scan each string |
| Memory overhead | ~40 bytes + slice | ~24 bytes per string | ~40 bytes total |

**Error Handling**

Both `Symtab::parse()` and `Strtab::parse()` support permissive mode for handling malformed binaries:

| Error Condition | Strict Mode | Permissive Mode |
|----------------|-------------|-----------------|
| Offset out of bounds | Return `Error::Malformed` | Log warning, return empty table |
| Size overflow | Return error | Truncate to available bytes |
| Invalid UTF-8 in string table | Return `Error::Scroll` | Replace with default ("") |
| Count exceeds file size | Return `Error::BufferTooShort` | Adjust count to fit available data |

The permissive mode uses the `or_permissive_and_value()` and `or_permissive_and_then()` helper methods to conditionally recover from errors based on the `ParseOptions` configuration.

Sources: [src/elf/sym.rs:523-590](), [src/strtab.rs:99-172]()

**Common Patterns**

1. **Import enumeration**: Iterate symbols and filter by `sym.is_import()` to find external dependencies
2. **Export enumeration**: Iterate dynamic symbols with `st_bind() == STB_GLOBAL` and `st_value != 0`
3. **Function listing**: Filter symbols where `sym.is_function()` returns true
4. **Name resolution**: Use `strtab.get_at(sym.st_name)` for each symbol needing a name

Sources: [src/elf/sym.rs:356-366](), [src/strtab.rs:221-235]()

---

# Page: ELF Dynamic Linking and Relocations

# ELF Dynamic Linking and Relocations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf/dynamic.rs](src/elf/dynamic.rs)
- [src/elf/gnu_hash.rs](src/elf/gnu_hash.rs)
- [src/elf/mod.rs](src/elf/mod.rs)
- [src/elf/reloc.rs](src/elf/reloc.rs)

</details>



This document covers the ELF dynamic linking and relocation system implementation in goblin. It focuses on parsing dynamic sections, handling relocations, managing string tables for dynamic symbols, and implementing symbol resolution mechanisms. For general ELF structure parsing, see [ELF Headers and Structure](#4.1). For symbol table parsing outside of dynamic linking, see [ELF Symbols and Program Headers](#4.2).

## Dynamic Section Parsing

The dynamic section contains an array of `Dyn` entries that provide runtime linking information. The `Dynamic::parse()` method locates the `PT_DYNAMIC` program header, parses the dynamic entries array, and builds a `DynamicInfo` structure that translates virtual addresses to file offsets.

```mermaid
flowchart TD
    PT_DYNAMIC["PT_DYNAMIC Program Header"] --> DynamicParse["Dynamic::parse()"]
    DynamicParse --> DynArray["dyns: Vec<Dyn>"]
    DynArray --> DynamicInfoBuild["DynamicInfo::update()"]
    ProgramHeaders["program_headers"] --> VMTranslate["vm_to_offset()"]
    
    DynamicInfoBuild --> VMTranslate
    VMTranslate --> DynamicInfo["DynamicInfo"]
    
    DynamicInfo --> STRTAB["strtab: usize"]
    DynamicInfo --> SYMTAB["symtab: usize"]
    DynamicInfo --> REL["rel: usize, relsz: usize"]
    DynamicInfo --> RELA["rela: usize, relasz: usize"]
    DynamicInfo --> NEEDED["needed_count: usize"]
    DynamicInfo --> HASH["gnu_hash: Option<u64>"]
    DynamicInfo --> JMPREL["jmprel: usize, pltrelsz: usize"]
```

**Dynamic Section to DynamicInfo Processing**

Sources: [src/elf/dynamic.rs:409-447](), [src/elf/dynamic.rs:634-684](), [src/elf/dynamic.rs:582-593]()

The `Dynamic` structure (defined at [src/elf/dynamic.rs:402-406]()) contains both raw dynamic entries (`dyns: Vec<Dyn>`) and a processed `DynamicInfo` that stores file offsets for all referenced sections. The `vm_to_offset()` helper function converts virtual memory addresses in dynamic entries to file offsets using program header mappings.

| Dynamic Tag | Constant Value | DynamicInfo Field | Purpose |
|-------------|---------------|------------------|---------|
| `DT_STRTAB` | 5 | `strtab: usize` | Dynamic string table file offset |
| `DT_SYMTAB` | 6 | `symtab: usize` | Dynamic symbol table file offset |
| `DT_RELA` | 7 | `rela: usize` | RELA relocations file offset |
| `DT_REL` | 17 | `rel: usize` | REL relocations file offset |
| `DT_NEEDED` | 1 | `needed_count: usize` | Increments for each required library |
| `DT_GNU_HASH` | 0x6ffffef5 | `gnu_hash: Option<u64>` | GNU hash table file offset |
| `DT_JMPREL` | 23 | `jmprel: usize` | PLT relocations file offset |
| `DT_VERSYM` | 0x6ffffff0 | `versym: u64` | Version symbol table file offset |
| `DT_VERDEF` | 0x6ffffffc | `verdef: u64` | Version definition table file offset |
| `DT_VERNEED` | 0x6ffffffe | `verneed: u64` | Version need table file offset |

Sources: [src/elf/dynamic.rs:32-159](), [src/elf/dynamic.rs:596-632]()

## Relocation Structure and Processing

ELF supports two relocation formats: `Rel` (without explicit addend) and `Rela` (with explicit addend). The goblin library provides both format-specific structures and a unified `Reloc` abstraction.

```mermaid
classDiagram
    class reloc32_Rel {
        +r_offset: u32
        +r_info: u32
    }
    
    class reloc32_Rela {
        +r_offset: u32
        +r_info: u32
        +r_addend: i32
    }
    
    class reloc64_Rel {
        +r_offset: u64
        +r_info: u64
    }
    
    class reloc64_Rela {
        +r_offset: u64
        +r_info: u64
        +r_addend: i64
    }
    
    class Reloc {
        +r_offset: u64
        +r_addend: Option~i64~
        +r_sym: usize
        +r_type: u32
        +size() usize
    }
    
    class RelocSection {
        -bytes: &[u8]
        -count: usize
        -ctx: RelocCtx
        -start: usize
        -end: usize
        +parse() Result~RelocSection~
        +get(index) Option~Reloc~
        +iter() RelocIterator
        +len() usize
    }
    
    reloc32_Rel --|> Reloc : From trait
    reloc32_Rela --|> Reloc : From trait
    reloc64_Rel --|> Reloc : From trait
    reloc64_Rela --|> Reloc : From trait
    RelocSection --> Reloc : yields via iter()
    RelocSection --> RelocIterator : creates
```

**Relocation Type Hierarchy and RelocSection**

Sources: [src/elf/reloc.rs:70-127](), [src/elf/reloc.rs:283-294](), [src/elf/reloc.rs:391-462]()

### Relocation Formulas

The library includes comprehensive documentation of x86_64 relocation computation formulas:

| Relocation Type | Formula | Purpose |
|----------------|---------|---------|
| `R_X86_64_64` | S + A | Direct 64-bit |
| `R_X86_64_PC32` | S + A - P | PC-relative 32-bit |
| `R_X86_64_GLOB_DAT` | S | Global data |
| `R_X86_64_JUMP_SLOT` | S | PLT entry |
| `R_X86_64_RELATIVE` | B + A | Base-relative |
| `R_X86_64_GOTPCREL` | G + GOT + A - P | GOT PC-relative |

Where:
- A = Addend
- B = Base address  
- G = GOT offset
- GOT = GOT address
- P = Place (r_offset)
- S = Symbol value

Sources: [src/elf/reloc.rs:21-57]()

## String Table Integration

Dynamic linking uses two primary string tables: `dynstrtab` for dynamic symbols and library names, and `strtab` for static symbols. Both use the `Strtab` structure for efficient null-terminated string access.

```mermaid
flowchart LR
    subgraph "Dynamic String Table"
        DT_STRTAB["DT_STRTAB offset"] --> ParseDynStrtab["Strtab::parse_with_opts()"]
        DT_STRSZ["DT_STRSZ size"] --> ParseDynStrtab
        ParseDynStrtab --> dynstrtab["dynstrtab: Strtab<'a>"]
    end
    
    subgraph "String Lookups"
        DT_NEEDED["DT_NEEDED d_val"] --> GetAtNeeded["dynstrtab.get_at(offset)"]
        DT_SONAME["DT_SONAME d_val"] --> GetAtSoname["dynstrtab.get_at(offset)"]
        st_name["Sym.st_name"] --> GetAtSym["dynstrtab.get_at(offset)"]
        
        GetAtNeeded --> libraries["libraries: Vec<&'a str>"]
        GetAtSoname --> soname["soname: Option<&'a str>"]
        GetAtSym --> SymbolNames["Symbol name strings"]
        
        dynstrtab --> GetAtNeeded
        dynstrtab --> GetAtSoname
        dynstrtab --> GetAtSym
    end
```

**Dynamic String Table Usage**

Sources: [src/elf/mod.rs:353-376](), [src/strtab.rs:1-200]() (strtab file not provided but referenced)

The `Strtab::get_at()` method returns `Option<&'a str>`, allowing safe string lookups that return `None` for invalid offsets. The string table lifetime `'a` is tied to the original byte buffer, enabling zero-copy string access.

Sources: [src/elf/dynamic.rs:449-463]()

## PLT Relocations

PLT (Procedure Linkage Table) relocations enable lazy symbol resolution for function calls. The `pltrelocs` field stores relocations that the dynamic linker processes to populate the PLT with actual function addresses.

```mermaid
flowchart LR
    DynamicInfo["DynamicInfo"] --> pltrel["pltrel: u64"]
    DynamicInfo --> jmprel["jmprel: usize"]
    DynamicInfo --> pltrelsz["pltrelsz: usize"]
    
    pltrel -->|"== DT_RELA"| is_rela_true["is_rela = true"]
    pltrel -->|"== DT_REL"| is_rela_false["is_rela = false"]
    
    is_rela_true --> RelocParse["RelocSection::parse()"]
    is_rela_false --> RelocParse
    jmprel --> RelocParse
    pltrelsz --> RelocParse
    
    RelocParse --> pltrelocs["pltrelocs: RelocSection<'a>"]
```

**PLT Relocation Section Parsing**

Sources: [src/elf/mod.rs:384-386]()

The PLT relocation type is determined by the `DT_PLTREL` entry, which specifies either `DT_RELA` or `DT_REL`. The `is_rela` boolean controls whether `RelocSection` interprets entries as `Rela` (with explicit addend) or `Rel` (without addend). This distinction is architecture-dependent—32-bit x86 typically uses `Rel` for PLT, while x86_64 uses `Rela`.

Sources: [src/elf/reloc.rs:119-120]()

## GNU Hash Table Symbol Resolution

The GNU hash table provides optimized symbol lookup using bloom filters and hash chains. This is essential for dynamic linking performance.

```mermaid
flowchart TD
    SymbolName["`Symbol name string`"] --> GnuHash["`gnu_hash::hash()`"]
    GnuHash --> BloomCheck["`GnuHash::check_maybe_match()`"]
    
    BloomCheck -->|Maybe| ChainLookup["`GnuHash::lookup()`"]
    BloomCheck -->|No| NotFound["`Symbol not found`"]
    
    ChainLookup --> BucketIndex["`hash % nbuckets`"]
    BucketIndex --> ChainWalk["`Walk hash chain`"]
    
    ChainWalk --> CompareSymbol["`Compare symbol names`"]
    CompareSymbol -->|Match| FoundSymbol["`Return Sym`"]
    CompareSymbol -->|Continue| NextChain["`Next in chain`"]
    NextChain --> ChainWalk
    
    GnuHashTable["`GNU Hash Section`"] --> BloomFilter["`Bloom filter`"]
    GnuHashTable --> Buckets["`Hash buckets`"]
    GnuHashTable --> Chains["`Hash chains`"]
    
    BloomFilter --> BloomCheck
    Buckets --> BucketIndex
    Chains --> ChainWalk
```

**GNU Hash Lookup Process**

Sources: [src/elf/gnu_hash.rs:160-220](), [src/elf/gnu_hash.rs:26-31]()

The GNU hash structure contains four components:

| Component | Purpose | Type |
|-----------|---------|------|
| `nbuckets` | Number of hash buckets | `u32` |
| `symndx` | First symbol index | `u32` |
| `maskwords` | Bloom filter size | `u32` |
| `shift2` | Secondary hash shift | `u32` |

Sources: [src/elf/gnu_hash.rs:8-18](), [src/elf/gnu_hash.rs:60-75]()

## Dynamic Linking Information Extraction

The `DynamicInfo` structure consolidates dynamic section data into a readily accessible format, handling virtual-to-file address translation.

```mermaid
graph TB
    subgraph "Dynamic Section Processing"
        DynEntries["`Vec<Dyn> entries`"] --> InfoUpdate["`DynamicInfo::update()`"]
        ProgramHeaders["`Program Headers`"] --> VMTranslation["`vm_to_offset()`"]
        
        InfoUpdate --> VMTranslation
        VMTranslation --> FileOffsets["`File offsets`"]
    end
    
    subgraph "Extracted Information"
        FileOffsets --> RelocationTables["`rela, rel, jmprel offsets`"]
        FileOffsets --> SymbolTables["`symtab, strtab offsets`"]
        FileOffsets --> HashTables["`hash, gnu_hash offsets`"]
        FileOffsets --> InitFini["`init, fini, init_array offsets`"]
    end
    
    subgraph "Runtime Flags"
        DynEntries --> Flags["`flags, flags_1`"]
        DynEntries --> Properties["`textrel, needed_count`"]
    end
```

**Dynamic Information Consolidation**

Sources: [src/elf/dynamic.rs:596-632](), [src/elf/dynamic.rs:582-593]()

Key dynamic linking flags include:

| Flag | Constant | Meaning |
|------|----------|---------|
| Origin | `DF_ORIGIN` | Object may use $ORIGIN |
| Symbolic | `DF_SYMBOLIC` | Symbol resolution starts here |
| Text Relocations | `DF_TEXTREL` | Object contains text relocations |
| Bind Now | `DF_BIND_NOW` | No lazy binding |
| PIE | `DF_1_PIE` | Position Independent Executable |

Sources: [src/elf/dynamic.rs:217-290]()

## Integration with ELF Parsing

Dynamic linking components integrate with the broader ELF parsing system through the main `Elf` structure and program header processing.

```mermaid
flowchart TB
    subgraph "ELF Parsing Context"
        ElfBytes["`ELF file bytes`"] --> ProgramHeaders["`Program headers`"]
        ProgramHeaders --> DynamicPhdr["`PT_DYNAMIC header`"]
    end
    
    subgraph "Dynamic Linking Subsystem"
        DynamicPhdr --> DynamicParse["`Dynamic::parse()`"]
        DynamicParse --> DynInfo["`DynamicInfo`"]
        
        DynInfo --> RelocSections["`RelocSection::parse()`"]
        DynInfo --> StringTables["`Strtab::parse()`"]
        DynInfo --> HashTables["`GnuHash::from_raw_table()`"]
    end
    
    subgraph "Symbol Resolution"
        StringTables --> SymbolNames["`Symbol name lookup`"]
        HashTables --> FastLookup["`O(1) symbol search`"]
        RelocSections --> RelocationData["`Relocation entries`"]
    end
```

**ELF Dynamic Linking Integration**

Sources: [src/elf/dynamic.rs:411-446](), [src/elf/reloc.rs:411-429](), [src/elf/gnu_hash.rs:97-157]()

The parsing process follows this sequence:
1. Locate `PT_DYNAMIC` program header
2. Parse dynamic entries array
3. Build `DynamicInfo` with file offset translations  
4. Parse referenced sections (relocations, symbols, strings)
5. Establish cross-references for symbol resolution

This system enables efficient runtime linking by providing all necessary metadata in a parsed, readily accessible format while maintaining the flexibility to handle both 32-bit and 64-bit ELF files through generic abstractions.

---

# Page: PE Format Support

# PE Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)

</details>



This page provides an overview of goblin's PE (Portable Executable) format parsing capabilities. PE is the executable format used by Windows operating systems for executables, DLLs, object files, and drivers. Goblin supports parsing PE32 (32-bit), PE32+ (64-bit), COFF object files, and TE (Terse Executable) format used in UEFI firmware.

For detailed information about specific PE components, see:
- [PE Headers and Structure](#5.1) - DOS header, COFF header, optional header parsing
- [PE Import and Export Tables](#5.2) - Dynamic linking and symbol resolution
- [PE Sections and Data Directories](#5.3) - Section tables and data directory structure
- [PE Debug and Security Information](#5.4) - Debug data, certificates, and metadata

## PE Format Variants

Goblin provides three primary types for parsing different PE variants:

| Type | Description | Feature Flag | Primary Use Case |
|------|-------------|--------------|------------------|
| `PE<'a>` | Full PE32/PE32+ executable | `pe32`, `pe64` | Windows executables and DLLs |
| `Coff<'a>` | COFF object file | `pe32`, `pe64` | Intermediate build artifacts |
| `TE<'a>` | Terse Executable | `te` | UEFI firmware components |

The main difference between variants is the header structure and the presence of DOS stub information. PE files include a complete DOS header and optional header, COFF files are bare object files without DOS headers, and TE files are stripped-down PE files optimized for size in firmware environments.

Sources: [src/pe/mod.rs:47-95](), [src/pe/mod.rs:602-656](), [src/pe/mod.rs:659-691]()

## The PE Structure

The `PE<'a>` struct is the primary interface for working with PE binaries. It contains parsed representations of all major PE components:

```mermaid
graph TB
    PE["PE<'a>"]
    Header["header: Header<'a>"]
    Sections["sections: Vec<SectionTable>"]
    ExportData["export_data: Option<ExportData<'a>>"]
    ImportData["import_data: Option<ImportData<'a>>"]
    DebugData["debug_data: Option<DebugData<'a>>"]
    TlsData["tls_data: Option<TlsData<'a>>"]
    ExceptionData["exception_data: Option<ExceptionData<'a>>"]
    RelocationData["relocation_data: Option<RelocationData<'a>>"]
    LoadConfigData["load_config_data: Option<LoadConfigData>"]
    Certificates["certificates: CertificateDirectoryTable<'a>"]
    ResourceData["resource_data: Option<ResourceData<'a>>"]
    ClrData["clr_data: Option<ClrData<'a>>"]
    
    PE --> Header
    PE --> Sections
    PE --> ExportData
    PE --> ImportData
    PE --> DebugData
    PE --> TlsData
    PE --> ExceptionData
    PE --> RelocationData
    PE --> LoadConfigData
    PE --> Certificates
    PE --> ResourceData
    PE --> ClrData
    
    Header -.-> DosHeader["dos_header: DosHeader"]
    Header -.-> CoffHeader["coff_header: CoffHeader"]
    Header -.-> OptionalHeader["optional_header: Option<OptionalHeader>"]
```

**PE Structure Components**

The `PE` struct aggregates both raw structural data and synthesized information:

- **Structural Components**: `header`, `sections` - Direct representations of PE format structures
- **Data Directories**: `export_data`, `import_data`, `debug_data`, etc. - Parsed content from data directory entries
- **Synthesized Data**: `exports`, `imports`, `libraries` - High-level representations derived from raw data
- **Metadata**: `is_lib`, `is_64`, `entry`, `image_base` - Computed properties about the binary

Sources: [src/pe/mod.rs:47-95]()

## Parsing Entry Points

### PE::parse

The main entry point for parsing PE binaries is `PE::parse`:

```rust
// Basic parsing with default options
let pe = PE::parse(bytes)?;

// Parsing with custom options
let opts = ParseOptions::default()
    .with_parse_mode(ParseMode::Permissive);
let pe = PE::parse_with_opts(bytes, &opts)?;
```

The parser automatically:
1. Detects PE32 vs PE32+ format based on magic numbers
2. Parses headers (DOS, COFF, Optional)
3. Extracts section table
4. Processes all data directories (exports, imports, debug, etc.)
5. Synthesizes high-level structures like export/import lists

Sources: [src/pe/mod.rs:98-101](), [src/pe/mod.rs:104-411]()

### Coff::parse

For COFF object files without DOS headers:

```rust
let coff = Coff::parse(bytes)?;
```

COFF parsing focuses on sections, symbols, and string tables relevant to object files. COFF symbol tables are deprecated for PE executables but remain important for object files.

Sources: [src/pe/mod.rs:673-690]()

### TE::parse

For UEFI Terse Executable format:

```rust
#[cfg(feature = "te")]
let te = TE::parse(bytes)?;
```

TE parsing handles RVA fixups since TE files have stripped headers. The `rva_offset` field must be applied to addresses not automatically adjusted by the parser.

Sources: [src/pe/mod.rs:625-656]()

## Parsing Options

The `ParseOptions` struct controls parser behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `resolve_rva` | `bool` | `true` | Whether to translate RVAs to file offsets |
| `parse_attribute_certificates` | `bool` | `true` | Parse Authenticode certificate table |
| `parse_tls_data` | `bool` | `true` | Parse TLS initialization data |
| `parse_mode` | `ParseMode` | `Strict` | Error handling strategy |

The `parse_mode` setting is particularly important:
- **Strict**: Fail immediately on any parsing error
- **Permissive**: Continue parsing when possible, logging warnings for issues

Permissive mode is useful for analyzing malformed or packed binaries where some structures may be corrupted but others remain valid.

Sources: [src/pe/options.rs:1-47]()

## PE Parsing Architecture

**PE Parser Component Flow**

```mermaid
graph TD
    Input["bytes: &[u8]"]
    ParseEntry["PE::parse / PE::parse_with_opts"]
    HeaderParse["Header::parse_with_opts"]
    DosHeader["DosHeader::parse"]
    DosStub["DosStub::parse"]
    RichHeader["RichHeader::parse"]
    CoffHeader["CoffHeader::parse"]
    OptionalHeader["OptionalHeader::parse"]
    
    SectionParse["CoffHeader::sections_with_opts"]
    DataDirParse["Parse Data Directories"]
    
    ExportParse["ExportData::parse_with_opts"]
    ImportParse["ImportData::parse_with_opts"]
    DebugParse["DebugData::parse_with_opts"]
    TlsParse["TlsData::parse_with_opts"]
    ExceptionParse["ExceptionData::parse_with_opts"]
    RelocationParse["RelocationData::parse_with_opts"]
    LoadConfigParse["LoadConfigData::parse_with_opts"]
    CertParse["enumerate_certificates"]
    ResourceParse["ResourceData::parse_with_opts"]
    ClrParse["ClrData::parse_with_opts"]
    
    PEStruct["PE<'a> struct"]
    
    Input --> ParseEntry
    ParseEntry --> HeaderParse
    HeaderParse --> DosHeader
    HeaderParse --> DosStub
    HeaderParse --> RichHeader
    HeaderParse --> CoffHeader
    HeaderParse --> OptionalHeader
    
    ParseEntry --> SectionParse
    ParseEntry --> DataDirParse
    
    DataDirParse --> ExportParse
    DataDirParse --> ImportParse
    DataDirParse --> DebugParse
    DataDirParse --> TlsParse
    DataDirParse --> ExceptionParse
    DataDirParse --> RelocationParse
    DataDirParse --> LoadConfigParse
    DataDirParse --> CertParse
    DataDirParse --> ResourceParse
    DataDirParse --> ClrParse
    
    HeaderParse --> PEStruct
    SectionParse --> PEStruct
    ExportParse --> PEStruct
    ImportParse --> PEStruct
    DebugParse --> PEStruct
    TlsParse --> PEStruct
    ExceptionParse --> PEStruct
    RelocationParse --> PEStruct
    LoadConfigParse --> PEStruct
    CertParse --> PEStruct
    ResourceParse --> PEStruct
    ClrParse --> PEStruct
```

The parsing process follows a hierarchical approach:

1. **Header Parsing**: DOS header validation, PE signature check, COFF header extraction
2. **Optional Header Processing**: Determine PE32 vs PE32+ format, extract data directory pointers
3. **Section Table Parsing**: Extract section metadata following the optional header
4. **Data Directory Processing**: Parse each populated data directory based on optional header entries
5. **Structure Assembly**: Collect all components into the unified `PE<'a>` struct

Error handling respects the `parse_mode` setting. In permissive mode, failures in individual data directory parsing do not abort the entire parse operation.

Sources: [src/pe/mod.rs:104-411]()

## Architecture-Specific Handling

**PE32 vs PE32+ Dispatch**

```mermaid
graph TB
    OptionalHeader["OptionalHeader magic field"]
    Magic32["MAGIC_32 = 0x10b"]
    Magic64["MAGIC_64 = 0x20b"]
    
    Is64Check["is_64 = container() == Container::Big"]
    
    ImportParse32["ImportData::parse_with_opts<u32>"]
    ImportParse64["ImportData::parse_with_opts<u64>"]
    
    ImportCreate32["Import::parse<u32>"]
    ImportCreate64["Import::parse<u64>"]
    
    TlsParse32["TlsData::parse_with_opts (32-bit)"]
    TlsParse64["TlsData::parse_with_opts (64-bit)"]
    
    LoadConfigParse32["LoadConfigData::parse_with_opts (32-bit)"]
    LoadConfigParse64["LoadConfigData::parse_with_opts (64-bit)"]
    
    OptionalHeader --> Magic32
    OptionalHeader --> Magic64
    
    Magic32 --> Is64Check
    Magic64 --> Is64Check
    
    Is64Check -->|"is_64 = false"| ImportParse32
    Is64Check -->|"is_64 = true"| ImportParse64
    
    ImportParse32 --> ImportCreate32
    ImportParse64 --> ImportCreate64
    
    Is64Check -->|"is_64 = false"| TlsParse32
    Is64Check -->|"is_64 = true"| TlsParse64
    
    Is64Check -->|"is_64 = false"| LoadConfigParse32
    Is64Check -->|"is_64 = true"| LoadConfigParse64
```

Many PE structures differ between 32-bit and 64-bit formats. The parser uses generic programming with the `Bitfield` trait to handle both architectures with shared code. The `is_64` flag, determined from the optional header magic value, controls dispatch to architecture-specific parsing routines.

Key differences between PE32 and PE32+:
- Optional header size and field layout
- Import Address Table (IAT) entry size (4 vs 8 bytes)
- TLS data structure size
- Load configuration structure size and fields
- Image base type (32-bit vs 64-bit)

Sources: [src/pe/mod.rs:134-173](), [src/pe/mod.rs:198-229]()

## Data Directory Processing

The optional header contains a data directories array with pointers to specialized data structures. Each directory entry has a virtual address (RVA) and size:

**Data Directories in PE**

| Directory Index | Name | Parsed Type | Condition |
|----------------|------|-------------|-----------|
| 0 | Export Table | `ExportData` | If present |
| 1 | Import Table | `ImportData` | If present |
| 2 | Resource Table | `ResourceData` | If present |
| 3 | Exception Table | `ExceptionData` | x64 only |
| 4 | Certificate Table | `CertificateDirectoryTable` | If `parse_attribute_certificates` |
| 5 | Base Relocation Table | `RelocationData` | If present |
| 6 | Debug | `DebugData` | If present |
| 10 | Load Config Table | `LoadConfigData` | If present |
| 11 | Bound Import | - | Not parsed |
| 12 | Import Address Table | - | Part of `ImportData` |
| 13 | Delay Import Descriptor | - | Not parsed |
| 14 | CLR Runtime Header | `ClrData` | If present |
| 9 | TLS Table | `TlsData` | If present |

Some data directories are parsed conditionally:
- Exception data is only parsed for x64 binaries (`COFF_MACHINE_X86_64`)
- Certificate table parsing respects the `parse_attribute_certificates` option
- Missing directories result in `None` values rather than errors

Sources: [src/pe/mod.rs:175-378]()

## Permissive Parsing

The permissive parsing mode enables analysis of malformed or packed binaries. This is critical for malware analysis and forensics where binaries may be intentionally corrupted:

```rust
let opts = ParseOptions::default()
    .with_parse_mode(ParseMode::Permissive);
let pe = PE::parse_with_opts(bytes, &opts)?;
```

Permissive mode uses the `.or_permissive_and_default()` pattern throughout the codebase:

```rust
debug_data = debug::DebugData::parse_with_opts(
    bytes, debug_table, &sections, file_alignment, opts,
)
.map(Some)
.or_permissive_and_default(
    opts.parse_mode.is_permissive(),
    "Failed to parse debug data",
)?;
```

This pattern:
1. Attempts to parse the data structure
2. If parsing fails and permissive mode is enabled, logs a warning and returns a default value
3. If parsing fails in strict mode, propagates the error

Common scenarios where permissive parsing helps:
- Packed executables with PE pointers before DOS stub offset
- Corrupted data directories that don't affect other sections
- Malformed debug information in otherwise valid executables

Sources: [src/pe/mod.rs:232-243](), [src/pe/mod.rs:278-283](), [src/pe/mod.rs:296-300](), [src/pe/header.rs:941-946]()

## Writing PE Files

The `PE` struct implements `TryIntoCtx` for writing modified PE files back to bytes:

```rust
use scroll::Pwrite;

let mut output = vec![0u8; pe_size];
output.pwrite_with(pe, 0, scroll::LE)?;
```

The writer:
1. Writes the complete header structure (DOS, COFF, optional)
2. Writes section table entries
3. Writes section data at their specified file offsets
4. Writes certificate table if present
5. Handles file alignment padding

Writing is primarily used for:
- PE file manipulation and patching
- Adding/modifying sections
- Updating certificates or debug information

**Note**: Symbol tables in PE are deprecated and not supported for writing. The assertion at [src/pe/mod.rs:563-566]() enforces this constraint.

Sources: [src/pe/mod.rs:520-600]()

## Module Organization

The PE parser is organized into specialized submodules:

| Module | Purpose | Key Types |
|--------|---------|-----------|
| `header` | Header structures | `DosHeader`, `CoffHeader`, `Header`, `TeHeader`, `RichHeader` |
| `optional_header` | Optional header | `OptionalHeader`, `StandardFields`, `WindowsFields`, `DataDirectories` |
| `section_table` | Section metadata | `SectionTable` |
| `export` | Export directory | `ExportData`, `Export` |
| `import` | Import directory | `ImportData`, `Import`, `SyntheticImportDirectoryEntry` |
| `debug` | Debug information | `DebugData`, `CodeView`, `ImageDebugDirectory` |
| `certificate_table` | Authenticode | `CertificateDirectoryTable`, `AttributeCertificate` |
| `tls` | Thread Local Storage | `TlsData`, `TlsDirectory32`, `TlsDirectory64` |
| `exception` | Exception handling | `ExceptionData`, `RuntimeFunction` |
| `relocation` | Base relocations | `RelocationData`, `BaseRelocation` |
| `load_config` | Load configuration | `LoadConfigData`, `LoadConfigDirectory32`, `LoadConfigDirectory64` |
| `resource` | Resources | `ResourceData`, `ResourceDirectory` |
| `clr` | .NET metadata | `ClrData`, `ClrMetadata` |
| `characteristic` | COFF characteristics | Constants like `IMAGE_FILE_DLL` |
| `dll_characteristic` | DLL characteristics | Constants like `IMAGE_DLLCHARACTERISTICS_NX_COMPAT` |
| `subsystem` | Subsystem types | Constants like `IMAGE_SUBSYSTEM_WINDOWS_GUI` |
| `symbol` | COFF symbols | `SymbolTable`, `Symbol` |
| `utils` | Utilities | RVA translation, alignment helpers |

Each module handles a specific aspect of the PE format, with parsing methods following the pattern `Type::parse_with_opts(bytes, params, opts)`.

Sources: [src/pe/mod.rs:14-34]()

---

# Page: PE Headers and Structure

# PE Headers and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)

</details>



This page documents the parsing of Portable Executable (PE) headers in the goblin library, including the DOS header, DOS stub, Rich header, COFF header, optional header (PE32 vs PE32+), and the Terse Executable (TE) format. These components form the foundational structure of PE binaries and are parsed through a coordinated set of methods in `header.rs` and `optional_header.rs`.

Related pages: [PE Import and Export Tables](#5.2), [PE Sections and Data Directories](#5.3), [PE Debug and Security Information](#5.4).

## PE File Structure Overview

PE files follow a hierarchical header structure that begins with legacy DOS components and progresses through increasingly detailed metadata about the executable.

```mermaid
graph TD
    subgraph "PE File Structure"
        DosHeader["DosHeader<br/>Legacy DOS compatibility"]
        DosStub["DosStub<br/>DOS program stub"]
        PESignature["PE Signature<br/>PE00 magic bytes"]
        CoffHeader["CoffHeader<br/>COFF file header"]
        OptionalHeader["OptionalHeader<br/>PE-specific metadata"]
        SectionTable["Section Table<br/>Section definitions"]
        SectionData["Section Data<br/>Actual binary content"]
    end
    
    DosHeader --> DosStub
    DosStub --> PESignature
    PESignature --> CoffHeader
    CoffHeader --> OptionalHeader
    OptionalHeader --> SectionTable
    SectionTable --> SectionData
    
    DosHeader -.-> |"pe_pointer field"| PESignature
```

**PE File Layout**

Sources: [src/pe/header.rs:10-489](), [src/pe/mod.rs:44-87]()

## Header Parsing Flow

The goblin library parses PE headers through a coordinated process managed by the `PE::parse()` method, which delegates to specialized header parsers.

```mermaid
graph TD
    subgraph "Header Parsing Process"
        ParseEntry["PE::parse()"]
        ParseWithOpts["PE::parse_with_opts()"]
        HeaderParse["header::Header::parse()"]
        
        subgraph "DOS Components"
            DosHeaderParse["DosHeader::parse()"]
            DosStubParse["DosStub::parse()"]
        end
        
        subgraph "COFF Components" 
            CoffHeaderParse["CoffHeader parsing"]
            OptionalHeaderParse["OptionalHeader parsing"]
        end
        
        subgraph "Optional Header Sub-components"
            StandardFieldsParse["StandardFields parsing"]
            WindowsFieldsParse["WindowsFields parsing"] 
            DataDirParse["DataDirectories::parse()"]
        end
    end
    
    ParseEntry --> ParseWithOpts
    ParseWithOpts --> HeaderParse
    HeaderParse --> DosHeaderParse
    HeaderParse --> DosStubParse
    HeaderParse --> CoffHeaderParse
    CoffHeaderParse --> OptionalHeaderParse
    OptionalHeaderParse --> StandardFieldsParse
    OptionalHeaderParse --> WindowsFieldsParse
    OptionalHeaderParse --> DataDirParse
```

**Header Parsing Control Flow**

Sources: [src/pe/mod.rs:89-93](), [src/pe/mod.rs:96-343](), [src/pe/header.rs:1070-1132]()

## DOS Header Structure

The `DosHeader` is defined as a `#[repr(C)]` struct at [src/pe/header.rs:36-294]() and provides legacy MS-DOS compatibility. Most fields are historical, but two are critical for modern PE parsing:

| Field | Type | Offset | Purpose |
|-------|------|--------|---------|
| `signature` | `u16` | 0x00 | MZ magic number (`DOS_MAGIC` = `0x5A4D`) |
| `pe_pointer` | `u32` | 0x3C | File offset to PE header (at `PE_POINTER_OFFSET`) |

The full structure includes 18 fields totaling 64 bytes, but only these two fields are actively used in modern PE parsing. The remaining fields preserve compatibility with the historical MS-DOS executable format.

```mermaid
graph TD
    subgraph "DosHeader::parse()"
        ParseEntry["DosHeader::parse(bytes)"]
        ReadSignature["Read signature at offset 0"]
        ValidateDOS["Validate signature == DOS_MAGIC (0x5A4D)"]
        ReadFields["Read remaining DOS fields<br/>(offsets 0x02-0x3B)"]
        ReadPEPointer["Read pe_pointer at PE_POINTER_OFFSET (0x3C)"]
        ReadPESignature["Read PE signature at pe_pointer offset"]
        ValidatePE["Validate PE signature == PE_MAGIC (0x00004550)"]
        ReturnHeader["Return DosHeader struct"]
    end
    
    ParseEntry --> ReadSignature
    ReadSignature --> ValidateDOS
    ValidateDOS -->|"Valid"| ReadFields
    ValidateDOS -->|"Invalid"| ErrorDOS["Error: DOS header malformed"]
    ReadFields --> ReadPEPointer
    ReadPEPointer --> ReadPESignature
    ReadPESignature --> ValidatePE
    ValidatePE -->|"Valid"| ReturnHeader
    ValidatePE -->|"Invalid"| ErrorPE["Error: PE header malformed"]
```

**DOS Header Parsing Flow in DosHeader::parse()**

### Constants

- `DOS_MAGIC = 0x5a4d` - "MZ" signature for DOS executables
- `PE_MAGIC = 0x00004550` - "PE\0\0" signature for PE executables
- `PE_POINTER_OFFSET = 0x3c` - Fixed location of `pe_pointer` field
- `DOS_STUB_OFFSET = 0x40` - Start of DOS stub after DOS header

### Validation

The parser performs two critical validations in `DosHeader::parse()`:

1. **DOS signature validation** at [src/pe/header.rs:307-311](): Ensures the file starts with the MZ magic bytes
2. **PE signature validation** at [src/pe/header.rs:356-361](): Ensures the PE header exists at the location specified by `pe_pointer`

Sources: [src/pe/header.rs:36-294](), [src/pe/header.rs:296-299](), [src/pe/header.rs:301-384]()

## DOS Stub Structure

The `DosStub` structure, defined at [src/pe/header.rs:387-398](), contains a small DOS program that executes when the PE file is run in DOS mode. It typically displays "This program cannot be run in DOS mode" and exits.

```mermaid
graph LR
    subgraph "DosStub Layout"
        DosHeader["DosHeader<br/>(64 bytes)"]
        DosStub["DosStub<br/>(variable length)"]
        RichHeaderOpt["Rich Header<br/>(optional)"]
        PESignature["PE Signature<br/>(4 bytes at pe_pointer)"]
    end
    
    DosHeader --> DosStub
    DosStub --> RichHeaderOpt
    RichHeaderOpt --> PESignature
    DosStub -.->|"if no Rich"| PESignature
```

**DOS Stub Position in PE File**

The stub is located between `DOS_STUB_OFFSET` (0x40) and the PE header at `pe_pointer`. The parser extracts this region in `DosStub::parse()` at [src/pe/header.rs:464-489]().

### Default DOS Stub

The library provides a default DOS stub implementation at [src/pe/header.rs:400-446]() that matches the standard MSVC linker output. This 64-byte program consists of:

- DOS setup instructions (push cs, pop ds)
- DOS function calls to print a message (INT 21h)
- The message string: "This program cannot be run in DOS mode."
- Program termination (INT 21h with function 4Ch)

### Permissive Parsing

When parsing with `ParseMode::Permissive`, malformed DOS stubs are replaced with the default stub rather than causing parse failure. This is handled at [src/pe/header.rs:942-943]() using the `or_permissive_and_default()` error handling pattern.

Sources: [src/pe/header.rs:387-489](), [src/pe/options.rs:1-47]()

## Rich Header Structure

The Rich header is an undocumented Microsoft extension located between the DOS stub and PE signature. It contains metadata about the build tools used to create the binary, introduced in Visual Studio 6.0.

```mermaid
graph TD
    subgraph "RichHeader::parse_with_opts()"
        ParseDOS["Parse DosHeader to get pe_pointer"]
        CalculateRange["Calculate scan range:<br/>dos_header_end to pe_header_start"]
        ScanRich["Scan for RICH_MARKER (0x68636952)"]
        ReadKey["Read 32-bit XOR key after RICH"]
        ScanDanS["Scan backwards for XOR-decoded<br/>DANS_MARKER (0x536E6144)"]
        ExtractPadding["Skip padding bytes (key XOR key)"]
        ExtractData["Extract Rich header data"]
        ReturnHeader["Return RichHeader struct"]
    end
    
    ParseDOS --> CalculateRange
    CalculateRange --> ScanRich
    ScanRich -->|"Found"| ReadKey
    ScanRich -->|"Not found"| NoRich["Return None"]
    ReadKey --> ScanDanS
    ScanDanS -->|"Found"| ExtractPadding
    ScanDanS -->|"Not found"| ErrorMalformed["Error: DanS marker not found"]
    ExtractPadding --> ExtractData
    ExtractData --> ReturnHeader
```

**Rich Header Parsing Algorithm**

### Rich Header Structure

The `RichHeader` struct at [src/pe/header.rs:989-1001]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `key` | `u32` | XOR encryption key |
| `data` | `&'a [u8]` | Encrypted Rich header data with padding |
| `padding_size` | `usize` | Number of padding bytes at start |
| `start_offset` | `u32` | File offset where Rich header starts |
| `end_offset` | `u32` | File offset where Rich header ends |

### Rich Metadata Format

Each entry in the Rich header is a `RichMetadata` struct [src/pe/header.rs:1003-1013]():

| Field | Type | Description |
|-------|------|-------------|
| `product` | `u16` | Tool type identifier (upper 16 bits when XOR decoded) |
| `build` | `u16` | Tool build version (lower 16 bits when XOR decoded) |
| `use_count` | `u32` | Number of object files built with this tool |

### Parsing Algorithm

The Rich header uses XOR encryption with the following structure:

1. **DANS marker** (0x536E6144) - Start marker, XOR encrypted
2. **Padding** - Zero or more 32-bit values equal to the key
3. **Metadata entries** - Pairs of XOR-encrypted 32-bit values
4. **RICH marker** (0x68636952) - End marker, not encrypted
5. **Key** - 32-bit XOR key, not encrypted

The parser at [src/pe/header.rs:1074-1226]():
1. Locates the RICH marker and reads the key
2. Scans backwards, XORing with the key to find the DANS marker
3. Extracts and validates the encrypted region
4. Provides iterator access via `RichMetadataIterator` at [src/pe/header.rs:1034-1072]()

### Constants

- `DANS_MARKER = 0x536E6144` - XOR-decoded "DanS" string
- `RICH_MARKER = 0x68636952` - "Rich" string (not XOR encoded)
- `DANS_MARKER_SIZE = 4` bytes
- `RICH_MARKER_SIZE = 4` bytes
- `RICH_METADATA_SIZE = 8` bytes per entry

Sources: [src/pe/header.rs:978-985](), [src/pe/header.rs:989-1235]()

## COFF Header Structure

The `CoffHeader` is a `#[repr(C)]` struct at [src/pe/header.rs:504-586]() that contains essential metadata about the binary. It is exactly 20 bytes in size (`SIZEOF_COFF_HEADER`).

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| `machine` | `u16` | 0x00 | Target CPU architecture (see machine constants below) |
| `number_of_sections` | `u16` | 0x02 | Count of sections in section table |
| `time_date_stamp` | `u32` | 0x04 | Unix timestamp of compilation |
| `pointer_to_symbol_table` | `u32` | 0x08 | File offset to COFF symbol table (deprecated, usually 0) |
| `number_of_symbol_table` | `u32` | 0x0C | Number of symbols in symbol table (deprecated, usually 0) |
| `size_of_optional_header` | `u16` | 0x10 | Size of optional header in bytes |
| `characteristics` | `u16` | 0x12 | Binary characteristics flags |

```mermaid
graph TD
    subgraph "CoffHeader Methods"
        Parse["CoffHeader::parse(bytes, offset)"]
        Sections["sections(bytes, offset)"]
        SectionsWithOpts["sections_with_opts(bytes, offset, opts)"]
        Symbols["symbols(bytes)"]
        Strings["strings(bytes)"]
    end
    
    subgraph "Parse Flow"
        GRead["bytes.gread_with(offset, scroll::LE)"]
        ReturnHeader["Return CoffHeader"]
    end
    
    subgraph "Section Parsing"
        CheckCount["Validate nsections <= bytes.len() / 40"]
        CalcStrTableOff["Calculate string_table_offset"]
        LoopSections["Loop: SectionTable::parse_with_opts()"]
        ReturnSections["Return Vec<SectionTable>"]
    end
    
    Parse --> GRead
    GRead --> ReturnHeader
    
    Sections --> SectionsWithOpts
    SectionsWithOpts --> CheckCount
    CheckCount --> CalcStrTableOff
    CalcStrTableOff --> LoopSections
    LoopSections --> ReturnSections
```

**COFF Header Parsing Methods**

### Machine Architecture Constants

The library defines 26 machine type constants at [src/pe/header.rs:609-786](). Key architectures:

| Constant | Value | Architecture | Alias |
|----------|-------|-------------|-------|
| `COFF_MACHINE_UNKNOWN` | `0x0` | Unknown/any | `IMAGE_FILE_MACHINE_UNKNOWN` |
| `COFF_MACHINE_X86` | `0x14c` | Intel 386+ | `IMAGE_FILE_MACHINE_I386` |
| `COFF_MACHINE_X86_64` | `0x8664` | x64 (AMD64) | `IMAGE_FILE_MACHINE_AMD64` |
| `COFF_MACHINE_ARM` | `0x1c0` | ARM little endian | `IMAGE_FILE_MACHINE_ARM` |
| `COFF_MACHINE_ARM64` | `0xaa64` | ARM64 little endian | `IMAGE_FILE_MACHINE_ARM64` |
| `COFF_MACHINE_ARMNT` | `0x1c4` | ARM Thumb-2 | `IMAGE_FILE_MACHINE_ARMNT` |
| `COFF_MACHINE_IA64` | `0x200` | Intel Itanium | `IMAGE_FILE_MACHINE_IA64` |
| `COFF_MACHINE_RISCV32` | `0x5032` | RISC-V 32-bit | `IMAGE_FILE_MACHINE_RISCV32` |
| `COFF_MACHINE_RISCV64` | `0x5064` | RISC-V 64-bit | `IMAGE_FILE_MACHINE_RISCV64` |
| `COFF_MACHINE_RISCV128` | `0x5128` | RISC-V 128-bit | `IMAGE_FILE_MACHINE_RISCV128` |

The `machine_to_str()` function at [src/pe/header.rs:1386-1424]() converts machine codes to human-readable strings.

### Parsing Methods

**CoffHeader::parse()** at [src/pe/header.rs:788-791]()
- Reads 20 bytes using `scroll::LE` (little-endian)
- Returns `error::Result<Self>`

**sections_with_opts()** at [src/pe/header.rs:809-837]()
- Validates section count: `nsections > bytes.len() / 40` → error
- Calculates string table offset: `pointer_to_symbol_table + SymbolTable::size()`
- Loops to parse each section via `SectionTable::parse_with_opts()`
- Returns `Vec<SectionTable>`

**symbols()** at [src/pe/header.rs:840-848]()
- Returns `None` if `pointer_to_symbol_table == 0`
- Otherwise parses COFF symbol table (deprecated in PE)

**strings()** at [src/pe/header.rs:851-873]()
- Returns `None` if no symbol table exists
- Parses COFF string table for long section/symbol names

Sources: [src/pe/header.rs:492-586](), [src/pe/header.rs:588-591](), [src/pe/header.rs:609-786](), [src/pe/header.rs:788-873](), [src/pe/header.rs:1386-1424]()

## Optional Header Structure (PE32 vs PE32+)

The `OptionalHeader` enum at [src/pe/optional_header.rs:530-577]() is the most complex header component, containing detailed information about the binary's memory layout and runtime requirements. Despite its name, it is required for PE executables. The structure differs between 32-bit (PE32) and 64-bit (PE32+) formats.

```mermaid
graph TD
    subgraph "OptionalHeader Enum"
        OptHeader["OptionalHeader"]
        Standard32Variant["Standard32<br/>(PE32 executables)"]
        Standard64Variant["Standard64<br/>(PE32+ executables)"]
    end
    
    subgraph "Common Components"
        StandardFields["standard_fields:<br/>StandardFields32 or StandardFields64"]
        WindowsFields["windows_fields:<br/>WindowsFields32 or WindowsFields64"]
        DataDirs["data_directories:<br/>DataDirectories"]
    end
    
    subgraph "Magic Detection"
        ParseMagic["Read magic at offset 0"]
        CheckMagic["magic == MAGIC_32 (0x10b)<br/>or MAGIC_64 (0x20b)?"]
        Parse32["Parse PE32 variant"]
        Parse64["Parse PE32+ variant"]
    end
    
    OptHeader --> Standard32Variant
    OptHeader --> Standard64Variant
    
    Standard32Variant --> StandardFields
    Standard64Variant --> StandardFields
    StandardFields --> WindowsFields
    WindowsFields --> DataDirs
    
    ParseMagic --> CheckMagic
    CheckMagic -->|"0x10b"| Parse32
    CheckMagic -->|"0x20b"| Parse64
```

**Optional Header Structure and Parsing**

### Magic Number Constants

- `MAGIC_32 = 0x10b` - PE32 (32-bit) format identifier
- `MAGIC_64 = 0x20b` - PE32+ (64-bit) format identifier

### Standard Fields (PE32 vs PE32+)

The `StandardFields32` struct at [src/pe/optional_header.rs:15-116]() (28 bytes):

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| `magic` | `u16` | 0x00 | `MAGIC_32` (0x10b) |
| `major_linker_version` | `u8` | 0x02 | Linker version |
| `minor_linker_version` | `u8` | 0x03 | Linker version |
| `size_of_code` | `u32` | 0x04 | Sum of all code sections |
| `size_of_initialized_data` | `u32` | 0x08 | Sum of all initialized data sections |
| `size_of_uninitialized_data` | `u32` | 0x0C | Sum of all BSS sections |
| `address_of_entry_point` | `u32` | 0x10 | RVA of entry point |
| `base_of_code` | `u32` | 0x14 | RVA of code section start |
| `base_of_data` | `u32` | 0x18 | RVA of data section start (PE32 only) |

The `StandardFields64` struct at [src/pe/optional_header.rs:119-192]() (24 bytes) - identical except:
- `magic` = `MAGIC_64` (0x20b)
- No `base_of_data` field (removed in PE32+)

### Windows Fields (PE32 vs PE32+)

The `WindowsFields32` struct at [src/pe/optional_header.rs:266-321]() (68 bytes):

| Field | Type | Description |
|-------|------|-------------|
| `image_base` | `u32` | Preferred load address (32-bit in PE32) |
| `section_alignment` | `u32` | Section alignment in memory |
| `file_alignment` | `u32` | Section alignment on disk |
| `major_operating_system_version` | `u16` | Required OS version |
| `minor_operating_system_version` | `u16` | Required OS version |
| `major_image_version` | `u16` | Image version |
| `minor_image_version` | `u16` | Image version |
| `major_subsystem_version` | `u16` | Required subsystem version |
| `minor_subsystem_version` | `u16` | Required subsystem version |
| `win32_version_value` | `u32` | Reserved, must be 0 |
| `size_of_image` | `u32` | Size of image in memory |
| `size_of_headers` | `u32` | Combined size of all headers |
| `check_sum` | `u32` | Image checksum |
| `subsystem` | `u16` | Target subsystem (console, GUI, etc.) |
| `dll_characteristics` | `u16` | DLL characteristics flags |
| `size_of_stack_reserve` | `u32` | Stack reserve size (32-bit in PE32) |
| `size_of_stack_commit` | `u32` | Stack commit size (32-bit in PE32) |
| `size_of_heap_reserve` | `u32` | Heap reserve size (32-bit in PE32) |
| `size_of_heap_commit` | `u32` | Heap commit size (32-bit in PE32) |
| `loader_flags` | `u32` | Obsolete |
| `number_of_rva_and_sizes` | `u32` | Number of data directory entries |

The `WindowsFields64` struct at [src/pe/optional_header.rs:323-400]() (88 bytes) - differs in:
- `image_base` is `u64` (64-bit address)
- `size_of_stack_reserve` is `u64`
- `size_of_stack_commit` is `u64`
- `size_of_heap_reserve` is `u64`
- `size_of_heap_commit` is `u64`

### Parsing Size Differences

**PE32 total size** = 96 bytes for headers + (16 * 8) bytes for data directories = 224 bytes
- StandardFields32: 28 bytes
- WindowsFields32: 68 bytes
- DataDirectories: 128 bytes (16 entries * 8 bytes each)

**PE32+ total size** = 112 bytes for headers + (16 * 8) bytes for data directories = 240 bytes
- StandardFields64: 24 bytes
- WindowsFields64: 88 bytes (20 extra bytes for 64-bit fields)
- DataDirectories: 128 bytes

The parser at [src/pe/optional_header.rs:579-666]() uses the `magic` field to determine which variant to parse.

### Helper Methods

**container()** at [src/pe/optional_header.rs:668-679]()
- Returns `Container::Little` for PE32 (32-bit)
- Returns `Container::Big` for PE32+ (64-bit)
- Used throughout goblin to dispatch to appropriate parsing logic

**data_directories()** at [src/pe/optional_header.rs:700-708]()
- Returns reference to `DataDirectories` for both variants

Sources: [src/pe/optional_header.rs:1-13](), [src/pe/optional_header.rs:15-192](), [src/pe/optional_header.rs:194-264](), [src/pe/optional_header.rs:266-400](), [src/pe/optional_header.rs:402-528](), [src/pe/optional_header.rs:530-708]()

## Data Directories

The `DataDirectories` structure provides a table of contents for locating important data structures within the PE file, such as import tables, export tables, and debug information.

```mermaid
graph TD
    subgraph "DataDirectories Structure"
        DataDirs["DataDirectories"]
        DirArray["data_directories: [Option&lt;DataDirectory&gt;; 16]"]
    end
    
    subgraph "Directory Types" 
        ExportTable["ExportTable (0)"]
        ImportTable["ImportTable (1)"]
        ResourceTable["ResourceTable (2)"]
        ExceptionTable["ExceptionTable (3)"]
        CertificateTable["CertificateTable (4)"]
        BaseRelocationTable["BaseRelocationTable (5)"]
        DebugTable["DebugTable (6)"]
        TlsTable["TlsTable (9)"]
        LoadConfigTable["LoadConfigTable (10)"]
        ImportAddressTable["ImportAddressTable (12)"]
    end
    
    subgraph "DataDirectory Entry"
        VirtualAddress["virtual_address: u32<br/>(RVA of data)"]
        Size["size: u32<br/>(Size in bytes)"]
    end
    
    DataDirs --> DirArray
    DirArray -.-> ExportTable
    DirArray -.-> ImportTable  
    DirArray -.-> ResourceTable
    DirArray -.-> ExceptionTable
    DirArray -.-> CertificateTable
    DirArray -.-> BaseRelocationTable
    DirArray -.-> DebugTable
    DirArray -.-> TlsTable
    DirArray -.-> LoadConfigTable
    DirArray -.-> ImportAddressTable
    
    ExportTable --> VirtualAddress
    ExportTable --> Size
```

**Data Directories Structure and Access Methods**

The library provides getter methods for each directory type:

```rust
// Example getter methods
pub fn get_import_table(&self) -> Option<&DataDirectory>
pub fn get_export_table(&self) -> Option<&DataDirectory> 
pub fn get_debug_table(&self) -> Option<&DataDirectory>
```

Empty directories (where both `virtual_address` and `size` are zero) are stored as `None` to distinguish them from valid directories.

Sources: [src/pe/data_directories.rs:1-149](), [src/pe/data_directories.rs:22-38](), [src/pe/data_directories.rs:89-149]()

## Header Integration in PE Parsing

The main `PE` struct coordinates all header components into a unified representation:

```mermaid
graph TD
    subgraph "PE Struct Integration"
        PEStruct["PE&lt;'a&gt;"]
        HeaderField["header: Header&lt;'a&gt;"]
        Sections["sections: Vec&lt;SectionTable&gt;"]
        Metadata["Binary metadata fields"]
    end
    
    subgraph "Header Field Contents"
        DosHeaderField["dos_header: DosHeader"]
        DosStubField["dos_stub: DosStub&lt;'a&gt;"]  
        CoffHeaderField["coff_header: CoffHeader"]
        OptionalHeaderField["optional_header: Option&lt;OptionalHeader&gt;"]
    end
    
    subgraph "Derived Information"
        Is64["is_64: bool"]
        Entry["entry: u32"]
        ImageBase["image_base: u64"]
        IsLib["is_lib: bool"]
    end
    
    PEStruct --> HeaderField
    PEStruct --> Sections
    PEStruct --> Metadata
    
    HeaderField --> DosHeaderField
    HeaderField --> DosStubField
    HeaderField --> CoffHeaderField
    HeaderField --> OptionalHeaderField
    
    Metadata --> Is64
    Metadata --> Entry
    Metadata --> ImageBase  
    Metadata --> IsLib
    
    OptionalHeaderField -.-> Is64
    OptionalHeaderField -.-> Entry
    OptionalHeaderField -.-> ImageBase
    CoffHeaderField -.-> IsLib
```

**PE Structure Integration**

The parsing process extracts key information from headers to populate convenient fields:

| Derived Field | Source | Purpose |
|---------------|--------|---------|
| `is_64` | `OptionalHeader.standard_fields.magic` | Detect 32-bit vs 64-bit |
| `entry` | `OptionalHeader.standard_fields.address_of_entry_point` | Entry point RVA |
| `image_base` | `OptionalHeader.windows_fields.image_base` | Preferred load address |
| `is_lib` | `CoffHeader.characteristics` | Detect DLL vs executable |

Sources: [src/pe/mod.rs:44-87](), [src/pe/header.rs:1045-1065](), [src/pe/mod.rs:124-159]()

---

# Page: PE Import and Export Tables

# PE Import and Export Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe/export.rs](src/pe/export.rs)
- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/import.rs](src/pe/import.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)
- [src/pe/utils.rs](src/pe/utils.rs)

</details>



This document describes the PE format's import and export table parsing infrastructure, which enables dynamic linking between PE binaries. Import tables specify which functions a binary needs from external DLLs, while export tables enumerate functions that a DLL exposes to other binaries. For information about PE headers and overall structure, see [5.1](#5.1). For section table handling, see [5.3](#5.3).

## Overview

The PE format uses import and export tables to implement dynamic linking, a two-level namespace system where binaries reference functions by both DLL name and symbol name (or ordinal). The import table lists all external dependencies, while the export table (present in DLLs) provides a directory of exposed symbols. Both tables rely heavily on Relative Virtual Addresses (RVAs) that must be translated to file offsets using section table information.

The parser provides:
- **Import parsing**: Extracting imported symbols and their source DLLs from Import Directory Entries
- **Export parsing**: Enumerating exported symbols, including forwarder chains to other DLLs
- **Architecture abstraction**: Unified handling of PE32 (32-bit) and PE32+ (64-bit) formats using the `Bitfield` trait
- **RVA translation**: Converting virtual addresses to file offsets using section tables
- **Permissive parsing**: Handling packed/malformed binaries gracefully

Sources: [src/pe/mod.rs:47-95](), [src/pe/import.rs:1-563](), [src/pe/export.rs:1-419]()

## Import Table Architecture

### Import Directory and Lookup Tables

The import table begins with an array of `ImportDirectoryEntry` structures, each describing imports from a single DLL. Each entry points to three key structures:

```mermaid
graph TB
    IDE["ImportDirectoryEntry<br/>(20 bytes)"]
    ILT["Import Lookup Table<br/>(ILT)"]
    IAT["Import Address Table<br/>(IAT)"]
    Names["DLL Name String"]
    Hints["Hint/Name Table<br/>Entries"]
    
    IDE -->|"import_lookup_table_rva"| ILT
    IDE -->|"import_address_table_rva"| IAT
    IDE -->|"name_rva"| Names
    ILT -->|"points to"| Hints
    IAT -->|"loader overwrites<br/>with function addresses"| IAT
    
    subgraph "ILT/IAT Entry Format"
        Bit["Bitfield (32/64-bit)<br/>Top bit = ordinal flag<br/>Lower bits = RVA or ordinal"]
    end
    
    ILT -.->|"each entry"| Bit
    IAT -.->|"each entry"| Bit
```

**Diagram: Import Table Structure and Relationships**

The `ImportDirectoryEntry` is a fixed 20-byte structure containing RVAs to the various tables. The parser checks two conditions: all fields zero (null entry marking end of array) and both `name_rva` and `import_address_table_rva` non-zero (valid entry).

The Import Lookup Table (ILT) contains an array of bitfields (32 or 64-bit) that either specify an ordinal number (when the high bit is set) or point to a Hint/Name Table Entry. The Import Address Table (IAT) has an identical structure before the binary is loaded; the Windows loader overwrites it with actual function addresses at runtime.

Sources: [src/pe/import.rs:240-268](), [src/pe/import.rs:17-21]()

### The Bitfield Trait: Unifying 32/64-bit Formats

To handle both PE32 and PE32+ formats with a single codebase, the parser defines a `Bitfield` trait that abstracts over `u32` and `u64`:

| Method | PE32 (u32) | PE32+ (u64) |
|--------|------------|-------------|
| `is_ordinal()` | Check bit 31 | Check bit 63 |
| `to_ordinal()` | Lower 16 bits | Lower 16 bits |
| `to_rva()` | Bits 0-30 | Bits 0-30 |
| `size_of()` | 4 bytes | 8 bytes |

The trait enables generic parsing functions like `SyntheticImportLookupTableEntry::parse<T: Bitfield>()` that work for both architectures. The PE parser dispatches to the correct variant based on the `is_64` flag determined from the optional header.

Sources: [src/pe/import.rs:22-71](), [src/pe/mod.rs:198-220]()

### Hint/Name Table Entries

When an import is by name (not ordinal), the bitfield points to a `HintNameTableEntry`:

```
struct HintNameTableEntry {
    hint: u16,           // Suggested ordinal (optimization)
    name: &str,          // Null-terminated ASCII string
}
```

The `hint` field provides the expected ordinal position in the export table, allowing the loader to perform a faster lookup. If the hint is incorrect, the loader falls back to a binary search by name. The parser validates bounds carefully to handle packed binaries where RVAs may point beyond file boundaries.

Sources: [src/pe/import.rs:73-112]()

### Synthetic Import Structures

The parser transforms the raw import tables into synthesized structures:

```mermaid
graph LR
    subgraph "Raw PE Structures"
        RawIDE["ImportDirectoryEntry[]"]
        RawILT["Import Lookup Table"]
        RawHints["Hint/Name Entries"]
    end
    
    subgraph "Synthesized Structures"
        SynIDE["SyntheticImportDirectoryEntry"]
        ImportData["ImportData"]
        Import["Import[]"]
    end
    
    RawIDE -->|"parse_with_opts"| SynIDE
    RawILT -->|"parse_with_opts"| SynIDE
    RawHints -->|"name resolution"| SynIDE
    SynIDE -->|"collected into"| ImportData
    ImportData -->|"flattened to"| Import
    
    SynIDE -.->|"contains:<br/>name, import_lookup_table,<br/>import_address_table"| SynIDE
    Import -.->|"contains:<br/>name, dll, ordinal,<br/>offset, rva, size"| Import
```

**Diagram: Import Parsing Pipeline from Raw to Synthetic Structures**

The `SyntheticImportDirectoryEntry` type combines an `ImportDirectoryEntry` with resolved names and parsed lookup tables. The top-level `ImportData` contains a vector of these entries, representing all DLLs imported by the binary. Finally, `Import::parse` flattens this into a simple vector of individual imports, each with its name, source DLL, and location information.

Sources: [src/pe/import.rs:270-396](), [src/pe/import.rs:399-508](), [src/pe/import.rs:510-562]()

## Export Table Architecture

### Export Directory and Associated Tables

The export table uses a more complex structure than imports, with four interconnected tables:

```mermaid
graph TB
    EDT["ExportDirectoryTable<br/>(40 bytes)"]
    EAT["Export Address Table<br/>(ExportRVA or ForwarderRVA)"]
    ENPT["Export Name Pointer Table<br/>(RVAs to names)"]
    EOT["Export Ordinal Table<br/>(Indices into EAT)"]
    Names["Name Strings"]
    
    EDT -->|"export_address_table_rva<br/>address_table_entries"| EAT
    EDT -->|"name_pointer_rva<br/>number_of_name_pointers"| ENPT
    EDT -->|"ordinal_table_rva"| EOT
    EDT -->|"name_rva"| DLLName["DLL Name"]
    
    ENPT -->|"each RVA"| Names
    EOT -->|"index = ordinal - ordinal_base"| EAT
    
    subgraph "Export Types"
        EAT -.->|"if RVA in export section"| Forwarder["ForwarderRVA<br/>Points to string like<br/>'KERNEL32.CreateFileW'"]
        EAT -.->|"otherwise"| Function["ExportRVA<br/>Points to function code"]
    end
```

**Diagram: Export Table Architecture and Lookups**

The `ExportDirectoryTable` is a 40-byte header containing metadata (timestamps, version) and RVAs to the three tables. The critical insight is the relationship between tables:
- **By ordinal**: `export_address_table[ordinal - ordinal_base]` gives the function RVA directly
- **By name**: Look up name in Name Pointer Table → get index `i` → use `export_ordinal_table[i]` as index into Address Table

Sources: [src/pe/export.rs:13-36](), [src/pe/export.rs:38-66]()

### Forwarders and Re-exports

When an Export Address Table entry's RVA falls within the export section itself (determined by comparing against the export data directory bounds), it's a forwarder rather than a function pointer. The RVA points to a string specifying the target:

| Format | Example | Meaning |
|--------|---------|---------|
| `DLL.Export` | `"KERNEL32.CreateFileW"` | Forward to named export |
| `DLL.#Ordinal` | `"MSVCRT.#42"` | Forward to ordinal |

The `Reexport` enum captures this distinction, allowing DLLs to re-export functions from other DLLs without implementing wrapper code.

Sources: [src/pe/export.rs:210-263](), [src/pe/export.rs:39-43]()

### Export Parsing Context

The parser uses a context structure to thread necessary information through the parsing pipeline:

```rust
struct ExportCtx<'a> {
    pub ptr: u32,                                    // RVA to name string
    pub idx: usize,                                  // Index in name pointer table
    pub sections: &'a [SectionTable],                // For RVA translation
    pub file_alignment: u32,                         // File alignment value
    pub addresses: &'a ExportAddressTable,           // All function RVAs
    pub ordinals: &'a ExportOrdinalTable,            // Name → Address mapping
    pub opts: ParseOptions,                          // Parsing options
}
```

This context enables the `Export` type to be parsed via scroll's `TryFromCtx` trait, looking up the ordinal from the name index, then resolving the RVA from the address table, and finally determining if it's a forwarder or regular export.

Sources: [src/pe/export.rs:281-290](), [src/pe/export.rs:292-368]()

## RVA Translation and Safe Parsing

### RVA to Offset Conversion

PE format addresses are Relative Virtual Addresses (RVAs) - offsets from the image base when loaded into memory. To parse file data, these must be translated to file offsets:

```mermaid
graph TD
    RVA["Input: RVA"]
    FindSection["find_offset()<br/>Iterate sections"]
    InSection{"is_in_section()?<br/>RVA in section's<br/>virtual range?"}
    CalcOffset["offset = section.pointer_to_raw_data +<br/>(rva - section.virtual_address)"]
    Return["Return: File Offset"]
    
    RVA --> FindSection
    FindSection --> InSection
    InSection -->|"Yes"| CalcOffset
    InSection -->|"No, try next"| FindSection
    CalcOffset --> Return
    InSection -->|"No sections match"| None["Return: None"]
    
    subgraph "section_read_size() calculation"
        Align["Handles misaligned pointers<br/>Rounds sizes to page boundaries<br/>Considers file_alignment"]
    end
    
    InSection -.-> Align
```

**Diagram: RVA to File Offset Translation Process**

The `find_offset()` function in `utils.rs` performs this translation by iterating sections and checking if the RVA falls within each section's virtual address range (adjusted for alignment). The `section_read_size()` helper handles complex corner cases like misaligned section pointers and size rounding.

Sources: [src/pe/utils.rs:75-86](), [src/pe/utils.rs:88-121](), [src/pe/utils.rs:27-73]()

### Safe Parsing for Packed Binaries

Packed or malformed binaries often have RVAs pointing beyond file boundaries. The `safe_try_name()` function provides robust handling:

```
safe_try_name() flow:
1. Attempt find_offset(rva) → returns Option<usize>
2. If None: Use permissive mode to return Ok(None) or propagate error
3. If Some(offset):
   a. Check offset < bytes.len()
   b. Attempt bytes.pread::<&str>(offset)
   c. On error: Use permissive mode to return Ok(None) or propagate error
4. Return Ok(Some(name)) on success
```

The `or_permissive_and_default()` extension trait method (from `Permissive` trait) allows graceful degradation when `parse_mode` is `ParseMode::Permissive`. This is critical for analyzing packed executables where import/export tables may be deliberately obfuscated.

Sources: [src/pe/utils.rs:150-198](), [src/pe/import.rs:104-108](), [src/pe/import.rs:306-307]()

## Parsing Flow and Integration

### Top-Level Parse Sequence

The main `PE::parse()` method orchestrates import and export parsing:

```mermaid
sequenceDiagram
    participant Main as PE::parse_with_opts()
    participant Header as Header::parse_with_opts()
    participant OptHdr as OptionalHeader
    participant ImpParse as ImportData::parse_with_opts()
    participant ExpParse as ExportData::parse_with_opts()
    participant Synth as Import::parse() / Export::parse()
    
    Main->>Header: Parse DOS, COFF, Optional headers
    Header-->>Main: Header with data_directories
    
    alt is_64 determined from optional header magic
        Main->>Main: Set is_64 flag (PE32 vs PE32+)
    end
    
    alt Import table present
        Main->>OptHdr: Get import_table DataDirectory
        OptHdr-->>Main: DataDirectory with RVA, size
        Main->>ImpParse: parse_with_opts<u64>() or parse_with_opts<u32>()
        ImpParse->>ImpParse: Parse ImportDirectoryEntry array
        ImpParse->>ImpParse: Parse ILT/IAT for each DLL
        ImpParse-->>Main: ImportData with all import info
        Main->>Synth: Import::parse() to flatten
        Synth-->>Main: Vec<Import> with per-symbol data
    end
    
    alt Export table present
        Main->>OptHdr: Get export_table DataDirectory
        OptHdr-->>Main: DataDirectory with RVA, size
        Main->>ExpParse: parse_with_opts()
        ExpParse->>ExpParse: Parse ExportDirectoryTable
        ExpParse->>ExpParse: Parse Address/Name/Ordinal tables
        ExpParse-->>Main: ExportData with all export info
        Main->>Synth: Export::parse() to synthesize
        Synth-->>Main: Vec<Export> with per-symbol data
    end
    
    Main->>Main: Collect unique library names
    Main-->>Main: PE struct with imports/exports
```

**Diagram: Import and Export Parsing Sequence in PE::parse_with_opts()**

The parser determines 32-bit vs 64-bit format from the optional header's magic value, then calls the appropriate type-parameterized parsing functions. The `is_64` flag stored in the PE struct guides subsequent operations.

Sources: [src/pe/mod.rs:97-228](), [src/pe/mod.rs:134-194](), [src/pe/mod.rs:196-229]()

### Data Structure Summary

The parsed PE struct exposes imports/exports through multiple fields:

| Field | Type | Purpose |
|-------|------|---------|
| `import_data` | `Option<ImportData>` | Raw import directory entries with lookup tables |
| `imports` | `Vec<Import>` | Flattened list of individual imported symbols |
| `libraries` | `Vec<&str>` | Deduplicated list of DLL names |
| `export_data` | `Option<ExportData>` | Raw export directory with address/name/ordinal tables |
| `exports` | `Vec<Export>` | Synthesized list of exported symbols |
| `name` | `Option<&str>` | DLL name from export table (if present) |

The dual representation (raw data structures + synthetic lists) allows both low-level inspection and convenient high-level analysis.

Sources: [src/pe/mod.rs:69-78](), [src/pe/mod.rs:119-228]()

### Error Handling and Permissive Mode

Import/export parsing extensively uses the `or_permissive_and_*` pattern for error handling:

```
// Strict mode: Propagate error immediately
result.or_permissive_and_value(
    false,                          // is_permissive = false
    "error message",
    default_value
)?

// Permissive mode: Log warning, use default, continue
result.or_permissive_and_value(
    true,                           // is_permissive = true
    "error message",
    default_value
)?
```

This allows parsing to continue even when encountering:
- RVAs pointing beyond file boundaries
- Malformed strings in hint/name entries
- Import directory entries with invalid fields
- Export forwarder strings that can't be parsed

Permissive mode is essential for malware analysis and reverse engineering workflows where binaries are often intentionally malformed.

Sources: [src/pe/import.rs:157-162](), [src/pe/import.rs:466-471](), [src/pe/export.rs:130-143]()

## Implementation Notes

### Bitfield Trait Design

The `Bitfield` trait is a key abstraction that unifies 32-bit and 64-bit import handling:

- Implemented for `u32` (PE32) and `u64` (PE32+)
- Constants like `IMPORT_BY_ORDINAL_32/64` and `IMPORT_RVA_MASK_32/64` encode format-specific bit layouts
- Generic functions use `T: Bitfield<'a>` to work with either size
- The trait extends common traits (`Into<u64>`, `LowerHex`, `Debug`, `TryFromCtx`) for integration with scroll parsing

This design avoids code duplication while maintaining type safety - the caller explicitly chooses `parse_with_opts::<u32>()` or `parse_with_opts::<u64>()` based on the PE format.

Sources: [src/pe/import.rs:22-71]()

### Circular Dependencies and Forward References

Export forwarders can create circular dependencies (DLL A forwards to DLL B, which forwards back to DLL A) or forward chains (A → B → C). The parser does not resolve these chains - it simply records the forwarder string. Resolving forward references requires loading multiple PE files and building a global symbol table, which is beyond the parser's scope.

Sources: [src/pe/export.rs:210-263]()

### Testing and Examples

The codebase includes tests for both well-formed and malformed import tables:
- `tests/bins/pe/well_formed_import.exe.bin`: Standard import table with named imports
- `tests/bins/pe/not_well_formed_import.exe.bin`: Edge case with ordinal-only imports
- `CORKAMI_POCS_PE_EXPORTSDATA_EXE`: Synthetic export table test data

These validate parsing logic, RVA translation, and ordinal handling.

Sources: [src/pe/import.rs:564-596](), [src/pe/export.rs:420-533]()

---

# Page: PE Sections and Data Directories

# PE Sections and Data Directories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe/debug.rs](src/pe/debug.rs)
- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)
- [src/pe/section_table.rs](src/pe/section_table.rs)

</details>



This document covers the parsing and handling of PE section tables and data directories. PE sections contain the actual code and data of a PE file, organized into named segments with specific attributes and permissions. Data directories provide pointers to important structures within sections, enabling the loader and analysis tools to locate imports, exports, resources, debug information, and other critical data.

For information about PE headers and overall file structure, see [PE Headers and Structure](#5.1). For import/export table parsing, see [PE Import and Export Tables](#5.2). For debug information handling, see [PE Debug and Security Information](#5.4).

## Section Table Structure

The `SectionTable` struct represents a PE section header, containing both the raw 40-byte header fields and resolved properties. Sections are parsed from the PE file following the COFF header and optional header.

**SectionTable Structure and Parsing Flow**

```mermaid
graph TB
    subgraph "SectionTable Fields"
        ST["SectionTable struct"]
        Name["name: [u8; 8]"]
        VSize["virtual_size: u32"]
        VAddr["virtual_address: u32"]
        RawSize["size_of_raw_data: u32"]
        RawPtr["pointer_to_raw_data: u32"]
        Chars["characteristics: u32"]
        RealName["real_name: Option&lt;String&gt;"]
    end
    
    subgraph "Parsing"
        Bytes["PE bytes"]
        Offset["&mut offset"]
        StringTableOff["string_table_offset"]
        
        Bytes --> Parse["SectionTable::parse_with_opts()"]
        Offset --> Parse
        StringTableOff --> Parse
        
        Parse --> ReadFields["Read 40-byte header"]
        ReadFields --> CheckName{"name[0] == b'/'?"}
        CheckName -->|Yes| ResolveIndirect["Resolve via string table"]
        CheckName -->|No| DirectName["Use direct name"]
        ResolveIndirect --> ST
        DirectName --> ST
    end
```

Sources: [src/pe/section_table.rs:10-23](), [src/pe/section_table.rs:72-100]()

## Section Name Resolution

PE sections support three naming schemes: direct 8-byte names, decimal string table offsets, and base64-encoded string table offsets.

**Section Name Encoding Schemes**

```mermaid
graph TB
    NameField["name: [u8; 8]"]
    
    NameField --> CheckSlash{"name[0] == b'/'?"}
    CheckSlash -->|No| Direct["Direct name<br/>null-terminated ASCII"]
    CheckSlash -->|Yes| Indirect["Indirect reference"]
    
    Indirect --> CheckSecond{"name[1]?"}
    CheckSecond -->|"b'/'"| Base64["Base64: '//AAAAAA'<br/>base64_decode_string_entry()"]
    CheckSecond -->|"digit"| Decimal["Decimal: '/123456'<br/>str::parse()"]
    
    Base64 --> Offset1["String table offset"]
    Decimal --> Offset1
    Offset1 --> Lookup["bytes.pread:&lt;&str&gt;(string_table_offset + idx)"]
    Lookup --> RealName["real_name: Option&lt;String&gt;"]
    
    Direct --> NameResult["Section name"]
    RealName --> NameResult
```

The `name_offset_with_opts()` method at [src/pe/section_table.rs:132-178]() parses the indirect reference, while `set_name_offset()` at [src/pe/section_table.rs:181-227]() encodes offsets for writing. The base64 decoding logic at [src/pe/section_table.rs:30-56]() implements LLVM-compatible string table encoding.

Sources: [src/pe/section_table.rs:132-178](), [src/pe/section_table.rs:181-227](), [src/pe/section_table.rs:30-56]()

## Section Data Access

The `data()` method extracts section content from the PE file, handling the distinction between on-disk size and in-memory size.

| Field | Description |
|-------|-------------|
| `pointer_to_raw_data` | File offset to section data |
| `size_of_raw_data` | Size of data on disk |
| `virtual_size` | Size when loaded in memory |

**Data Extraction Logic**

```mermaid
graph LR
    SectionTable["SectionTable"]
    PEBytes["pe_bytes: &[u8]"]
    
    SectionTable --> DataMethod["data()"]
    PEBytes --> DataMethod
    
    DataMethod --> Extract["Extract bytes<br/>section_start..section_end"]
    Extract --> CheckPadding{"virtual_size > size_of_raw_data?"}
    CheckPadding -->|No| Borrowed["Cow::Borrowed(&[u8])"]
    CheckPadding -->|Yes| ZeroPad["Zero-pad to virtual_size"]
    ZeroPad --> Owned["Cow::Owned(Vec&lt;u8&gt;)"]
    
    Borrowed --> Result["Result&lt;Option&lt;Cow&lt;[u8]&gt;&gt;&gt;"]
    Owned --> Result
```

The implementation at [src/pe/section_table.rs:102-126]() returns `Cow::Borrowed` when no padding is needed and `Cow::Owned` when zero-padding is required, avoiding unnecessary allocations.

Sources: [src/pe/section_table.rs:102-126]()

## Data Directories Structure

Data directories provide RVA pointers to important structures within the PE file. The `DataDirectories` struct in the optional header contains up to 16 directory entries, each specifying a virtual address and size for a particular data structure.

**Data Directory Architecture**

```mermaid
graph TB
    OptionalHeader["OptionalHeader"]
    DataDirs["data_directories: DataDirectories"]
    
    OptionalHeader --> DataDirs
    
    subgraph "DataDirectory Entries"
        DD["DataDirectory struct<br/>virtual_address: u32<br/>size: u32"]
        
        Export["export_table"]
        Import["import_table"]
        Resource["resource_table"]
        Exception["exception_table"]
        Certificate["certificate_table"]
        Relocation["base_relocation_table"]
        Debug["debug_table"]
        TLS["tls_table"]
        LoadConfig["load_config_table"]
        CLR["clr_runtime_header"]
    end
    
    DataDirs --> Export
    DataDirs --> Import
    DataDirs --> Resource
    DataDirs --> Exception
    DataDirs --> Certificate
    DataDirs --> Relocation
    DataDirs --> Debug
    DataDirs --> TLS
    DataDirs --> LoadConfig
    DataDirs --> CLR
```

Each data directory entry is accessed via getter methods like `get_export_table()`, `get_import_table()`, etc. The methods return `Option<&DataDirectory>` since not all directories are present in every PE file.

Sources: [src/pe/data_directories.rs](), [src/pe/optional_header.rs]()

## Data Directory Usage in PE::parse()

The `PE::parse()` method uses data directories to locate and parse various structures within the PE file. Each data directory is conditionally parsed based on its presence in the optional header.

**Data Directory Parsing Flow**

```mermaid
graph TB
    PE["PE::parse()"]
    OptHeader["optional_header"]
    DataDirs["data_directories"]
    Sections["sections"]
    FileAlign["file_alignment"]
    
    PE --> OptHeader
    OptHeader --> DataDirs
    
    subgraph "Directory Parsing"
        DataDirs --> CheckExport{"get_export_table()?"}
        CheckExport -->|Some| ExportParse["ExportData::parse_with_opts()"]
        ExportParse --> Exports["exports: Vec&lt;Export&gt;"]
        
        DataDirs --> CheckImport{"get_import_table()?"}
        CheckImport -->|Some| ImportParse["ImportData::parse_with_opts()"]
        ImportParse --> Imports["imports: Vec&lt;Import&gt;"]
        
        DataDirs --> CheckDebug{"get_debug_table()?"}
        CheckDebug -->|Some| DebugParse["DebugData::parse_with_opts()"]
        DebugParse --> DebugData["debug_data: Option&lt;DebugData&gt;"]
        
        DataDirs --> CheckResource{"get_resource_table()?"}
        CheckResource -->|Some| ResourceParse["ResourceData::parse_with_opts()"]
        ResourceParse --> ResourceData["resource_data: Option&lt;ResourceData&gt;"]
        
        DataDirs --> CheckCert{"get_certificate_table()?"}
        CheckCert -->|Some| CertParse["enumerate_certificates()"]
        CertParse --> Certs["certificates"]
    end
    
    Sections --> ExportParse
    Sections --> ImportParse
    Sections --> DebugParse
    Sections --> ResourceParse
    FileAlign --> ExportParse
    FileAlign --> ImportParse
    FileAlign --> DebugParse
    FileAlign --> ResourceParse
```

The parsing flow at [src/pe/mod.rs:175-378]() demonstrates how data directories bridge from the optional header to concrete data structures. Each parser uses `utils::find_offset()` to translate the data directory's `virtual_address` to a file offset using the section table.

Sources: [src/pe/mod.rs:175-378](), [src/pe/utils.rs]()

## Resource Parsing

Resources are stored in the `.rsrc` section and accessed via the resource data directory. The `ResourceData` struct provides parsed access to resource types, names, and data.

**Resource Directory Structure**

```mermaid
graph TB
    ResourceTable["resource_table DataDirectory"]
    
    ResourceTable --> Parse["ResourceData::parse_with_opts()"]
    Parse --> ResourceData["ResourceData&lt;'a&gt;"]
    
    subgraph "Resource Components"
        ResourceData --> VersionInfo["version_info: Option&lt;VersionInfo&gt;"]
        ResourceData --> RawData["Raw resource tree data"]
        
        VersionInfo --> StringFileInfo["StringFileInfo"]
        VersionInfo --> VarFileInfo["VarFileInfo"]
        
        StringFileInfo --> KeyValue["Key-value pairs<br/>ProductName, FileVersion, etc."]
    end
```

The resource parsing at [src/pe/mod.rs:367-377]() extracts version information commonly used for displaying file properties. The full resource tree structure is defined in [src/pe/resource.rs]().

Sources: [src/pe/mod.rs:367-377](), [src/pe/resource.rs]()

## Utility Methods

The `SectionTable` struct provides several utility methods for working with section data:

| Method | Purpose | Returns |
|--------|---------|---------|
| `data()` | Extract section content | `Result<Option<Cow<[u8]>>>` |
| `name()` | Get resolved section name | `Result<&str>` |
| `relocations()` | Get relocation entries | `Result<Relocations>` |
| `overlaps_with()` | Check for section overlap | `bool` |

The `overlaps_with()` method at [src/pe/section_table.rs:199-206]() is particularly useful for validating PE file integrity by detecting overlapping section ranges.

Sources: [src/pe/section_table.rs:87-111](), [src/pe/section_table.rs:185-190](), [src/pe/section_table.rs:192-196](), [src/pe/section_table.rs:199-206]()

---

# Page: PE Debug and Security Information

# PE Debug and Security Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe/debug.rs](src/pe/debug.rs)
- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)
- [src/pe/section_table.rs](src/pe/section_table.rs)

</details>



This page documents the parsing of debug information and security certificates in PE files. Debug information enables debugger integration and provides build metadata, while security certificates enable code signing verification. The implementation resides primarily in [src/pe/debug.rs]() and [src/pe/certificate_table.rs]().

## Overview

The PE debug information system parses the Debug Data Directory (typically at index 6 in the data directories array) and extracts multiple types of debug records. Each record type serves a specific purpose:

- **CodeView PDB 7.0/2.0**: Links to Program Database files for debugger symbol resolution
- **VCFeature**: Visual C++ compilation feature flags
- **POGO**: Profile-Guided Optimization metadata for performance analysis
- **Repro**: Reproducible build hashes for build verification
- **ExDllCharacteristics**: Extended security features (CET, CFI, hotpatching)

Security certificates are stored separately in the Certificate Table (typically at index 4), containing Authenticode signatures for code signing validation.

Sources: [src/pe/mod.rs:79-80](), [src/pe/debug.rs:1-11](), [src/pe/certificate_table.rs:1-8]()

## Core Data Structures

### DebugData Structure

The `DebugData<'a>` struct aggregates all parsed debug information from a PE or TE binary. It contains raw debug directory bytes and parsed specialized structures for each debug type.

**DebugData Type Hierarchy and Parsing Flow**

```mermaid
graph TB
    subgraph "DebugData Fields"
        DebugData["DebugData<'a>"]
        data["data: &'a [u8]<br/>Raw debug directory bytes"]
        rva_offset["rva_offset: u32<br/>TE fixup offset (0 for PE)"]
        
        subgraph "Parsed Debug Records"
            codeview_pdb70["codeview_pdb70_debug_info:<br/>Option<CodeviewPDB70DebugInfo<'a>>"]
            codeview_pdb20["codeview_pdb20_debug_info:<br/>Option<CodeviewPDB20DebugInfo<'a>>"]
            vcfeature["vcfeature_info:<br/>Option<VCFeatureInfo>"]
            ex_dll["ex_dll_characteristics_info:<br/>Option<ExDllCharacteristicsInfo>"]
            repro["repro_info:<br/>Option<ReproInfo<'a>>"]
            pogo["pogo_info:<br/>Option<POGOInfo<'a>>"]
        end
    end
    
    subgraph "Iterator"
        entries["entries() -> ImageDebugDirectoryIterator<'a>"]
        find_type["find_type(data_type: u32) -> Option<ImageDebugDirectory>"]
    end
    
    subgraph "Helper Methods"
        guid["guid() -> Option<[u8; 16]><br/>Extract PDB 7.0 GUID"]
    end
    
    DebugData --> data
    DebugData --> rva_offset
    DebugData --> codeview_pdb70
    DebugData --> codeview_pdb20
    DebugData --> vcfeature
    DebugData --> ex_dll
    DebugData --> repro
    DebugData --> pogo
    
    DebugData --> entries
    DebugData --> find_type
    DebugData --> guid
```

The `rva_offset` field enables TE binary support by adjusting RVAs during parsing. For standard PE files, this is always 0.

Sources: [src/pe/debug.rs:87-142](), [src/pe/debug.rs:252-268]()

### ImageDebugDirectory Structure

Each `ImageDebugDirectory` entry is a 28-byte (`IMAGE_DEBUG_DIRECTORY_SIZE`) structure identifying a specific debug record type and its location.

| Field | Type | Description |
|-------|------|-------------|
| `characteristics` | `u32` | Reserved, typically 0 |
| `time_date_stamp` | `u32` | Unix timestamp of debug data creation |
| `major_version` | `u16` | Debug data format major version |
| `minor_version` | `u16` | Debug data format minor version |
| `data_type` | `u32` | Debug type constant (e.g., `IMAGE_DEBUG_TYPE_CODEVIEW`) |
| `size_of_data` | `u32` | Size of debug data in bytes |
| `address_of_raw_data` | `u32` | RVA of debug data when loaded |
| `pointer_to_raw_data` | `u32` | File offset to debug data |

The `ImageDebugDirectoryIterator` parses these entries from the raw debug directory bytes, applying TE fixups if `rva_offset` is non-zero.

Sources: [src/pe/debug.rs:271-299](), [src/pe/debug.rs:13-14](), [src/pe/debug.rs:17-76]()

## Debug Type Constants

The PE format defines 21 debug directory entry types via `IMAGE_DEBUG_TYPE_*` constants. Goblin parses the most commonly used types.

| Constant | Value | Parsed | Description |
|----------|-------|--------|-------------|
| `IMAGE_DEBUG_TYPE_UNKNOWN` | 0 | No | Unknown debug data |
| `IMAGE_DEBUG_TYPE_COFF` | 1 | No | COFF debug information (deprecated) |
| `IMAGE_DEBUG_TYPE_CODEVIEW` | 2 | **Yes** | CodeView debug info (PDB files) |
| `IMAGE_DEBUG_TYPE_FPO` | 3 | No | Frame Pointer Omission data |
| `IMAGE_DEBUG_TYPE_MISC` | 4 | No | Miscellaneous debug information |
| `IMAGE_DEBUG_TYPE_EXCEPTION` | 5 | No | Exception handling information |
| `IMAGE_DEBUG_TYPE_FIXUP` | 6 | No | Relocation fixup information |
| `IMAGE_DEBUG_TYPE_OMAP_TO_SRC` | 7 | No | OMAP to source mapping |
| `IMAGE_DEBUG_TYPE_OMAP_FROM_SRC` | 8 | No | OMAP from source mapping |
| `IMAGE_DEBUG_TYPE_BORLAND` | 9 | No | Borland-specific debug info |
| `IMAGE_DEBUG_TYPE_RESERVED10` | 10 | No | Reserved (alias `IMAGE_DEBUG_TYPE_BBT`) |
| `IMAGE_DEBUG_TYPE_CLSID` | 11 | No | Class ID for debug data |
| `IMAGE_DEBUG_TYPE_VC_FEATURE` | 12 | **Yes** | Visual C++ feature flags |
| `IMAGE_DEBUG_TYPE_POGO` | 13 | **Yes** | Profile-Guided Optimization data |
| `IMAGE_DEBUG_TYPE_ILTCG` | 14 | No | Incremental Link Time Code Generation |
| `IMAGE_DEBUG_TYPE_MPX` | 15 | No | Memory Protection Extensions |
| `IMAGE_DEBUG_TYPE_REPRO` | 16 | **Yes** | Reproducible build hash |
| `IMAGE_DEBUG_TYPE_EMBEDDEDPORTABLEPDB` | 17 | No | Embedded Portable PDB (.NET) |
| `IMAGE_DEBUG_TYPE_SPGO` | 18 | No | Static Profile-Guided Optimization |
| `IMAGE_DEBUG_TYPE_PDBCHECKSUM` | 19 | No | PDB file checksum |
| `IMAGE_DEBUG_TYPE_EX_DLLCHARACTERISTICS` | 20 | **Yes** | Extended DLL security characteristics |
| `IMAGE_DEBUG_TYPE_PERFMAP` | 21 | No | Performance map for profiling |

Sources: [src/pe/debug.rs:301-346]()

## CodeView PDB Information

CodeView debug records link PE files to external Program Database (PDB) files containing symbol information for debuggers. Goblin supports two PDB formats distinguished by magic numbers.

### CodeView Format Detection

```mermaid
graph TB
    subgraph "CodeView Format Selection"
        IDD["ImageDebugDirectory<br/>data_type = IMAGE_DEBUG_TYPE_CODEVIEW"]
        
        magic_read["Read codeview_signature<br/>from pointer_to_raw_data offset"]
        
        subgraph "Magic Constants"
            PDB70_MAGIC["CODEVIEW_PDB70_MAGIC<br/>0x53445352 ('SDSR')"]
            PDB20_MAGIC["CODEVIEW_PDB20_MAGIC<br/>0x3031424E ('01BN')"]
            CV50_MAGIC["CODEVIEW_CV50_MAGIC<br/>0x3131424E ('11BN')"]
            CV41_MAGIC["CODEVIEW_CV41_MAGIC<br/>0x3930424E ('90BN')"]
        end
        
        parse_pdb70["Parse CodeviewPDB70DebugInfo<br/>Modern PDB format"]
        parse_pdb20["Parse CodeviewPDB20DebugInfo<br/>Legacy PDB format"]
        unsupported["Unsupported format<br/>return None"]
    end
    
    IDD --> magic_read
    magic_read --> PDB70_MAGIC
    magic_read --> PDB20_MAGIC
    magic_read --> CV50_MAGIC
    magic_read --> CV41_MAGIC
    
    PDB70_MAGIC --> parse_pdb70
    PDB20_MAGIC --> parse_pdb20
    CV50_MAGIC --> unsupported
    CV41_MAGIC --> unsupported
```

Sources: [src/pe/debug.rs:348-355](), [src/pe/debug.rs:367-421](), [src/pe/debug.rs:482-537]()

### CodeviewPDB70DebugInfo (RSDS Format)

Modern PDB 7.0 format used by Visual Studio 2005+ and contemporary toolchains. Structure layout:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0x00 | `codeview_signature` | `u32` | Must be `CODEVIEW_PDB70_MAGIC` (0x53445352) |
| 0x04 | `signature` | `[u8; 16]` | GUID uniquely identifying the PDB file |
| 0x14 | `age` | `u32` | Incremented on each PDB rebuild |
| 0x18 | `filename` | `&[u8]` | Null-terminated UTF-8 PDB path (variable length) |

The GUID and age together uniquely identify the exact PDB version. The `DebugData::guid()` method extracts this GUID directly.

Sources: [src/pe/debug.rs:358-421](), [src/pe/debug.rs:252-255]()

### CodeviewPDB20DebugInfo (NB10 Format)

Legacy PDB 2.0 format from Visual C++ 6.0 era. Structure layout:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0x00 | `codeview_signature` | `u32` | Must be `CODEVIEW_PDB20_MAGIC` (0x3031424E) |
| 0x04 | `codeview_offset` | `u32` | Offset to additional CodeView info (typically 0) |
| 0x08 | `signature` | `u32` | 32-bit timestamp/signature for PDB matching |
| 0x0C | `age` | `u32` | Incremented on each PDB rebuild |
| 0x10 | `filename` | `&[u8]` | Null-terminated PDB path (variable length) |

Sources: [src/pe/debug.rs:472-537]()

## Other Debug Information Types

### VCFeatureInfo

The `VCFeatureInfo` struct records which Visual C++ compilation features were enabled. Structure layout:

| Field | Type | Description |
|-------|------|-------------|
| `pre_vc_plusplus_count` | `u32` | Count of pre-VC++ compiled objects |
| `c_and_cplusplus_count` | `u32` | Count of C/C++ compiled objects |
| `guard_stack_count` | `u32` | Count of objects with stack guard checks |
| `sdl_count` | `u32` | Count of objects compiled with SDL checks |
| `guard_count` | `u32` | Count of objects with Control Flow Guard |

This information aids in security analysis by identifying which mitigations were enabled during compilation.

Sources: [src/pe/debug.rs:424-468]()

### ReproInfo (Reproducible Builds)

The `ReproInfo` enum represents reproducible build hashes, stored differently by MSVC and Clang/LLD:

```rust
pub enum ReproInfo<'a> {
    TimeDateStamp(u32),              // Clang/LLD: hash in time_date_stamp
    Buffer {
        length: u32,                  // MSVC: hash length (typically 32)
        buffer: &'a [u8],             // MSVC: actual hash bytes
    }
}
```

- **Clang/LLD**: No raw data; `ImageDebugDirectory::time_date_stamp` acts as the hash
- **MSVC**: 32-byte hash stored in raw data with a 4-byte length prefix

Sources: [src/pe/debug.rs:540-595]()

### ExDllCharacteristicsInfo

Extended DLL characteristics provide security feature flags beyond the standard `DllCharacteristics` field in the optional header. Structure:

```rust
pub struct ExDllCharacteristicsInfo {
    pub characteristics_ex: u32,  // Bitmask of IMAGE_DLLCHARACTERISTICS_EX_* flags
}
```

**Extended Characteristics Flags**

| Flag Constant | Value | Description |
|---------------|-------|-------------|
| `IMAGE_DLLCHARACTERISTICS_EX_CET_COMPAT` | 0x1 | Control-flow Enforcement Technology enabled |
| `IMAGE_DLLCHARACTERISTICS_EX_CET_COMPAT_STRICT_MODE` | 0x2 | CET strict mode enforcement |
| `IMAGE_DLLCHARACTERISTICS_EX_CET_SET_CONTEXT_IP_VALIDATION_RELAXED_MODE` | 0x4 | Relaxed context IP validation under CET |
| `IMAGE_DLLCHARACTERISTICS_EX_CET_DYNAMIC_APIS_ALLOW_IN_PROC_ONLY` | 0x8 | Restrict dynamic APIs to in-process only |
| `IMAGE_DLLCHARACTERISTICS_EX_CET_RESERVED_1` | 0x10 | Reserved for future CET features |
| `IMAGE_DLLCHARACTERISTICS_EX_CET_RESERVED_2` | 0x20 | Reserved for future CET features |
| `IMAGE_DLLCHARACTERISTICS_EX_FORWARD_CFI_COMPAT` | 0x40 | Forward Control Flow Integrity compatible |
| `IMAGE_DLLCHARACTERISTICS_EX_HOTPATCH_COMPATIBLE` | 0x80 | Supports runtime hotpatching |

Sources: [src/pe/debug.rs:598-675]()

### POGOInfo (Profile-Guided Optimization)

POGO data records compiler optimizations based on runtime profiling. The `POGOInfo` struct contains a signature and raw entry data.

**POGOInfo Structure and Entry Iteration**

```mermaid
graph TB
    subgraph "POGOInfo Parsing"
        POGOInfo["POGOInfo<'a>"]
        signature["signature: u32<br/>LTCG or PGU"]
        data["data: &'a [u8]<br/>Raw entries without signature"]
        
        subgraph "Signatures"
            LTCG["IMAGE_DEBUG_POGO_SIGNATURE_LTCG<br/>0x4C544347 ('LTCG')"]
            PGU["IMAGE_DEBUG_POGO_SIGNATURE_PGU<br/>0x50475500 ('PGU\0')"]
        end
        
        entries_iter["entries() -> POGOEntryIterator<'a>"]
        
        subgraph "POGOInfoEntry Layout"
            entry_rva["rva: u32<br/>Section RVA"]
            entry_size["size: u32<br/>Section size"]
            entry_name["name: &'a [u8]<br/>Null-terminated section name<br/>4-byte aligned"]
        end
    end
    
    POGOInfo --> signature
    POGOInfo --> data
    signature --> LTCG
    signature --> PGU
    
    POGOInfo --> entries_iter
    entries_iter --> entry_rva
    entries_iter --> entry_size
    entries_iter --> entry_name
```

Each `POGOInfoEntry` describes an optimized section. The iterator parses the variable-length entries, each consisting of:
1. RVA (4 bytes)
2. Size (4 bytes)
3. Null-terminated name (variable length, rounded up to 4-byte alignment)

Sources: [src/pe/debug.rs:678-851](), [src/pe/debug.rs:722-733]()

## Certificate Table

The PE certificate table (also called the Security Directory) stores Authenticode digital signatures for code signing verification. Unlike other data directories, certificate data is not mapped into memory and uses file offsets instead of RVAs.

### AttributeCertificate Structure

```mermaid
graph TB
    subgraph "Certificate Table Components"
        CertDirTable["CertificateDirectoryTable<br/>type alias: Vec<AttributeCertificate<'a>>"]
        
        subgraph "AttributeCertificate<'a>"
            length["length: u32<br/>Total cert size including header"]
            revision["revision: AttributeCertificateRevision<br/>Format version"]
            cert_type["certificate_type: AttributeCertificateType<br/>Certificate format"]
            certificate["certificate: &'a [u8]<br/>Raw certificate data"]
        end
        
        subgraph "AttributeCertificateRevision"
            rev1["Revision1_0 = 0x0100<br/>WIN_CERT_REVISION_1_0"]
            rev2["Revision2_0 = 0x0200<br/>WIN_CERT_REVISION_2_0"]
        end
        
        subgraph "AttributeCertificateType"
            x509["X509 = 0x0001<br/>X.509 certificate"]
            pkcs["PkcsSignedData = 0x0002<br/>PKCS#7 SignedData<br/>(Authenticode)"]
            reserved["Reserved1 = 0x0003"]
            ts_stack["TsStackSigned = 0x0004<br/>Terminal Server Protocol"]
        end
        
        enumerate["enumerate_certificates()<br/>Parse from file offset"]
    end
    
    CertDirTable --> length
    CertDirTable --> revision
    CertDirTable --> cert_type
    CertDirTable --> certificate
    
    revision --> rev1
    revision --> rev2
    
    cert_type --> x509
    cert_type --> pkcs
    cert_type --> reserved
    cert_type --> ts_stack
    
    enumerate --> CertDirTable
```

The most common type is `PkcsSignedData` (0x0002), representing PKCS#7 SignedData structures used by Authenticode. The `certificate` field contains the complete encoded certificate data.

Sources: [src/pe/certificate_table.rs:13-78](), [src/pe/certificate_table.rs:80-131](), [src/pe/certificate_table.rs:133-188]()

### Certificate Table Parsing

The `enumerate_certificates()` function parses certificates from the file:

```rust
pub fn enumerate_certificates<'a>(
    bytes: &'a [u8],
    certificate_table_offset: u32,  // File offset (not RVA!)
    certificate_table_size: u32,
) -> error::Result<CertificateDirectoryTable<'a>>
```

Certificates are 8-byte aligned in the file. The parser iterates through the certificate table, reading each certificate's length field to determine the next certificate's offset.

**Important**: The Certificate Table uses file offsets directly, not RVAs. The `virtual_address` field in the Certificate Table data directory entry is actually a file offset.

Sources: [src/pe/certificate_table.rs:155-188](), [src/pe/mod.rs:341-365]()

## Debug Parsing Process

### Main Parsing Entry Point

The `DebugData::parse_with_opts_and_fixup()` method orchestrates debug information extraction:

```mermaid
sequenceDiagram
    participant PE as "PE::parse_with_opts()"
    participant DD as "DebugData::parse_with_opts_and_fixup()"
    participant Utils as "utils::find_offset()"
    participant Iter as "ImageDebugDirectoryIterator"
    participant Parsers as "Type-specific parsers"
    
    PE->>PE: Parse optional header
    PE->>PE: Get debug table data directory
    PE->>DD: parse_with_opts_and_fixup(bytes, dd, sections, ...)
    
    DD->>Utils: find_offset(dd.virtual_address, sections, file_alignment)
    Utils-->>DD: file_offset
    
    DD->>DD: Validate offset + size bounds
    DD->>DD: Extract data slice
    DD->>Iter: Create ImageDebugDirectoryIterator
    
    loop For each debug type
        DD->>Iter: find_type(IMAGE_DEBUG_TYPE_*)
        Iter-->>DD: Option<ImageDebugDirectory>
        
        alt Debug entry found
            DD->>Parsers: TypeDebugInfo::parse_with_opts(bytes, idd, opts)
            Parsers-->>DD: Parsed debug info
        end
    end
    
    DD-->>PE: DebugData with all parsed info
    PE->>PE: Store in PE.debug_data field
```

Sources: [src/pe/debug.rs:169-249](), [src/pe/mod.rs:231-243]()

### Parse Options

The `ParseOptions` struct controls debug parsing behavior:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `resolve_rva` | `bool` | `true` | Use `pointer_to_raw_data` (true) or `address_of_raw_data` (false) |
| `parse_attribute_certificates` | `bool` | `true` | Whether to parse certificate table |
| `parse_tls_data` | `bool` | `true` | Whether to parse TLS directory |
| `parse_mode` | `ParseMode` | `Strict` | `Strict` errors on malformed data, `Permissive` continues |

For standard PE files, `resolve_rva` is true and `pointer_to_raw_data` is used. For TE binaries, `resolve_rva` is false and `address_of_raw_data` is used with RVA fixups.

Sources: [src/pe/options.rs:3-46](), [src/pe/debug.rs:170-176]()

### TE Binary Support

Terse Executable (TE) binaries require RVA adjustment because the TE header strips portions of the PE header. The `rva_offset` parameter compensates:

```rust
pub fn parse_with_opts_and_fixup(
    bytes: &'a [u8],
    dd: data_directories::DataDirectory,
    sections: &[section_table::SectionTable],
    file_alignment: u32,
    opts: &options::ParseOptions,
    rva_offset: u32,  // Non-zero for TE, zero for PE
) -> error::Result<Self>
```

The iterator applies fixups when reading debug directory entries:

```rust
let idd = ImageDebugDirectory {
    address_of_raw_data: func.address_of_raw_data.wrapping_sub(self.rva_offset),
    pointer_to_raw_data: func.pointer_to_raw_data.wrapping_sub(self.rva_offset),
    ..func
};
```

Sources: [src/pe/debug.rs:170-213](), [src/pe/debug.rs:42-58](), [src/pe/mod.rs:638-647]()

## Parsing and Usage Patterns

The `DebugData::parse_with_opts_and_fixup()` method serves as the main entry point for debug information extraction, supporting both regular PE files and Terse Executable (TE) binaries with RVA fixups.

```mermaid
sequenceDiagram
    participant Client
    participant DebugData
    participant ImageDebugDirectoryIterator  
    participant SpecificParsers as "Specific Debug Parsers"
    
    Client->>DebugData: parse_with_opts_and_fixup()
    DebugData->>DebugData: find_offset() for debug directory
    DebugData->>ImageDebugDirectoryIterator: create iterator
    
    loop For each debug type
        DebugData->>ImageDebugDirectoryIterator: find_type(debug_type)
        ImageDebugDirectoryIterator-->>DebugData: ImageDebugDirectory or None
        
        alt Debug type found
            DebugData->>SpecificParsers: parse_with_opts()
            SpecificParsers-->>DebugData: parsed debug info
        end
    end
    
    DebugData-->>Client: DebugData with all parsed info
```

The system handles various error conditions including malformed debug directories, invalid offsets, and corrupted debug data through the comprehensive error handling in `crate::error`.

Sources: [src/pe/debug.rs:169-233](), [src/pe/debug.rs:78-84](), [src/pe/debug.rs:240-251]()

---

# Page: Mach-O Format Support

# Mach-O Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mach/mod.rs](src/mach/mod.rs)
- [src/mach/segment.rs](src/mach/segment.rs)

</details>



This document covers goblin's comprehensive support for parsing Mach-O (Mach Object) binaries, the native executable format for macOS, iOS, and other Apple platforms. Mach-O support includes both single-architecture binaries and fat (universal) binaries containing multiple architectures.

For detailed information about Mach-O headers and load commands, see [Mach-O Headers and Load Commands](#6.1). For symbol tables and dynamic linking specifics, see [Mach-O Symbols and Dynamic Linking](#6.2).

## Overview

Goblin provides zero-copy, endian-aware parsing of Mach-O binaries supporting both 32-bit and 64-bit architectures. The implementation handles fat binaries (multi-architecture containers), regular Mach-O binaries, and provides unified access to headers, load commands, segments, sections, symbols, and dynamic linking information.

The Mach-O parser integrates with goblin's unified binary detection system and supports feature-based compilation for different target environments, including `no_std` contexts.

## Main Parsing Interface

The primary entry point for Mach-O parsing is the `Mach::parse()` method, which automatically detects and handles both fat binaries and regular Mach-O binaries.

### Mach-O Parsing Flow

```mermaid
flowchart TD
    Input["Raw Binary Bytes"] --> MagicCheck["peek() Magic Detection"]
    
    MagicCheck --> FatMagic{{"FAT_MAGIC?"}}
    MagicCheck --> MachMagic{{"MH_MAGIC variants?"}}
    
    FatMagic -->|Yes| CreateFat["MultiArch::new()"]
    MachMagic -->|Yes| CreateBinary["MachO::parse()"]
    
    CreateFat --> MachFat["Mach::Fat(MultiArch)"]
    CreateBinary --> MachBinary["Mach::Binary(MachO)"]
    
    MachFat --> FatIteration["Fat Architecture Iteration"]
    MachBinary --> DirectAccess["Direct Binary Access"]
    
    FatIteration --> IndividualArch["SingleArch extraction"]
    IndividualArch --> ArchMacho["SingleArch::MachO"]
    IndividualArch --> ArchArchive["SingleArch::Archive"]
    
    subgraph "MachO Parsing Details"
        CreateBinary --> ParseHeader["parse_magic_and_ctx()"]
        ParseHeader --> LoadCommands["Load Command Parsing"]
        LoadCommands --> Segments["Segment Parsing"]
        LoadCommands --> Symbols["Symbol Table Parsing"]
        LoadCommands --> DynamicInfo["Dynamic Linking Info"]
    end
    
    subgraph "Fat Binary Processing"
        CreateFat --> FatHeader["FatHeader parsing"]
        FatHeader --> ArchHeaders["FatArch headers"]
        ArchHeaders --> ArchExtraction["Individual binary extraction"]
    end
```

Sources: [src/mach/mod.rs:536-565](), [src/mach/mod.rs:547-564](), [src/mach/fat.rs:38-59]()

### Core Data Structures

The Mach-O implementation uses several key data structures that mirror the binary format layout:

```mermaid
classDiagram
    class Mach {
        <<enumeration>>
        +Fat(MultiArch)
        +Binary(MachO)
        +parse(bytes) Mach
    }
    
    class MultiArch {
        -data: &[u8]
        -narches: usize
        +new(bytes) MultiArch
        +get(index) SingleArch
        +iter_arches() FatArchIterator
        +find_cputype(cputype) Option~FatArch~
    }
    
    class MachO {
        +header: Header
        +load_commands: Vec~LoadCommand~
        +segments: Segments
        +symbols: Option~Symbols~
        +libs: Vec~&str~
        +entry: u64
        +parse(bytes, offset) MachO
        +exports() Vec~Export~
        +imports() Vec~Import~
    }
    
    class SingleArch {
        <<enumeration>>
        +MachO(MachO)
        +Archive(Archive)
    }
    
    class Header {
        +magic: u32
        +cputype: u32
        +cpusubtype: u32
        +filetype: u32
        +ncmds: usize
        +flags: u32
    }
    
    class FatArch {
        +cputype: u32
        +cpusubtype: u32
        +offset: u32
        +size: u32
        +slice(bytes) &[u8]
    }
    
    Mach --> MultiArch : contains
    Mach --> MachO : contains
    MultiArch --> SingleArch : yields
    SingleArch --> MachO : contains
    MachO --> Header : has
    MultiArch --> FatArch : manages
```

Sources: [src/mach/mod.rs:56-84](), [src/mach/mod.rs:317-322](), [src/mach/mod.rs:525-532](), [src/mach/header.rs:234-248]()

## Fat Binary Support

Fat binaries are multi-architecture containers that can hold multiple Mach-O binaries or archives for different CPU architectures. The `MultiArch` struct provides iteration and architecture-specific extraction capabilities.

### Fat Binary Architecture

```mermaid
graph TB
    subgraph "Fat Binary Structure"
        FatHeader["FatHeader<br/>magic: FAT_MAGIC<br/>nfat_arch: u32"]
        FatArch1["FatArch[0]<br/>cputype: CPU_TYPE_X86_64<br/>offset, size, align"]
        FatArch2["FatArch[1]<br/>cputype: CPU_TYPE_ARM64<br/>offset, size, align"]
        FatArchN["FatArch[n-1]<br/>additional architectures"]
        
        Binary1["x86_64 Mach-O Binary<br/>or Archive"]
        Binary2["ARM64 Mach-O Binary<br/>or Archive"]
        BinaryN["Additional Binaries"]
    end
    
    FatHeader --> FatArch1
    FatHeader --> FatArch2  
    FatHeader --> FatArchN
    
    FatArch1 -.-> Binary1
    FatArch2 -.-> Binary2
    FatArchN -.-> BinaryN
    
    subgraph "MultiArch Operations"
        GetArch["get(index) -> SingleArch"]
        FindCpu["find_cputype(cpu) -> FatArch"]
        IterArch["into_iter() -> SingleArchIterator"]
    end
```

Sources: [src/mach/fat.rs:17-26](), [src/mach/fat.rs:61-75](), [src/mach/mod.rs:447-513]()

## Magic Number Detection and Context

The Mach-O parser uses magic number detection to determine binary type, architecture width, and endianness. The `parse_magic_and_ctx()` function creates appropriate parsing contexts.

| Magic Number | Constant | Description | Context |
|-------------|----------|-------------|---------|
| `0xfeedface` | `MH_MAGIC` | 32-bit Mach-O, native endian | Little container, native endian |
| `0xcefaedfe` | `MH_CIGAM` | 32-bit Mach-O, swapped endian | Little container, swapped endian |
| `0xfeedfacf` | `MH_MAGIC_64` | 64-bit Mach-O, native endian | Big container, native endian |
| `0xcffaedfe` | `MH_CIGAM_64` | 64-bit Mach-O, swapped endian | Big container, swapped endian |
| `0xcafebabe` | `FAT_MAGIC` | Fat binary header | Big endian processing |

Sources: [src/mach/header.rs:113-117](), [src/mach/mod.rs:32-53](), [src/mach/fat.rs:14-15]()

## Architecture and CPU Type Support

The Mach-O implementation supports extensive CPU type identification and architecture-specific processing through the constants module:

### Supported Architectures

```mermaid
graph LR
    subgraph "CPU Types"
        ARM["CPU_TYPE_ARM<br/>32-bit ARM"]
        ARM64["CPU_TYPE_ARM64<br/>64-bit ARM"]
        X86["CPU_TYPE_X86<br/>32-bit Intel"]
        X86_64["CPU_TYPE_X86_64<br/>64-bit Intel"]
        PPC["CPU_TYPE_POWERPC<br/>32-bit PowerPC"]
        PPC64["CPU_TYPE_POWERPC64<br/>64-bit PowerPC"]
    end
    
    subgraph "Subtype Examples"
        ARMV7["CPU_SUBTYPE_ARM_V7"]
        ARM64V8["CPU_SUBTYPE_ARM64_V8"]
        I386_ALL["CPU_SUBTYPE_I386_ALL"]
        X86_64_ALL["CPU_SUBTYPE_X86_64_ALL"]
    end
    
    ARM --> ARMV7
    ARM64 --> ARM64V8
    X86 --> I386_ALL
    X86_64 --> X86_64_ALL
    
    subgraph "Architecture Detection"
        GetArchName["get_arch_name_from_types()"]
        GetArchFlag["get_arch_from_flag()"]
    end
```

Sources: [src/mach/constants.rs:200-456](), [src/mach/header.rs:331-342]()

## Parsing Process and Load Commands

The `MachO::parse()` method implements a comprehensive parsing process that handles headers, load commands, and various binary sections:

### Load Command Processing Flow

```mermaid
flowchart TD
    StartParse["MachO::parse(bytes, offset)"] --> MagicCtx["parse_magic_and_ctx()"]
    MagicCtx --> HeaderParse["Header parsing"]
    HeaderParse --> ValidateHeader["Validate ncmds and sizeofcmds"]
    
    ValidateHeader --> LoadCmdLoop["Load Command Loop<br/>for i in 0..ncmds"]
    
    LoadCmdLoop --> ParseCmd["LoadCommand::parse()"]
    ParseCmd --> CmdVariant{"Command Type"}
    
    CmdVariant -->|"LC_SEGMENT*"| SegmentCmd["Segment Command<br/>segments.push()"]
    CmdVariant -->|"LC_SYMTAB"| SymtabCmd["Symbol Table<br/>symbols::Symbols::parse()"]
    CmdVariant -->|"LC_LOAD_DYLIB"| DylibCmd["Dynamic Library<br/>libs.push()"]
    CmdVariant -->|"LC_RPATH"| RpathCmd["Runtime Path<br/>rpaths.push()"]
    CmdVariant -->|"LC_DYLD_INFO*"| DyldInfoCmd["Dynamic Linker Info<br/>exports, imports setup"]
    CmdVariant -->|"LC_MAIN"| MainCmd["Entry Point<br/>main_entry_offset"]
    CmdVariant -->|"LC_UNIXTHREAD"| ThreadCmd["Thread Command<br/>unixthread_entry_address"]
    CmdVariant -->|Other| OtherCmd["Other Commands"]
    
    SegmentCmd --> CmdComplete
    SymtabCmd --> CmdComplete
    DylibCmd --> CmdComplete
    RpathCmd --> CmdComplete
    DyldInfoCmd --> CmdComplete
    MainCmd --> CmdComplete
    ThreadCmd --> CmdComplete
    OtherCmd --> CmdComplete
    
    CmdComplete --> MoreCmds{"More Commands?"}
    MoreCmds -->|Yes| LoadCmdLoop
    MoreCmds -->|No| EntryCalc["Calculate Entry Point"]
    
    EntryCalc --> BuildMacho["Construct MachO struct"]
```

Sources: [src/mach/mod.rs:160-314](), [src/mach/load_command.rs:192-271]()

## Feature Support and Compilation

Mach-O parsing supports feature-based compilation allowing selective inclusion of functionality:

| Feature | Dependencies | Description |
|---------|-------------|-------------|
| `mach32` | `alloc`, `endian_fd` | 32-bit Mach-O support |
| `mach64` | `alloc`, `endian_fd` | 64-bit Mach-O support |
| `endian_fd` | `alloc` | Foreign endianness support |
| `std` | - | Standard library features |
| `alloc` | - | Heap allocation support |

The implementation uses conditional compilation to enable different levels of functionality based on target environment requirements.

Sources: [src/mach/mod.rs:1-12](), [src/mach/header.rs:1-11]()

## Error Handling

The Mach-O parser implements comprehensive error handling for malformed binaries, with support for both strict and lossy parsing modes:

- **Strict Mode**: `parse()` - Fails on any parsing error
- **Lossy Mode**: `parse_lossy()` - Continues parsing despite some errors, useful for analyzing corrupted binaries

Error conditions include invalid magic numbers, buffer overruns, malformed load commands, and invalid section data.

Sources: [src/mach/mod.rs:149-157](), [src/mach/segment.rs:470-490]()

---

# Page: Mach-O Headers and Fat Binaries

# Mach-O Headers and Fat Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mach/constants.rs](src/mach/constants.rs)
- [src/mach/fat.rs](src/mach/fat.rs)
- [src/mach/header.rs](src/mach/header.rs)
- [src/mach/mod.rs](src/mach/mod.rs)
- [src/mach/segment.rs](src/mach/segment.rs)

</details>



This document covers the Mach-O header structures and fat (universal) multi-architecture binary format. It details how goblin identifies Mach-O binaries through magic numbers, detects endianness, interprets CPU architecture information, and handles multi-architecture containers.

For information about load commands and segments, see page 6.2. For details about Mach-O symbols and dynamic linking, see page 6.3.

## Mach-O Header Structure

Every Mach-O binary begins with a header that identifies the binary format, architecture, file type, and provides metadata about subsequent load commands. Goblin provides three header representations: architecture-specific structs (`Header32`, `Header64`) that match the binary layout exactly, and a unified `Header` struct that abstracts over the differences.

### Architecture-Specific Headers

Goblin defines separate header structures for 32-bit and 64-bit Mach-O binaries:

**Header32 Structure (32-bit binaries)**

The `Header32` struct is marked `#[repr(C)]` and uses `scroll` derive macros for zero-copy parsing. It occupies exactly 28 bytes (`SIZEOF_HEADER_32`).

**Header64 Structure (64-bit binaries)**

The `Header64` struct has an additional `reserved` field and occupies 32 bytes (`SIZEOF_HEADER_64`). Both structures are validated as POD types using the `plain` crate.

**Unified Header Structure**

The generic `Header` struct uses larger integer types (`usize` for `ncmds`, `u64` for addresses) to accommodate both architectures. Conversion between the specific and generic forms is handled through `From` trait implementations.

Sources: [src/mach/header.rs:163-230](), [src/mach/header.rs:232-322]()

### Header Fields

All Mach-O headers contain the following fields:

| Field | Purpose | Type | Notes |
|-------|---------|------|-------|
| `magic` | Format identifier and endianness | `u32` | Determines 32/64-bit and byte order |
| `cputype` | Target CPU architecture | `u32` | See CPU Types section |
| `cpusubtype` | CPU variant and capabilities | `u32` | Lower 24 bits = subtype, upper 8 bits = caps |
| `filetype` | Binary type | `u32` | MH_EXECUTE, MH_DYLIB, etc. |
| `ncmds` | Number of load commands | `u32` | Count of commands following header |
| `sizeofcmds` | Total size of load commands | `u32` | In bytes |
| `flags` | Binary behavior flags | `u32` | MH_PIE, MH_TWOLEVEL, etc. |
| `reserved` | Reserved field | `u32` | Only in 64-bit headers |

The `Header` struct provides accessor methods that properly interpret these fields: `cputype()` returns the raw CPU type, `cpusubtype()` masks out the capability bits, and `cpu_caps()` extracts just the capability flags.

Sources: [src/mach/header.rs:166-181](), [src/mach/header.rs:200-216](), [src/mach/header.rs:324-342]()

### File Types

The `filetype` field identifies the binary's purpose:

| Constant | Value | Description |
|----------|-------|-------------|
| `MH_OBJECT` | 0x1 | Relocatable object file |
| `MH_EXECUTE` | 0x2 | Demand paged executable |
| `MH_DYLIB` | 0x6 | Dynamically bound shared library |
| `MH_DYLINKER` | 0x7 | Dynamic link editor |
| `MH_BUNDLE` | 0x8 | Dynamically bound bundle |
| `MH_DSYM` | 0xa | Companion file with debug sections |
| `MH_KEXT_BUNDLE` | 0xb | Kernel extension bundle |

The `filetype_to_str()` function converts these constants to string names.

Sources: [src/mach/header.rs:119-161]()

### Header Flags

The `flags` field is a bitmask controlling binary behavior:

| Flag | Value | Description |
|------|-------|-------------|
| `MH_PIE` | 0x00200000 | Position-independent executable |
| `MH_TWOLEVEL` | 0x80 | Two-level namespace bindings |
| `MH_DYLDLINK` | 0x4 | Input for dynamic linker |
| `MH_BINDATLOAD` | 0x8 | Bind undefined references at load |
| `MH_SUBSECTIONS_VIA_SYMBOLS` | 0x2000 | Safe to divide sections via symbols |
| `MH_WEAK_DEFINES` | 0x8000 | Contains external weak symbols |
| `MH_ALLOW_STACK_EXECUTION` | 0x20000 | Allow stack execution |
| `MH_NO_HEAP_EXECUTION` | 0x01000000 | Non-executable heap |

The `flag_to_str()` function provides human-readable names for flag constants.

Sources: [src/mach/header.rs:13-110]()

## Magic Numbers and Endianness Detection

Mach-O binaries use magic numbers as the first four bytes to identify format and byte order. Goblin's `parse_magic_and_ctx()` function reads this magic number and constructs a parsing context.

### Magic Number Constants

```mermaid
graph LR
    subgraph "32-bit Magics"
        MH_MAGIC["MH_MAGIC<br/>0xfeedface<br/>(little endian)"]
        MH_CIGAM["MH_CIGAM<br/>0xcefaedfe<br/>(big endian)"]
    end
    
    subgraph "64-bit Magics"
        MH_MAGIC_64["MH_MAGIC_64<br/>0xfeedfacf<br/>(little endian)"]
        MH_CIGAM_64["MH_CIGAM_64<br/>0xcffaedfe<br/>(big endian)"]
    end
    
    subgraph "Fat Binary"
        FAT_MAGIC["FAT_MAGIC<br/>0xcafebabe<br/>(always big endian)"]
    end
    
    subgraph "Context Creation"
        Container["Container<br/>Little=32-bit<br/>Big=64-bit"]
        Endian["scroll::Endian<br/>Little/Big"]
        Ctx["container::Ctx<br/>{container, le}"]
    end
    
    MH_MAGIC --> Container
    MH_CIGAM --> Container
    MH_MAGIC_64 --> Container
    MH_CIGAM_64 --> Container
    
    MH_MAGIC --> Endian
    MH_CIGAM --> Endian
    MH_MAGIC_64 --> Endian
    MH_CIGAM_64 --> Endian
    
    Container --> Ctx
    Endian --> Ctx
```

The magic number encodes both architecture size and byte order:
- **FEEDFACE** family = Mach-O binary (little endian when read in natural order)
- **CEFAEDFE** family = Mach-O binary (big endian, appears as reversed FEEDFACE)
- **CF** in second position indicates 64-bit
- **CAFEBABE** = Fat binary container (always big endian)

Sources: [src/mach/header.rs:112-117](), [src/mach/fat.rs:14-15]()

### Detection Flow

The `parse_magic_and_ctx()` function performs format detection:

```mermaid
graph TB
    ByteArray["bytes: &[u8]"]
    PeekBE["peek() or pread_with<br/>with scroll::BE"]
    Magic["magic: u32"]
    
    CheckMagic{"Match magic?"}
    
    CIGAM_Check{"MH_CIGAM or<br/>MH_CIGAM_64?"}
    Magic64_Check{"MH_MAGIC_64 or<br/>MH_CIGAM_64?"}
    
    CreateLE["Create Endian::Little"]
    CreateBE["Create Endian::Big"]
    
    CreateBig["Container::Big<br/>(64-bit)"]
    CreateLittle["Container::Little<br/>(32-bit)"]
    
    Ctx["Some(container::Ctx)"]
    NoneCtx["None"]
    
    ByteArray --> PeekBE
    PeekBE --> Magic
    Magic --> CheckMagic
    
    CheckMagic -->|"MH_* magics"| CIGAM_Check
    CheckMagic -->|"other"| NoneCtx
    
    CIGAM_Check -->|"yes"| CreateBE
    CIGAM_Check -->|"no"| CreateLE
    
    CheckMagic -->|"MH_* magics"| Magic64_Check
    
    Magic64_Check -->|"yes"| CreateBig
    Magic64_Check -->|"no"| CreateLittle
    
    CreateLE --> Ctx
    CreateBE --> Ctx
    CreateBig --> Ctx
    CreateLittle --> Ctx
```

The function returns `(u32, Option<container::Ctx>)` where the context is `Some` only for valid Mach-O magics. This context drives all subsequent parsing through `scroll`'s context-aware trait implementations.

Sources: [src/mach/mod.rs:26-53]()

### Usage in Parsing

The `peek_bytes()` function uses magic detection to generate hints for format identification in the unified `Object::parse()` interface:

```mermaid
graph LR
    PeekBytes["peek_bytes(bytes: &[u8; 16])"]
    CheckArchive{"Archive magic?"}
    ParseMagic["parse_magic_and_ctx()"]
    
    CheckMachMagic{"Valid Mach-O<br/>magic?"}
    CheckFat{"FAT_MAGIC?"}
    
    HintArchive["Hint::Archive"]
    HintMach["Hint::Mach<br/>{is_lsb, is_64}"]
    HintMachFat["Hint::MachFat<br/>(narchitectures)"]
    HintUnknown["Hint::Unknown"]
    
    PeekBytes --> CheckArchive
    CheckArchive -->|"yes"| HintArchive
    CheckArchive -->|"no"| ParseMagic
    
    ParseMagic --> CheckMachMagic
    CheckMachMagic -->|"yes"| HintMach
    CheckMachMagic -->|"no"| CheckFat
    
    CheckFat -->|"yes"| HintMachFat
    CheckFat -->|"no"| HintUnknown
```

Sources: [src/mach/mod.rs:365-392]()

## CPU Types and Subtypes

Mach-O headers encode the target architecture in the `cputype` and `cpusubtype` fields. Goblin provides constants and helper functions in the `constants::cputype` module.

### CPU Type Constants

Common CPU types include:

| Constant | Value | Description |
|----------|-------|-------------|
| `CPU_TYPE_X86` | 7 | 32-bit x86 (i386) |
| `CPU_TYPE_X86_64` | 0x01000007 | 64-bit x86 (combines CPU_TYPE_X86 and CPU_ARCH_ABI64) |
| `CPU_TYPE_ARM` | 12 | 32-bit ARM |
| `CPU_TYPE_ARM64` | 0x0100000c | 64-bit ARM |
| `CPU_TYPE_ARM64_32` | 0x0200000c | ILP32 ARM64 |
| `CPU_TYPE_POWERPC` | 18 | 32-bit PowerPC |
| `CPU_TYPE_POWERPC64` | 0x01000012 | 64-bit PowerPC |

The `CPU_ARCH_ABI64` mask (0x01000000) distinguishes 64-bit variants, and `CPU_ARCH_ABI64_32` (0x02000000) marks ILP32 ABI on 64-bit hardware.

Sources: [src/mach/constants.rs:200-235]()

### CPU Subtype Constants

Subtypes provide fine-grained CPU variant information. Examples for ARM:

| Constant | Value | Description |
|----------|-------|-------------|
| `CPU_SUBTYPE_ARM_ALL` | 0 | Generic ARM |
| `CPU_SUBTYPE_ARM_V7` | 9 | ARMv7 |
| `CPU_SUBTYPE_ARM_V7S` | 11 | ARMv7s (Apple A6) |
| `CPU_SUBTYPE_ARM_V8` | 13 | ARMv8 |
| `CPU_SUBTYPE_ARM64_ALL` | 0 | Generic ARM64 |
| `CPU_SUBTYPE_ARM64_E` | 2 | ARM64e (pointer auth) |

For x86_64:

| Constant | Value | Description |
|----------|-------|-------------|
| `CPU_SUBTYPE_X86_64_ALL` | 3 | Generic x86_64 |
| `CPU_SUBTYPE_X86_64_H` | 8 | Haswell and later |

The upper 8 bits of the `cpusubtype` field contain capability flags (masked by `CPU_SUBTYPE_MASK`).

Sources: [src/mach/constants.rs:236-339]()

### Architecture Name Mapping

Goblin provides bidirectional conversion between architecture names (strings) and type/subtype pairs:

**get_arch_name_from_types(cputype, cpusubtype) -> Option<&str>**

Returns the canonical architecture name for a given CPU type/subtype combination. Example: `(CPU_TYPE_ARM64, CPU_SUBTYPE_ARM64_ALL)` → `"arm64"`.

**get_arch_from_flag(name) -> Option<(CpuType, CpuSubType)>**

Parses architecture names into type/subtype pairs. Supports common aliases like `"x86"` → `(CPU_TYPE_I386, CPU_SUBTYPE_I386_ALL)`.

These functions are generated using the `cpu_flag_mapping!` macro which defines a consistent mapping table.

Sources: [src/mach/constants.rs:340-456]()

### Accessing CPU Information

The `Header` struct provides methods to properly interpret CPU fields:

```rust
// header: Header
let cputype = header.cputype();        // Returns raw CPU type
let cpusubtype = header.cpusubtype();  // Returns subtype with caps masked out
let caps = header.cpu_caps();          // Returns capability bits only
```

The `cpusubtype()` method masks out the upper 8 bits using `!CPU_SUBTYPE_MASK`, while `cpu_caps()` extracts and shifts the capability flags. This is necessary because the subtype field packs both the subtype and capability information.

Sources: [src/mach/header.rs:330-342]()

## Fat Binary Format

Fat binaries (also called universal binaries) are containers that hold multiple Mach-O binaries or archives compiled for different architectures. They allow a single file to support multiple CPU types.

### FatHeader Structure

The fat binary begins with a `FatHeader`:

```rust
pub struct FatHeader {
    pub magic: u32,      // Always FAT_MAGIC (0xcafebabe)
    pub nfat_arch: u32,  // Number of architectures
}
```

The `FatHeader` is always 8 bytes (`SIZEOF_FAT_HEADER`) and uses **big-endian byte order** regardless of the host system. Parsing uses `scroll::BE` explicitly.

Sources: [src/mach/fat.rs:17-35]()

### FatArch Structure

Following the header is an array of `FatArch` entries, one per architecture:

```rust
pub struct FatArch {
    pub cputype: u32,     // CPU type (e.g., CPU_TYPE_ARM64)
    pub cpusubtype: u32,  // CPU subtype
    pub offset: u32,      // File offset to this binary
    pub size: u32,        // Size of this binary in bytes
    pub align: u32,       // Alignment as power of 2
}
```

Each entry is 20 bytes (`SIZEOF_FAT_ARCH`), also in big-endian format. The architecture table immediately follows the `FatHeader`, starting at offset 8.

The `FatArch` struct provides helper methods:
- `cputype()` - Returns the CPU type
- `cpusubtype()` - Returns the CPU subtype with capability mask removed
- `cpu_caps()` - Extracts the capability bits
- `is_64()` - Tests if this is a 64-bit architecture using the `CPU_ARCH_ABI64` mask
- `slice()` - Extracts the byte slice for this architecture from the full file

Sources: [src/mach/fat.rs:61-132]()

### Fat Binary Memory Layout

Fat Binary File Structure:

```mermaid
graph TB
    subgraph "File Layout"
        Offset0["Offset 0:<br/>FatHeader (8 bytes)"]
        Offset8["Offset 8:<br/>FatArch[0] (20 bytes)"]
        Offset28["Offset 28:<br/>FatArch[1] (20 bytes)"]
        OffsetN["Offset 8+n*20:<br/>FatArch[n-1]"]
        
        BinOffset0["FatArch[0].offset:<br/>Mach-O Binary or Archive"]
        BinOffset1["FatArch[1].offset:<br/>Mach-O Binary or Archive"]
        BinOffsetN["FatArch[n-1].offset:<br/>Mach-O Binary or Archive"]
    end
    
    Offset0 --> Offset8
    Offset8 --> Offset28
    Offset28 --> OffsetN
    
    Offset8 -.->|"points to"| BinOffset0
    Offset28 -.->|"points to"| BinOffset1
    OffsetN -.->|"points to"| BinOffsetN
```

Each embedded binary is page-aligned according to its `align` field. The binaries do not need to appear in any particular order within the file.

Sources: [src/mach/fat.rs:89-105]()

## Parsing Process Integration

The header and load command parsing integrates with goblin's unified parsing interface through several key functions:

### Magic Number Detection and Context

```mermaid
graph LR
    subgraph "Parsing Entry Points"
        ObjectParse["Object::parse()"]
        MachParse["Mach::parse()"]
        MachOParse["MachO::parse()"]
    end
    
    subgraph "Detection Phase"
        PeekBytes["peek_bytes()"]
        ParseMagic["parse_magic_and_ctx()"]
        HintMach["Hint::Mach"]
        HintMachFat["Hint::MachFat"]
    end
    
    subgraph "Parsing Phase"
        ContextCreation["Container::Ctx creation"]
        HeaderParsing["Header parsing"]
        LoadCmdLoop["Load command loop"]
        StructCreation["MachO struct creation"]
    end
    
    ObjectParse --> PeekBytes
    PeekBytes --> ParseMagic
    ParseMagic --> HintMach
    ParseMagic --> HintMachFat
    
    HintMach --> MachParse
    HintMachFat --> MachParse
    MachParse --> MachOParse
    
    MachOParse --> ContextCreation
    ContextCreation --> HeaderParsing  
    HeaderParsing --> LoadCmdLoop
    LoadCmdLoop --> StructCreation
```

Sources: [src/mach/mod.rs:365-391](), [src/mach/mod.rs:149-313]()

### Load Command Processing Loop

The main parsing logic iterates through load commands, building up the `MachO` structure:

1. **Validation**: Check that `ncmds` and `sizeofcmds` are reasonable to prevent buffer overflows
2. **Iteration**: Parse each load command header and dispatch based on command type
3. **Data Collection**: Extract segments, symbols, library dependencies, entry points, and dynamic linking information
4. **Error Handling**: Support both strict and lossy parsing modes for malformed binaries

The parser maintains parsing context including endianness and container size (32/64-bit) throughout the process.

Sources: [src/mach/mod.rs:174-313](), [src/mach/load_command.rs:501-548]()

### Container Context System

The `container::Ctx` system provides architecture-aware parsing:

- **Endianness Detection**: From magic number inspection
- **Container Size**: 32-bit vs 64-bit determined by magic number
- **Structure Sizing**: Automatic selection of appropriate structure sizes
- **Cross-Architecture Support**: Handles foreign endianness when `endian_fd` feature is enabled

This context propagates through all parsing operations, ensuring correct interpretation of multi-byte fields and structure layouts.

Sources: [src/mach/mod.rs:36-53](), [src/mach/header.rs:344-401]()

---

# Page: Mach-O Load Commands and Segments

# Mach-O Load Commands and Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mach/mod.rs](src/mach/mod.rs)
- [src/mach/segment.rs](src/mach/segment.rs)

</details>



This document describes the load command architecture in Mach-O binaries and how load commands define segments and sections. Load commands are directives to the kernel and dynamic linker that specify how to interpret and load the binary into memory. This page focuses specifically on the segment-related load commands (`LC_SEGMENT`/`LC_SEGMENT_64`) and their contained sections.

For information about Mach-O headers and magic numbers, see [Mach-O Headers and Fat Binaries](#6.1). For symbol tables and dynamic linking information, see [Mach-O Symbols and Dynamic Linking](#6.3).

## Load Command Architecture

Load commands form the core of Mach-O's extensible binary format. Immediately following the Mach-O header, the binary contains a sequence of load commands that tell the system how to process the binary. Each load command has a type (e.g., `LC_SEGMENT_64`, `LC_SYMTAB`, `LC_LOAD_DYLIB`) and a size field, allowing the parser to skip unknown command types.

### Load Command Structure

```mermaid
graph TB
    subgraph "Mach-O Binary Layout"
        Header["Header<br/>magic, ncmds, sizeofcmds"]
        LC1["Load Command 1<br/>cmd, cmdsize"]
        LC2["Load Command 2<br/>cmd, cmdsize"]
        LC3["Load Command N<br/>cmd, cmdsize"]
        Data["Raw Binary Data<br/>segments, sections, etc."]
    end
    
    Header -->|"offset + Header::size_with"| LC1
    LC1 -->|"offset + cmdsize"| LC2
    LC2 -->|"offset + cmdsize"| LC3
    LC3 -.->|"points to"| Data
    
    subgraph "Load Command Types"
        SegCmd["LC_SEGMENT/LC_SEGMENT_64<br/>Memory mapping"]
        SymCmd["LC_SYMTAB<br/>Symbol table"]
        DylibCmd["LC_LOAD_DYLIB<br/>Library dependencies"]
        DyldCmd["LC_DYLD_INFO<br/>Binding information"]
        MainCmd["LC_MAIN<br/>Entry point"]
    end
    
    LC1 -.->|"CommandVariant::Segment64"| SegCmd
    LC2 -.->|"CommandVariant::Symtab"| SymCmd
    LC3 -.->|"CommandVariant::LoadDylib"| DylibCmd
```

The parser iterates through load commands sequentially in [src/mach/mod.rs:192-271](). The header's `ncmds` field specifies the total count, and `sizeofcmds` provides a sanity check for the total size.

**Sources:** [src/mach/mod.rs:174-181](), [src/mach/mod.rs:192-271]()

### Load Command Parsing Loop

The parsing logic extracts and processes each load command type:

```mermaid
flowchart TD
    Start["Start: offset after header"]
    Loop["For i in 0..ncmds"]
    Parse["LoadCommand::parse(bytes, offset, endian)"]
    Match["Match cmd.command variant"]
    
    Seg32["CommandVariant::Segment32<br/>segments.push(Segment::from_32_impl)"]
    Seg64["CommandVariant::Segment64<br/>segments.push(Segment::from_64_impl)"]
    Symtab["CommandVariant::Symtab<br/>symbols = Symbols::parse"]
    Dylib["CommandVariant::LoadDylib<br/>libs.push(lib name)"]
    DyldInfo["CommandVariant::DyldInfo<br/>export_trie, bind_interpreter"]
    Other["Other variants<br/>Rpath, Main, etc."]
    
    Push["cmds.push(cmd)"]
    Next["Increment offset"]
    Done["Return MachO struct"]
    
    Start --> Loop
    Loop --> Parse
    Parse --> Match
    Match --> Seg32
    Match --> Seg64
    Match --> Symtab
    Match --> Dylib
    Match --> DyldInfo
    Match --> Other
    
    Seg32 --> Push
    Seg64 --> Push
    Symtab --> Push
    Dylib --> Push
    DyldInfo --> Push
    Other --> Push
    
    Push --> Next
    Next --> Loop
    Loop -->|"i >= ncmds"| Done
```

**Sources:** [src/mach/mod.rs:192-271]()

### Load Command Types Handled

The parser recognizes numerous load command variants, with special handling for each:

| Command Variant | Constant | Purpose | Processing |
|-----------------|----------|---------|------------|
| `Segment32` | `LC_SEGMENT` | 32-bit memory segment | Creates `Segment` and adds to `segments` vector |
| `Segment64` | `LC_SEGMENT_64` | 64-bit memory segment | Creates `Segment` and adds to `segments` vector |
| `Symtab` | `LC_SYMTAB` | Symbol table location | Parses into `Symbols` struct |
| `LoadDylib` | `LC_LOAD_DYLIB` | Dynamic library dependency | Extracts library name to `libs` vector |
| `Rpath` | `LC_RPATH` | Runtime search path | Extracts path to `rpaths` vector |
| `DyldInfo` | `LC_DYLD_INFO` | Modern binding info | Initializes `ExportTrie` and `BindInterpreter` |
| `Main` | `LC_MAIN` | Modern entry point | Stores `entryoff` for later translation |
| `Unixthread` | `LC_UNIXTHREAD` | Legacy entry point | Extracts instruction pointer by CPU type |
| `IdDylib` | `LC_ID_DYLIB` | Dylib identity | Sets `name` and updates `libs[0]` |

**Sources:** [src/mach/mod.rs:196-270]()

## Segment Load Commands

Segment load commands (`LC_SEGMENT` and `LC_SEGMENT_64`) define contiguous regions of the binary that should be mapped into memory. Each segment contains zero or more sections, which are the actual data/code regions.

### Segment Structure

The `Segment` struct provides a unified abstraction over 32-bit and 64-bit segment commands:

```mermaid
classDiagram
    class Segment {
        +u32 cmd
        +u32 cmdsize
        +[u8; 16] segname
        +u64 vmaddr
        +u64 vmsize
        +u64 fileoff
        +u64 filesize
        +u32 maxprot
        +u32 initprot
        +u32 nsects
        +u32 flags
        +&[u8] data
        -usize offset
        -&[u8] raw_data
        -Ctx ctx
        +name() Result~str~
        +sections() Result~Vec~
        +from_32(bytes, segment, offset, ctx) Result~Segment~
        +from_64(bytes, segment, offset, ctx) Result~Segment~
    }
    
    class SegmentCommand32 {
        +u32 cmd
        +u32 cmdsize
        +[u8; 16] segname
        +u32 vmaddr
        +u32 vmsize
        +u32 fileoff
        +u32 filesize
        +u32 maxprot
        +u32 initprot
        +u32 nsects
        +u32 flags
    }
    
    class SegmentCommand64 {
        +u32 cmd
        +u32 cmdsize
        +[u8; 16] segname
        +u64 vmaddr
        +u64 vmsize
        +u64 fileoff
        +u64 filesize
        +u32 maxprot
        +u32 initprot
        +u32 nsects
        +u32 flags
    }
    
    class Segments {
        -Vec~Segment~ segments
        +new(ctx) Self
        +sections() Box~Iterator~
    }
    
    Segment --|> SegmentCommand32 : "From/Into"
    Segment --|> SegmentCommand64 : "From/Into"
    Segments o-- Segment : "contains"
```

**Sources:** [src/mach/segment.rs:300-317](), [src/mach/load_command.rs](referenced)

### Key Segment Fields

- **`segname`**: 16-byte null-terminated segment name (e.g., `__TEXT`, `__DATA`, `__LINKEDIT`)
- **`vmaddr`**: Virtual memory address where segment should be loaded
- **`vmsize`**: Size of segment in virtual memory (may be larger than file size for BSS)
- **`fileoff`**: Offset in the file where segment data begins
- **`filesize`**: Number of bytes to read from file (0 for zero-fill segments)
- **`maxprot`**: Maximum memory protection (read/write/execute bits)
- **`initprot`**: Initial memory protection when loaded
- **`nsects`**: Number of sections within this segment
- **`flags`**: Segment attribute flags

**Sources:** [src/mach/segment.rs:300-317]()

### Segment Creation and Conversion

The `Segment::from_32_impl` and `Segment::from_64_impl` functions convert architecture-specific structures to the unified representation:

```mermaid
flowchart LR
    subgraph "32-bit Conversion"
        Seg32Cmd["SegmentCommand32<br/>(raw C struct)"]
        ConvFields32["Convert u32 → u64<br/>vmaddr, vmsize, fileoff, filesize"]
        ReadData32["segment_data(bytes, fileoff, filesize)"]
        Seg32Out["Segment<br/>(unified)"]
        
        Seg32Cmd --> ConvFields32
        ConvFields32 --> ReadData32
        ReadData32 --> Seg32Out
    end
    
    subgraph "64-bit Conversion"
        Seg64Cmd["SegmentCommand64<br/>(raw C struct)"]
        UseFields64["Use fields directly<br/>(already u64)"]
        ReadData64["segment_data(bytes, fileoff, filesize)"]
        Seg64Out["Segment<br/>(unified)"]
        
        Seg64Cmd --> UseFields64
        UseFields64 --> ReadData64
        ReadData64 --> Seg64Out
    end
    
    LossyMode["lossy parameter<br/>controls error handling"]
    LossyMode -.->|"on error: return &[]"| ReadData32
    LossyMode -.->|"on error: return &[]"| ReadData64
```

The `segment_data` helper function [src/mach/segment.rs:416-423]() extracts the segment's raw bytes from the binary. In lossy mode [src/mach/segment.rs:488-514](), parsing continues with empty data if the segment is truncated or out of bounds.

**Sources:** [src/mach/segment.rs:483-515](), [src/mach/segment.rs:537-565](), [src/mach/segment.rs:416-423]()

### Common Segment Names

| Segment Name | Purpose | Typical Sections |
|--------------|---------|------------------|
| `__PAGEZERO` | Zero-mapped guard pages | (none - size only) |
| `__TEXT` | Read-only executable code and data | `__text`, `__cstring`, `__const` |
| `__DATA` | Read-write data | `__data`, `__bss`, `__common` |
| `__DATA_CONST` | Read-only after relocation | `__got`, `__const` |
| `__LINKEDIT` | Dynamic linker information | (blob data - symbols, strings, etc.) |
| `__OBJC` | Objective-C runtime data | `__class`, `__meta_class`, etc. |

**Sources:** [src/mach/segment.rs:278-280]() (reference to `__TEXT` segment)

## Sections within Segments

Sections are the fine-grained divisions within segments. While segments define memory regions, sections identify specific purposes (e.g., code vs. constants vs. uninitialized data).

### Section Structure

```mermaid
classDiagram
    class Section {
        +[u8; 16] sectname
        +[u8; 16] segname
        +u64 addr
        +u64 size
        +u32 offset
        +u32 align
        +u32 reloff
        +u32 nreloc
        +u32 flags
        +name() Result~str~
        +segname() Result~str~
        +iter_relocations(data, ctx) RelocationIterator
    }
    
    class Section32 {
        +[u8; 16] sectname
        +[u8; 16] segname
        +u32 addr
        +u32 size
        +u32 offset
        +u32 align
        +u32 reloff
        +u32 nreloc
        +u32 flags
        +u32 reserved1
        +u32 reserved2
    }
    
    class Section64 {
        +[u8; 16] sectname
        +[u8; 16] segname
        +u64 addr
        +u64 size
        +u32 offset
        +u32 align
        +u32 reloff
        +u32 nreloc
        +u32 flags
        +u32 reserved1
        +u32 reserved2
        +u32 reserved3
    }
    
    class SectionIterator {
        -&[u8] data
        -usize count
        -usize offset
        -usize idx
        -Ctx ctx
        +next() Option~Result~
    }
    
    Section --|> Section32 : "From/Into"
    Section --|> Section64 : "From/Into"
    SectionIterator ..> Section : "yields"
```

**Sources:** [src/mach/segment.rs:44-66](), [src/mach/load_command.rs](referenced)

### Section Fields

- **`sectname`**: 16-byte null-terminated section name (e.g., `__text`, `__data`)
- **`segname`**: Parent segment name (redundant with segment, but stored per-section)
- **`addr`**: Virtual memory address of section
- **`size`**: Size of section in bytes
- **`offset`**: File offset to section data
- **`align`**: Section alignment as power of 2
- **`reloff`**: File offset to relocation entries for this section
- **`nreloc`**: Number of relocation entries
- **`flags`**: Section type and attributes (see below)

**Sources:** [src/mach/segment.rs:44-66]()

### Section Type and Flags

The `flags` field combines a section type (lower 8 bits) with attribute flags (upper 24 bits). Special section types affect how the section data is interpreted:

```mermaid
graph TD
    Flags["Section.flags (u32)"]
    Type["flags & SECTION_TYPE<br/>(lower 8 bits)"]
    Attrs["flags & ~SECTION_TYPE<br/>(upper 24 bits)"]
    
    Flags --> Type
    Flags --> Attrs
    
    Type -->|"S_REGULAR"| Regular["Regular section<br/>has file data"]
    Type -->|"S_ZEROFILL"| ZeroFill["Zero-fill section<br/>no file data"]
    Type -->|"S_CSTRING_LITERALS"| CString["C string literals"]
    Type -->|"S_4BYTE_LITERALS"| Lit4["4-byte literals"]
    Type -->|"S_8BYTE_LITERALS"| Lit8["8-byte literals"]
    
    ZeroFill -.->|"also"| GBZero["S_GB_ZEROFILL<br/>gigabyte zero-fill"]
    ZeroFill -.->|"also"| TLSZero["S_THREAD_LOCAL_ZEROFILL<br/>TLS zero-fill"]
```

The section iterator [src/mach/segment.rs:242-284]() checks for zero-fill section types and returns an empty byte slice for them instead of reading file data.

**Sources:** [src/mach/segment.rs:251-277](), [src/mach/constants.rs](referenced for `S_ZEROFILL`, `S_GB_ZEROFILL`, `S_THREAD_LOCAL_ZEROFILL`)

### Section Iteration

Sections are accessed through the `SectionIterator`, which is obtained from a `Segment`:

```mermaid
sequenceDiagram
    participant Client
    participant Segment
    participant SectionIterator
    participant Data as "Raw Binary Data"
    
    Client->>Segment: into_iter() / sections()
    Segment->>SectionIterator: create with nsects, offset
    
    loop For each section
        Client->>SectionIterator: next()
        SectionIterator->>Data: gread_with::<Section>(offset, ctx)
        Data-->>SectionIterator: Section struct
        
        alt Zero-fill section
            SectionIterator->>SectionIterator: return (section, &[])
        else Regular section
            SectionIterator->>Data: get slice [offset..offset+size]
            Data-->>SectionIterator: section data slice
        end
        
        SectionIterator-->>Client: Some(Ok((Section, &[u8])))
    end
    
    SectionIterator-->>Client: None
```

The iterator is created at offset `segment.offset + Segment::size_with(&ctx)` to skip past the segment command header and start at the first section header [src/mach/segment.rs:290-297]().

**Sources:** [src/mach/segment.rs:226-284](), [src/mach/segment.rs:286-298]()

### Handling Truncated Binaries

The section iterator includes defensive checks for truncated or malformed binaries:

```mermaid
flowchart TD
    ReadSection["Read Section header"]
    CheckType["Check section type"]
    IsZeroFill{"Is zero-fill type?"}
    
    GetOffset["section.offset as usize"]
    TrySliceFrom["data.get(offset..)"]
    FromOK{"Result OK?"}
    
    TrySliceSize["slice.get(..size)"]
    SizeOK{"Result OK?"}
    
    ReturnEmpty["warn! + return &[]"]
    ReturnData["return data slice"]
    ReturnZero["return &[]"]
    
    ReadSection --> CheckType
    CheckType --> IsZeroFill
    
    IsZeroFill -->|"Yes"| ReturnZero
    IsZeroFill -->|"No"| GetOffset
    
    GetOffset --> TrySliceFrom
    TrySliceFrom --> FromOK
    
    FromOK -->|"Some(slice)"| TrySliceSize
    FromOK -->|"None"| ReturnEmpty
    
    TrySliceSize --> SizeOK
    SizeOK -->|"Some(data)"| ReturnData
    SizeOK -->|"None"| ReturnEmpty
```

This approach avoids panicking when parsing truncated binaries commonly found in malware analysis scenarios [src/mach/segment.rs:258-277]().

**Sources:** [src/mach/segment.rs:250-284]()

## The Segments Container

The `MachO` struct stores segments in a `Segments` wrapper that provides iteration and section access:

```mermaid
graph TB
    subgraph "MachO Structure"
        MachO["MachO&lt;'a&gt;"]
        Header["header: Header"]
        LoadCmds["load_commands: Vec&lt;LoadCommand&gt;"]
        SegmentsField["segments: Segments&lt;'a&gt;"]
        Symbols["symbols: Option&lt;Symbols&gt;"]
        Other["libs, rpaths, entry, etc."]
    end
    
    subgraph "Segments Container"
        SegmentsStruct["Segments&lt;'a&gt;"]
        SegVec["segments: Vec&lt;Segment&lt;'a&gt;&gt;"]
    end
    
    subgraph "Segment Access"
        DerefImpl["Deref to Vec&lt;Segment&gt;<br/>Direct vector access"]
        IntoIter["IntoIterator<br/>for &Segments"]
        SectionsMethod["sections() method<br/>All sections from all segments"]
    end
    
    MachO --> SegmentsField
    SegmentsField --> SegmentsStruct
    SegmentsStruct --> SegVec
    
    SegmentsStruct --> DerefImpl
    SegmentsStruct --> IntoIter
    SegmentsStruct --> SectionsMethod
```

The `Segments` struct [src/mach/segment.rs:568-607]() wraps a `Vec<Segment>` and provides:
- `Deref` to access the underlying vector directly
- `IntoIterator` for segment iteration
- `sections()` method returning an iterator over all sections in all segments

**Sources:** [src/mach/segment.rs:568-607](), [src/mach/mod.rs:56-83]()

## Parsing Pipeline Integration

The segment parsing integrates into the main `MachO::parse_impl` flow:

```mermaid
flowchart TD
    Start["MachO::parse_impl(bytes, offset, lossy)"]
    ParseHeader["Parse Header<br/>get ncmds, sizeofcmds"]
    InitCollections["Initialize:<br/>segments = Segments::new(ctx)<br/>cmds = Vec::new()"]
    
    LoopStart["For each load command"]
    ParseCmd["LoadCommand::parse"]
    MatchVariant{"Match command variant"}
    
    Seg32["CommandVariant::Segment32"]
    CallFrom32["Segment::from_32_impl(bytes, cmd, offset, ctx, lossy)"]
    PushSeg32["segments.push(segment)"]
    
    Seg64["CommandVariant::Segment64"]
    CallFrom64["Segment::from_64_impl(bytes, cmd, offset, ctx, lossy)"]
    PushSeg64["segments.push(segment)"]
    
    OtherCmd["Other command variants<br/>(Symtab, LoadDylib, etc.)"]
    
    StoreCmdAll["cmds.push(cmd)"]
    Continue["Continue loop"]
    
    ComputeEntry["Compute entry point<br/>from LC_MAIN or LC_UNIXTHREAD"]
    
    BuildMachO["Construct MachO struct<br/>with segments, load_commands, etc."]
    Return["Return MachO"]
    
    Start --> ParseHeader
    ParseHeader --> InitCollections
    InitCollections --> LoopStart
    
    LoopStart --> ParseCmd
    ParseCmd --> MatchVariant
    
    MatchVariant --> Seg32
    MatchVariant --> Seg64
    MatchVariant --> OtherCmd
    
    Seg32 --> CallFrom32
    CallFrom32 --> PushSeg32
    PushSeg32 --> StoreCmdAll
    
    Seg64 --> CallFrom64
    CallFrom64 --> PushSeg64
    PushSeg64 --> StoreCmdAll
    
    OtherCmd --> StoreCmdAll
    
    StoreCmdAll --> Continue
    Continue -->|"More commands"| LoopStart
    Continue -->|"All commands parsed"| ComputeEntry
    
    ComputeEntry --> BuildMachO
    BuildMachO --> Return
```

**Sources:** [src/mach/mod.rs:160-313]()

### Lossy Mode Handling

Both `Segment::from_32_impl` and `Segment::from_64_impl` accept a `lossy` parameter. When enabled:
- Out-of-bounds segment data returns empty slices instead of errors [src/mach/segment.rs:507-509](), [src/mach/segment.rs:556-559]()
- The section iterator handles truncated sections gracefully [src/mach/segment.rs:263-276]()
- Symbol table and string parsing errors are logged but don't abort parsing [src/mach/mod.rs:205-208]()

This permissive mode is essential for analyzing malformed or packed binaries where strict parsing would fail.

**Sources:** [src/mach/mod.rs:154-157](), [src/mach/segment.rs:483-515](), [src/mach/segment.rs:537-565]()

## Entry Point Calculation

The entry point computation demonstrates how segments are used beyond just memory mapping:

```mermaid
flowchart TD
    CheckMain{"main_entry_offset<br/>from LC_MAIN?"}
    FindText["Find __TEXT segment<br/>filter segname == '__TEXT\\0'"]
    ComputeBase["base_address =<br/>segment.vmaddr - segment.fileoff"]
    AddOffset["entry = base_address + offset"]
    SetOldFalse["old_style_entry = false"]
    
    CheckUnixthread{"unixthread_entry_address<br/>from LC_UNIXTHREAD?"}
    UseAddress["entry = address"]
    SetOldTrue["old_style_entry = true"]
    
    DefaultEntry["entry = 0<br/>old_style_entry = false"]
    
    CheckMain -->|"Some(offset)"| FindText
    FindText --> ComputeBase
    ComputeBase --> AddOffset
    AddOffset --> SetOldFalse
    
    CheckMain -->|"None"| CheckUnixthread
    CheckUnixthread -->|"Some(address)"| UseAddress
    UseAddress --> SetOldTrue
    
    CheckUnixthread -->|"None"| DefaultEntry
```

The `LC_MAIN` command provides an offset relative to the `__TEXT` segment's base, requiring translation to an absolute virtual memory address [src/mach/mod.rs:275-289]().

**Sources:** [src/mach/mod.rs:273-294]()

## Summary

The load command and segment system in Mach-O provides a flexible, extensible mechanism for describing binary structure:

- **Load commands** are typed directives parsed sequentially from the header
- **Segment commands** (`LC_SEGMENT`/`LC_SEGMENT_64`) define memory mappings
- **Segments** contain both metadata and references to file data
- **Sections** subdivide segments into typed regions (code, data, zero-fill, etc.)
- **Unified types** (`Segment`, `Section`) abstract over 32/64-bit differences
- **Lossy parsing** enables analysis of truncated or malformed binaries

The parsing architecture maintains zero-copy access to binary data while providing safe, typed access to structures through the `scroll` crate's context-aware parsing.

**Sources:** [src/mach/mod.rs:1-629](), [src/mach/segment.rs:1-608]()

---

# Page: Mach-O Symbols and Dynamic Linking

# Mach-O Symbols and Dynamic Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mach/mod.rs](src/mach/mod.rs)
- [src/mach/segment.rs](src/mach/segment.rs)

</details>



This page documents the symbol table parsing and dynamic linking infrastructure for Mach-O binaries. It covers three distinct symbol systems: traditional "Nlist" symbol tables (strippable debugging symbols), the dyld export trie (required for library exports), and the bind interpreter (required for library imports). For information about Mach-O load commands and segments, see [Mach-O Load Commands and Segments](#6.2). For overall Mach-O parsing architecture, see [Mach-O Format Support](#6).

## Overview of Symbol Systems

Mach-O binaries maintain three parallel symbol systems that serve different purposes in the dynamic linking and debugging process:

```mermaid
graph TB
    subgraph "Load Commands"
        LC_SYMTAB["LC_SYMTAB<br/>Traditional Symbol Table"]
        LC_DYLD_INFO["LC_DYLD_INFO<br/>LC_DYLD_INFO_ONLY"]
        LC_DYLD_EXPORTS["LC_DYLD_EXPORTS_TRIE"]
    end
    
    subgraph "Symbol Structures"
        SymbolsStruct["symbols::Symbols<'a><br/>Nlist entries + strtab"]
        ExportTrie["exports::ExportTrie<'a><br/>Compressed trie structure"]
        BindInterpreter["imports::BindInterpreter<'a><br/>Bind opcode interpreter"]
    end
    
    subgraph "MachO Fields"
        MachOSymbols["MachO.symbols: Option<Symbols>"]
        MachOExportTrie["MachO.export_trie: Option<ExportTrie>"]
        MachOBindInterpreter["MachO.bind_interpreter: Option<BindInterpreter>"]
    end
    
    subgraph "Access Methods"
        SymbolsMethod["MachO::symbols()<br/>Returns SymbolIterator"]
        ExportsMethod["MachO::exports()<br/>Returns Vec<Export>"]
        ImportsMethod["MachO::imports()<br/>Returns Vec<Import>"]
    end
    
    LC_SYMTAB -->|"Parsed at line 202-210"| SymbolsStruct
    LC_DYLD_INFO -->|"Parsed at line 233-237"| ExportTrie
    LC_DYLD_INFO -->|"Parsed at line 233-237"| BindInterpreter
    LC_DYLD_EXPORTS -->|"Parsed at line 238-242"| ExportTrie
    
    SymbolsStruct --> MachOSymbols
    ExportTrie --> MachOExportTrie
    BindInterpreter --> MachOBindInterpreter
    
    MachOSymbols --> SymbolsMethod
    MachOExportTrie --> ExportsMethod
    MachOBindInterpreter --> ImportsMethod
    
    style LC_SYMTAB fill:#f9f9f9
    style LC_DYLD_INFO fill:#f9f9f9
    style LC_DYLD_EXPORTS fill:#f9f9f9
```

**Sources:** [src/mach/mod.rs:64](), [src/mach/mod.rs:81-82](), [src/mach/mod.rs:109-148](), [src/mach/mod.rs:202-242]()

The three systems have different characteristics:

| System | Load Command | Purpose | Strippable | Required for Linking |
|--------|-------------|---------|------------|---------------------|
| Symbol Table | `LC_SYMTAB` | Debugging symbols, local symbols | Yes | No |
| Export Trie | `LC_DYLD_INFO`/`LC_DYLD_EXPORTS_TRIE` | Library exports | No | Yes (for dylibs) |
| Bind Opcodes | `LC_DYLD_INFO`/`LC_DYLD_INFO_ONLY` | Library imports | No | Yes (for executables) |

## Symbol Table Parsing (Nlist Entries)

The traditional Mach-O symbol table stores "Nlist" entries that represent symbols for debugging and linking. These symbols are stored in the `symbols::Symbols` structure, which is populated from the `LC_SYMTAB` load command.

### Symbol Table Structure

```mermaid
graph LR
    subgraph "LC_SYMTAB Command"
        SymtabCmd["SymtabCommand<br/>symoff: u32<br/>nsyms: u32<br/>stroff: u32<br/>strsize: u32"]
    end
    
    subgraph "Binary Data"
        NlistArray["Nlist Array<br/>at symoff<br/>count: nsyms"]
        StringTable["String Table<br/>at stroff<br/>size: strsize"]
    end
    
    subgraph "Parsed Structure"
        SymbolsStruct["symbols::Symbols<br/>Contains Nlist entries<br/>Contains string table"]
    end
    
    SymtabCmd -->|"symoff, nsyms"| NlistArray
    SymtabCmd -->|"stroff, strsize"| StringTable
    NlistArray --> SymbolsStruct
    StringTable --> SymbolsStruct
```

**Sources:** [src/mach/mod.rs:202-210]()

### Symbol Table Parsing Flow

The symbol table is parsed when the `LC_SYMTAB` load command is encountered during Mach-O parsing:

```mermaid
flowchart TD
    Start["MachO::parse_impl"]
    LoadCmd["Iterate load commands<br/>line 192"]
    CheckSymtab{"CommandVariant::Symtab?"}
    ParseSymbols["symbols::Symbols::parse(bytes, &command, ctx)<br/>line 203"]
    CheckLossy{"lossy mode?"}
    StoreSymbols["symbols = Some(s)<br/>line 204"]
    LogError["debug log error<br/>line 206"]
    ReturnError["return Err(e)<br/>line 208"]
    Continue["Continue to next command"]
    
    Start --> LoadCmd
    LoadCmd --> CheckSymtab
    CheckSymtab -->|"Yes"| ParseSymbols
    CheckSymtab -->|"No"| Continue
    ParseSymbols -->|"Ok(s)"| StoreSymbols
    ParseSymbols -->|"Err(e)"| CheckLossy
    CheckLossy -->|"Yes"| LogError
    CheckLossy -->|"No"| ReturnError
    StoreSymbols --> Continue
    LogError --> Continue
```

**Sources:** [src/mach/mod.rs:202-210]()

The symbols are stored as an `Option<symbols::Symbols<'a>>` in the `MachO` struct [src/mach/mod.rs:64](), allowing the parser to handle binaries where the symbol table has been stripped.

### SymbolIterator

The `MachO::symbols()` method provides access to the symbol table through a `SymbolIterator`:

```mermaid
graph TB
    MachO["MachO struct"]
    SymbolsField["symbols: Option<Symbols<'a>><br/>line 64"]
    SymbolsMethod["MachO::symbols() -> SymbolIterator<'a><br/>line 109-116"]
    DefaultIter["SymbolIterator::default()<br/>Empty iterator"]
    PopulatedIter["symbols.into_iter()<br/>Iterator over Nlist entries"]
    
    MachO --> SymbolsField
    SymbolsField --> SymbolsMethod
    SymbolsMethod -->|"Some(ref symbols)"| PopulatedIter
    SymbolsMethod -->|"None"| DefaultIter
    
    style SymbolsMethod fill:#f9f9f9
```

**Sources:** [src/mach/mod.rs:109-116]()

The iterator pattern allows lazy access to symbols without allocating the entire symbol vector upfront. When symbols have been stripped (`symbols` is `None`), the method returns a default empty iterator.

## Export Trie System

The export trie is a compressed data structure that stores information about symbols exported by a dynamic library. Unlike the traditional symbol table, the export trie is required for dynamic linking and cannot be stripped.

### Export Trie Sources

The export trie can be sourced from two different load commands:

```mermaid
graph TB
    subgraph "Load Commands"
        DyldInfo["LC_DYLD_INFO<br/>LC_DYLD_INFO_ONLY<br/>line 233-237"]
        ExportsTrie["LC_DYLD_EXPORTS_TRIE<br/>line 238-242"]
    end
    
    subgraph "Export Trie Creation"
        NewFromDyldInfo["ExportTrie::new(bytes, &command)<br/>line 235"]
        NewFromLinkedit["ExportTrie::new_from_linkedit_data_command<br/>line 239-241"]
    end
    
    subgraph "MachO Field"
        ExportTrieField["export_trie: Option<ExportTrie<'a>><br/>line 81"]
    end
    
    DyldInfo --> NewFromDyldInfo
    ExportsTrie --> NewFromLinkedit
    NewFromDyldInfo --> ExportTrieField
    NewFromLinkedit --> ExportTrieField
```

**Sources:** [src/mach/mod.rs:233-242](), [src/mach/mod.rs:81]()

Both load commands can populate the same `export_trie` field. The `LC_DYLD_INFO` command provides a more complete picture of dynamic linking information (including bind operations), while `LC_DYLD_EXPORTS_TRIE` provides only export information in newer Mach-O binaries.

### Export Extraction

The `MachO::exports()` method extracts exports from the trie:

```mermaid
flowchart TD
    ExportsCall["MachO::exports() -> Result<Vec<Export>>"]
    CheckTrie{"export_trie.is_some()?"}
    CallTrie["trie.exports(self.libs.as_slice())<br/>line 136"]
    EmptyVec["Ok(vec![])<br/>line 138"]
    
    ExportsCall --> CheckTrie
    CheckTrie -->|"Yes"| CallTrie
    CheckTrie -->|"No"| EmptyVec
    
    style ExportsCall fill:#f9f9f9
```

**Sources:** [src/mach/mod.rs:134-139]()

The export trie uses the `libs` slice (populated from `LC_LOAD_DYLIB` and related commands) to resolve library references. Each `Export` contains information about the symbol name, flags, and address.

## Import/Bind System

The bind interpreter processes bind opcodes that specify how the dynamic linker should resolve imported symbols. This system is required for executables and dynamic libraries that depend on external symbols.

### Bind Interpreter Creation

The bind interpreter is created from the same `LC_DYLD_INFO` or `LC_DYLD_INFO_ONLY` load command that provides export information:

```mermaid
graph TB
    DyldInfoCmd["LC_DYLD_INFO / LC_DYLD_INFO_ONLY<br/>CommandVariant::DyldInfo"]
    CreateExport["export_trie = Some(ExportTrie::new(...))<br/>line 235"]
    CreateBind["bind_interpreter = Some(BindInterpreter::new(...))<br/>line 236"]
    
    ExportField["export_trie: Option<ExportTrie><br/>line 81"]
    BindField["bind_interpreter: Option<BindInterpreter><br/>line 82"]
    
    DyldInfoCmd --> CreateExport
    DyldInfoCmd --> CreateBind
    CreateExport --> ExportField
    CreateBind --> BindField
```

**Sources:** [src/mach/mod.rs:233-237](), [src/mach/mod.rs:81-82]()

The `BindInterpreter::new()` constructor receives the raw binary bytes and the dyld info command, which contains pointers to various bind sections (standard bind, lazy bind, weak bind).

### Import Extraction

The `MachO::imports()` method interprets bind opcodes to extract import information:

```mermaid
flowchart TD
    ImportsCall["MachO::imports() -> Result<Vec<Import>>"]
    CheckInterpreter{"bind_interpreter.is_some()?"}
    InterpretBinds["interpreter.imports(<br/>self.libs.as_slice(),<br/>self.segments.as_slice(),<br/>self.ctx)<br/>line 144"]
    EmptyVec["Ok(vec![])<br/>line 146"]
    
    ImportsCall --> CheckInterpreter
    CheckInterpreter -->|"Yes"| InterpretBinds
    CheckInterpreter -->|"No"| EmptyVec
    
    style ImportsCall fill:#f9f9f9
```

**Sources:** [src/mach/mod.rs:142-147]()

The bind interpreter requires three pieces of context:
1. **libs**: The list of dependent libraries (from `LC_LOAD_DYLIB` commands)
2. **segments**: Segment information for resolving bind addresses
3. **ctx**: The container context (32/64-bit, endianness)

Each `Import` contains the symbol name, the library it's imported from, and bind details.

## Symbol Access Pattern

The three symbol systems are accessed through the `MachO` struct using distinct methods with different return types:

```mermaid
graph TB
    subgraph "MachO Struct Fields"
        SymField["symbols: Option<Symbols<'a>>"]
        ExpField["export_trie: Option<ExportTrie<'a>>"]
        ImpField["bind_interpreter: Option<BindInterpreter<'a>>"]
    end
    
    subgraph "Access Methods"
        SymMethod["symbols() -> SymbolIterator<'a>"]
        ExpMethod["exports() -> Result<Vec<Export<'_>>>"]
        ImpMethod["imports() -> Result<Vec<Import<'_>>>"]
    end
    
    subgraph "Return Types"
        SymIter["SymbolIterator<br/>Lazy iteration"]
        ExpVec["Vec<Export><br/>Allocated vector"]
        ImpVec["Vec<Import><br/>Allocated vector"]
    end
    
    SymField -->|"line 109-116"| SymMethod
    ExpField -->|"line 134-139"| ExpMethod
    ImpField -->|"line 142-147"| ImpMethod
    
    SymMethod --> SymIter
    ExpMethod --> ExpVec
    ImpMethod --> ImpVec
```

**Sources:** [src/mach/mod.rs:109-116](), [src/mach/mod.rs:134-147]()

The design differences reflect the characteristics of each system:

| Method | Return Type | Rationale |
|--------|-------------|-----------|
| `symbols()` | `SymbolIterator` | Symbol tables can be large; lazy iteration avoids allocation |
| `exports()` | `Result<Vec<Export>>` | Export tries are compact; vector allocation is acceptable |
| `imports()` | `Result<Vec<Import>>` | Bind opcodes require interpretation; results cached in vector |

## Dynamic Linking Dependencies

The symbol and dynamic linking systems rely on data populated from various load commands during parsing:

```mermaid
graph TB
    subgraph "Load Commands Processed"
        LoadDylib["LC_LOAD_DYLIB<br/>LC_REEXPORT_DYLIB<br/>LC_LOAD_WEAK_DYLIB<br/>line 211-223"]
        Segments["LC_SEGMENT / LC_SEGMENT_64<br/>line 196-201"]
        Symtab["LC_SYMTAB<br/>line 202-210"]
        DyldInfo["LC_DYLD_INFO<br/>line 233-237"]
    end
    
    subgraph "MachO Fields Populated"
        LibsField["libs: Vec<&'a str><br/>line 66"]
        SegmentsField["segments: Segments<'a><br/>line 62"]
        SymbolsField["symbols: Option<Symbols<'a>><br/>line 64"]
        ExportField["export_trie: Option<ExportTrie><br/>line 81"]
        BindField["bind_interpreter: Option<BindInterpreter><br/>line 82"]
    end
    
    subgraph "Dependencies for Symbols"
        LibsForExport["libs passed to<br/>exports()"]
        LibsForImport["libs passed to<br/>imports()"]
        SegmentsForImport["segments passed to<br/>imports()"]
    end
    
    LoadDylib --> LibsField
    Segments --> SegmentsField
    Symtab --> SymbolsField
    DyldInfo --> ExportField
    DyldInfo --> BindField
    
    LibsField --> LibsForExport
    LibsField --> LibsForImport
    SegmentsField --> SegmentsForImport
    ExportField --> LibsForExport
    BindField --> LibsForImport
```

**Sources:** [src/mach/mod.rs:66](), [src/mach/mod.rs:62](), [src/mach/mod.rs:64](), [src/mach/mod.rs:81-82](), [src/mach/mod.rs:196-223]()

The `libs` vector starts with `"self"` [src/mach/mod.rs:184]() representing the current binary, followed by all dependent libraries extracted from dylib load commands. This ordering is critical for the import and export methods, which use library indices to reference dependencies.

## Debug Formatting

The `MachO` struct's `Debug` implementation includes computed symbol information:

```mermaid
graph LR
    DebugImpl["fmt::Debug for MachO<br/>line 85-101"]
    CollectSymbols["self.symbols().collect::<Vec<_>><br/>line 97"]
    GetExports["self.exports()<br/>line 98"]
    GetImports["self.imports()<br/>line 99"]
    
    DebugImpl --> CollectSymbols
    DebugImpl --> GetExports
    DebugImpl --> GetImports
```

**Sources:** [src/mach/mod.rs:85-101]()

This implementation eagerly evaluates all three symbol systems when the `MachO` struct is formatted for debugging, providing a complete view of the binary's symbol information.

## Lossy Parsing Mode

The symbol parsing systems support lossy mode, which continues parsing even when individual components fail:

```mermaid
flowchart TD
    ParseCall["MachO::parse_impl(bytes, offset, lossy)"]
    ParseSymtab["symbols::Symbols::parse"]
    SymtabOk["Ok(s)"]
    SymtabErr["Err(e)"]
    CheckLossy1{"lossy?"}
    SetSymbols["symbols = Some(s)"]
    LogDebug["debug!('Symtab failed: {e}')"]
    ReturnErr["return Err(e)"]
    
    ParseCall --> ParseSymtab
    ParseSymtab --> SymtabOk
    ParseSymtab --> SymtabErr
    SymtabOk --> SetSymbols
    SymtabErr --> CheckLossy1
    CheckLossy1 -->|"Yes"| LogDebug
    CheckLossy1 -->|"No"| ReturnErr
```

**Sources:** [src/mach/mod.rs:202-210]()

Lossy mode is activated by calling `MachO::parse_lossy()` [src/mach/mod.rs:155-157]() instead of `MachO::parse()` [src/mach/mod.rs:150-152](). This mode is useful for analyzing malformed or corrupted binaries where symbol information may be damaged but other parts of the binary remain parseable.

The same lossy pattern applies to dylib name extraction [src/mach/mod.rs:211-223]() and rpath parsing [src/mach/mod.rs:224-232](), ensuring that failures in individual load commands don't prevent the entire binary from being parsed.

## Relocation Information

While not strictly part of the symbol system, relocations are closely related to symbols and dynamic linking. The `MachO` struct provides a method to iterate relocations:

```mermaid
flowchart TD
    RelocCall["MachO::relocations() -> Result<Vec<...>>"]
    IterSegments["Iterate self.segments<br/>line 123"]
    IterSections["Iterate segment sections<br/>line 124"]
    CheckRelocs{"section.nreloc > 0?"}
    CreateIter["section.iter_relocations(self.data, self.ctx)<br/>line 127"]
    PushVec["relocs.push((j, iter, section))<br/>line 127"]
    Continue["Continue"]
    ReturnVec["Ok(relocs)"]
    
    RelocCall --> IterSegments
    IterSegments --> IterSections
    IterSections --> CheckRelocs
    CheckRelocs -->|"Yes"| CreateIter
    CheckRelocs -->|"No"| Continue
    CreateIter --> PushVec
    PushVec --> Continue
    Continue --> IterSections
    IterSegments --> ReturnVec
```

**Sources:** [src/mach/mod.rs:118-132]()

The method returns a vector of tuples containing:
1. The section index within its segment
2. A `RelocationIterator` for lazy iteration over relocations
3. The `Section` struct containing relocation metadata

Each section maintains its relocation count (`nreloc`) and file offset (`reloff`) [src/mach/segment.rs:60-61](), which are used to construct the `RelocationIterator` [src/mach/segment.rs:77-95]().

## Object File Symbols

Relocatable object files (identified by `header.filetype == MH_OBJECT`) typically contain extensive symbol information for linking. The `MachO::is_object_file()` method [src/mach/mod.rs:106-108]() can be used to determine if a binary is an object file that may require special symbol handling.

Object files generally have:
- Complete symbol tables with local symbols
- Relocation entries for all external references
- No export trie or bind information (not yet linked)

---

# Page: Archive Format Support

# Archive Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ar.rs](examples/ar.rs)
- [examples/dyldinfo.rs](examples/dyldinfo.rs)
- [examples/lipo.rs](examples/lipo.rs)
- [examples/rdr.rs](examples/rdr.rs)
- [examples/scroll.rs](examples/scroll.rs)
- [src/archive/mod.rs](src/archive/mod.rs)
- [src/error.rs](src/error.rs)
- [tests/archive.rs](tests/archive.rs)
- [tests/compare_dyldinfos.rs](tests/compare_dyldinfos.rs)
- [tests/macho.rs](tests/macho.rs)

</details>



This page documents goblin's support for parsing Unix archive files (`.a` files), commonly used as static libraries. Archives are container formats that bundle multiple object files together with a symbol index for efficient linking. For information about parsing object files contained within archives, see the format-specific pages: [ELF Format Support](#4), [Mach-O Format Support](#6), or [PE Format Support](#5).

Sources: [src/archive/mod.rs:1-7]()

## Overview

Goblin supports three archive format variants:

| Variant | Index Format | Extended Names | Primary Use |
|---------|-------------|----------------|-------------|
| SysV/GNU | `/` member with big-endian offsets | `//` member with name table | Unix, Linux, GNU toolchains |
| BSD | `__.SYMDEF` or `__.SYMDEF SORTED` | `#1/<len>` prefix in member data | BSD systems, macOS |
| Windows | `/` member with little-endian structure | Same as SysV | Windows linkers (MSVC, MinGW) |

All formats share the same basic structure: an 8-byte magic number `!<arch>\n` followed by a sequence of members, each with a 60-byte header followed by member data aligned to 2-byte boundaries.

Sources: [src/archive/mod.rs:1-7](), [src/archive/mod.rs:18-20](), [src/archive/mod.rs:421-431]()

## Archive File Structure

```mermaid
graph TB
    File["Archive File"]
    Magic["Magic: '!<arch>\\n'<br/>8 bytes"]
    
    Index1["Symbol Index Member<br/>(optional)"]
    Index1Hdr["Header: identifier='/'"]
    Index1Data["Index Data<br/>(format varies)"]
    
    Index2["Second Index Member<br/>(Windows only)"]
    Index2Hdr["Header: identifier='/'"]
    Index2Data["Windows Linker Data"]
    
    NameTable["Name Table Member<br/>(SysV optional)"]
    NameTableHdr["Header: identifier='//'"]
    NameTableData["Newline-delimited names"]
    
    Member1["Object File Member 1"]
    Member1Hdr["MemberHeader<br/>60 bytes"]
    Member1Data["Member Data<br/>(ELF/Mach-O/COFF)"]
    
    Member2["Object File Member 2"]
    Member2Hdr["MemberHeader<br/>60 bytes"]
    Member2Data["Member Data"]
    
    Padding1["Padding<br/>(if needed)"]
    Padding2["Padding<br/>(if needed)"]
    
    File --> Magic
    Magic --> Index1
    Index1 --> Index1Hdr
    Index1Hdr --> Index1Data
    Index1Data --> Index2
    Index2 --> Index2Hdr
    Index2Hdr --> Index2Data
    Index2Data --> NameTable
    NameTable --> NameTableHdr
    NameTableHdr --> NameTableData
    NameTableData --> Member1
    Member1 --> Member1Hdr
    Member1Hdr --> Member1Data
    Member1Data --> Padding1
    Padding1 --> Member2
    Member2 --> Member2Hdr
    Member2Hdr --> Member2Data
    Member2Data --> Padding2
```

**Archive File Structure**: Each archive begins with the magic signature, followed by optional special members (symbol indices, name table), then regular object file members. All members are 2-byte aligned with padding inserted as needed.

Sources: [src/archive/mod.rs:18-20](), [src/archive/mod.rs:44-59](), [src/archive/mod.rs:448-508]()

## Member Header Format

The `MemberHeader` structure defines the metadata for each archive member:

```mermaid
graph LR
    subgraph MemberHeader["MemberHeader (60 bytes, repr(C))"]
        Identifier["identifier[16]<br/>ASCII, space-padded"]
        Timestamp["timestamp[12]<br/>Decimal ASCII"]
        OwnerID["owner_id[6]<br/>Decimal ASCII"]
        GroupID["group_id[6]<br/>Decimal ASCII"]
        Mode["mode[8]<br/>Octal ASCII"]
        FileSize["file_size[10]<br/>Decimal ASCII"]
        Terminator["terminator[2]<br/>0x60 0x0A"]
    end
    
    Identifier --> Timestamp
    Timestamp --> OwnerID
    OwnerID --> GroupID
    GroupID --> Mode
    Mode --> FileSize
    FileSize --> Terminator
```

**Member Header Layout**: All numeric fields are stored as ASCII strings, right-padded with spaces. The identifier field contains the member name or a reference to an extended name.

| Field | Offset | Size | Format | Description |
|-------|--------|------|--------|-------------|
| identifier | 0 | 16 | ASCII | Filename or name reference |
| timestamp | 16 | 12 | Decimal | Modification time (Unix timestamp) |
| owner_id | 28 | 6 | Decimal | File owner UID |
| group_id | 34 | 6 | Decimal | File group GID |
| mode | 40 | 8 | Octal | File permissions |
| file_size | 48 | 10 | Decimal | Size of member data (excluding header) |
| terminator | 58 | 2 | Binary | Fixed bytes: `0x60 0x0A` |

Sources: [src/archive/mod.rs:22-59](), [src/archive/mod.rs:67]()

## Archive Parsing Pipeline

```mermaid
flowchart TD
    Start["Archive::parse(buffer)"]
    CheckMagic["Check magic number<br/>'!<arch>\\n'"]
    InitStructures["Initialize:<br/>member_array<br/>index<br/>index_type<br/>sysv_name_index"]
    
    LoopStart["While offset < buffer.len()"]
    AlignOffset["Align offset to<br/>2-byte boundary"]
    ParseMember["Member::parse(buffer, offset)"]
    
    CheckName{"Check member<br/>identifier"}
    
    IndexMember["identifier == '/'"]
    ParseSysV["Index::parse_sysv_index()<br/>Set index_type = SysV"]
    ParseWindows["Index::parse_windows_linker_member()<br/>Set index_type = Windows"]
    
    BSDMember["identifier == '__.SYMDEF'<br/>or '__.SYMDEF SORTED'"]
    ParseBSD["Index::parse_bsd_symdef()<br/>Set index_type = BSD"]
    
    NameTableMember["identifier == '//'"]
    ParseNameTable["NameIndex::parse()"]
    
    RegularMember["Regular member"]
    AddToArray["Add to member_array"]
    
    AdvanceOffset["offset += member.size()"]
    
    BuildMaps["Build members hashmap<br/>Build symbol_index hashmap<br/>Resolve extended names"]
    
    ReturnArchive["Return Archive"]
    ErrorReturn["Return Error"]
    
    Start --> CheckMagic
    CheckMagic -->|Valid| InitStructures
    CheckMagic -->|Invalid| ErrorReturn
    InitStructures --> LoopStart
    
    LoopStart -->|More data| AlignOffset
    LoopStart -->|Done| BuildMaps
    
    AlignOffset --> ParseMember
    ParseMember --> CheckName
    
    CheckName --> IndexMember
    CheckName --> BSDMember
    CheckName --> NameTableMember
    CheckName --> RegularMember
    
    IndexMember -->|First '/'| ParseSysV
    IndexMember -->|Second '/'| ParseWindows
    ParseSysV --> AdvanceOffset
    ParseWindows --> AdvanceOffset
    
    BSDMember --> ParseBSD
    ParseBSD --> AdvanceOffset
    
    NameTableMember --> ParseNameTable
    ParseNameTable --> AdvanceOffset
    
    RegularMember --> AddToArray
    AddToArray --> AdvanceOffset
    
    AdvanceOffset --> LoopStart
    
    BuildMaps --> ReturnArchive
```

**Archive Parsing Flow**: The parser identifies special members (symbol indices, name tables) by their identifier field and processes them separately from regular object file members. The order of special members determines the archive format variant.

Sources: [src/archive/mod.rs:448-544]()

## Member Representation

The `Member` struct represents a parsed archive member with resolved name and location information:

```mermaid
classDiagram
    class Member {
        +Header header
        +u64 header_offset
        +u64 offset
        +Option~str~ bsd_name
        +Option~str~ sysv_name
        +parse(buffer, offset) Member
        +size() usize
        +extended_name() str
        +raw_name() str
    }
    
    class Header {
        +str name
        +usize size
    }
    
    Member --> Header : contains
    
    note for Member "offset points to member data\nheader_offset points to header\nNames resolved from BSD/SysV extensions"
```

**Member Structure**: Each member tracks both the raw header name and any extended name resolution from BSD or SysV naming schemes.

### Extended Name Handling

Different archive variants handle long filenames differently:

**SysV/GNU Extended Names** (`identifier` starts with `/`):
- Member identifier is `/N` where N is a decimal offset into the name table
- Name table is a special member with identifier `//`
- Names in table are newline-delimited
- Example: identifier `/42` → lookup offset 42 in name table

**BSD Extended Names** (`identifier` is `#1/<len>`):
- Identifier encodes the length of the filename
- The actual filename follows immediately after the header (before member data)
- The filename is subtracted from the reported file size
- Example: `#1/24` → next 24 bytes are the filename

Sources: [src/archive/mod.rs:93-195](), [src/archive/mod.rs:127-146](), [src/archive/mod.rs:163-177](), [src/archive/mod.rs:369-415]()

## Symbol Index Formats

Archive symbol indices provide fast lookup from symbol names to the archive members that define them. Goblin supports three distinct formats:

### SysV/GNU Symbol Index

```mermaid
graph TB
    subgraph SysVIndex["SysV Index Member (identifier='/')"]
        Count["Symbol Count<br/>4 bytes, big-endian u32"]
        Offsets["Member Offsets<br/>count * 4 bytes<br/>big-endian u32 array"]
        Strings["String Table<br/>null-terminated strings"]
    end
    
    Count --> Offsets
    Offsets --> Strings
    
    note1["Each offset points to the<br/>header_offset of a member"]
    note2["Symbol i at Offsets[i]<br/>has name Strings[i]"]
    
    Offsets -.-> note1
    Strings -.-> note2
```

**SysV Index Structure**: Symbol count followed by archive offsets (big-endian), then null-terminated symbol names in the same order.

Sources: [src/archive/mod.rs:210-239]()

### BSD Symbol Index

```mermaid
graph TB
    subgraph BSDIndex["BSD Index Member (identifier='__.SYMDEF' or '__.SYMDEF SORTED')"]
        EntryBytes["Entry Table Size<br/>4 bytes, little-endian u32"]
        Entries["Entry Table<br/>entries * 8 bytes"]
        StringBytes["String Table Size<br/>4 bytes, little-endian u32"]
        Strings["String Table<br/>null-terminated strings"]
    end
    
    subgraph Entry["Each Entry (8 bytes)"]
        StrOffset["String Offset<br/>4 bytes, LE u32"]
        MemOffset["Member Offset<br/>4 bytes, LE u32"]
    end
    
    EntryBytes --> Entries
    Entries --> Entry
    Entry --> StringBytes
    StringBytes --> Strings
    
    note1["String offset is relative<br/>to start of string table"]
    note2["Member offset is absolute<br/>archive offset"]
    
    StrOffset -.-> note1
    MemOffset -.-> note2
```

**BSD Index Structure**: Entries table with parallel string offsets and member offsets, followed by string table. Uses little-endian encoding throughout.

Sources: [src/archive/mod.rs:242-315]()

### Windows Second Linker Member

```mermaid
graph TB
    subgraph WindowsIndex["Windows Index Member (second '/' member)"]
        MemberCount["Member Count<br/>4 bytes, little-endian u32"]
        MemberOffsets["Member Offsets<br/>count * 4 bytes, LE u32"]
        SymbolCount["Symbol Count<br/>4 bytes, little-endian u32"]
        SymbolIndices["Symbol Indices<br/>count * 2 bytes, LE u16"]
        Strings["String Table<br/>null-terminated strings"]
    end
    
    MemberCount --> MemberOffsets
    MemberOffsets --> SymbolCount
    SymbolCount --> SymbolIndices
    SymbolIndices --> Strings
    
    note1["SymbolIndices[i] is 1-based<br/>index into MemberOffsets"]
    note2["First member = 1, not 0"]
    
    SymbolIndices -.-> note1
    SymbolIndices -.-> note2
```

**Windows Index Structure**: Two-level indirection—symbol indices point to member offsets which point to actual archive members. Extends the SysV format with more efficient indexing.

Sources: [src/archive/mod.rs:317-362]()

## Archive API

The `Archive` struct provides methods for accessing archive contents:

```mermaid
classDiagram
    class Archive {
        -Vec~Member~ member_array
        -BTreeMap~str, usize~ members
        -BTreeMap~str, usize~ symbol_index
        +parse(buffer) Result~Archive~
        +get(member_name) Option~Member~
        +get_at(index) Option~Member~
        +len() usize
        +extract(member_name, buffer) Result~bytes~
        +summarize() Vec~(str, Member, Vec~str~)~
        +members() Vec~str~
        +member_of_symbol(symbol) Option~str~
    }
    
    class Member {
        +Header header
        +u64 header_offset
        +u64 offset
        +extended_name() str
    }
    
    Archive --> Member : contains many
```

**Archive Methods**: The main interface for working with parsed archives, providing both name-based and index-based access to members and symbol lookups.

### Key Operations

**Member Lookup by Name** (`Archive::get`):
```rust
// Get member by extended name
let member = archive.get("myobject.o")?;
```

**Member Lookup by Index** (`Archive::get_at`):
```rust
// Get member by position (order in file)
let first_member = archive.get_at(0)?;
```

**Extract Member Data** (`Archive::extract`):
```rust
// Extract raw bytes for a member
let bytes = archive.extract("myobject.o", buffer)?;
// Parse extracted object file
let elf = goblin::elf::Elf::parse(bytes)?;
```

**Symbol Resolution** (`Archive::member_of_symbol`):
```rust
// Find which member defines a symbol
if let Some(member_name) = archive.member_of_symbol("_start") {
    println!("_start defined in: {}", member_name);
}
```

**Archive Summary** (`Archive::summarize`):
```rust
// Get (name, member, symbols) for all members
for (name, member, symbols) in archive.summarize() {
    println!("{}: {} symbols", name, symbols.len());
}
```

Sources: [src/archive/mod.rs:437-615]()

## Format Detection and Compatibility

Archive format detection is automatic based on the structure of symbol index members:

```mermaid
flowchart TD
    Start["Parsing special members"]
    
    FirstSlash["First '/' member"]
    CheckIndexType{"index_type<br/>state?"}
    SetSysV["index_type = SysV<br/>Parse as SysV index"]
    SetWindows["index_type = Windows<br/>Parse as Windows extension"]
    ErrorBSD["Error: SysV after BSD"]
    ErrorMulti["Error: >2 Windows members"]
    
    BSDSymdef["'__.SYMDEF' member"]
    CheckNone{"index_type<br/>== None?"}
    SetBSD["index_type = BSD<br/>Parse as BSD index"]
    ErrorSysV["Error: BSD after SysV"]
    
    Start --> FirstSlash
    Start --> BSDSymdef
    
    FirstSlash --> CheckIndexType
    CheckIndexType -->|None| SetSysV
    CheckIndexType -->|SysV| SetWindows
    CheckIndexType -->|BSD| ErrorBSD
    CheckIndexType -->|Windows| ErrorMulti
    
    BSDSymdef --> CheckNone
    CheckNone -->|Yes| SetBSD
    CheckNone -->|No| ErrorSysV
```

**Format Detection Logic**: The parser maintains state about which index format has been encountered. Mixed formats are rejected as malformed.

Format compatibility guarantees:

| Archive Type | Can Parse | Notes |
|--------------|-----------|-------|
| SysV/GNU (.a) | ✓ | Standard Unix archives |
| SysV + Windows extension | ✓ | Second `/` member |
| BSD (.a) | ✓ | `__.SYMDEF` or `__.SYMDEF SORTED` |
| Mixed SysV+BSD | ✗ | Returns `Error::Malformed` |
| Mixed BSD+SysV | ✗ | Returns `Error::Malformed` |

Sources: [src/archive/mod.rs:471-508]()

## Error Handling

Common parsing errors:

| Error Type | Cause | Example |
|------------|-------|---------|
| `Error::BadMagic` | Invalid magic number | Not an archive file |
| `Error::Malformed` | Invalid structure | "SysV index occurs after BSD index" |
| `Error::BufferTooShort` | Index size exceeds buffer | Truncated or corrupted index |
| `Error::Scroll` | Read error | Buffer too small for header |

The parser validates:
- Magic number matches `!<arch>\n`
- Symbol index counts don't exceed buffer capacity
- Member offsets are valid
- Extended name references resolve correctly
- Format consistency (no mixed SysV/BSD indices)

Sources: [src/archive/mod.rs:452-454](), [src/archive/mod.rs:224-226](), [src/archive/mod.rs:282-284](), [src/archive/mod.rs:328-330](), [src/archive/mod.rs:484-489](), [tests/archive.rs:679-701]()

## Usage Examples

### Basic Parsing and Member Extraction

```rust
use goblin::archive::Archive;

// Parse archive
let buffer = std::fs::read("libfoo.a")?;
let archive = Archive::parse(&buffer)?;

// List members
println!("Archive contains {} members:", archive.len());
for member_name in archive.members() {
    println!("  {}", member_name);
}

// Extract specific member
let bytes = archive.extract("object.o", &buffer)?;
let obj = goblin::Object::parse(bytes)?;
```

Sources: [examples/ar.rs:9-42](), [tests/archive.rs:38-55]()

### Symbol Lookup

```rust
// Find which member defines a symbol
if let Some(member_name) = archive.member_of_symbol("_start") {
    let member = archive.get(member_name).unwrap();
    println!("_start is in {} at offset 0x{:x}", 
             member_name, member.offset);
}
```

Sources: [tests/archive.rs:38-54](), [examples/ar.rs:28]()

### Full Archive Inspection

```rust
// Get comprehensive summary
for (name, member, symbols) in archive.summarize() {
    println!("Member: {}", name);
    println!("  Size: {} bytes", member.size());
    println!("  Offset: 0x{:x}", member.offset);
    println!("  Symbols: {}", symbols.len());
    for symbol in &symbols {
        println!("    {}", symbol);
    }
}
```

Sources: [src/archive/mod.rs:581-595](), [tests/archive.rs:68-109]()

### Iterating All Members

```rust
// Access members by index
for i in 0..archive.len() {
    if let Some(member) = archive.get_at(i) {
        let name = member.extended_name();
        // Extract and parse member
        let bytes = &buffer[member.offset as usize..][..member.size()];
        match goblin::Object::parse(bytes) {
            Ok(obj) => println!("{}: {:?}", name, obj),
            Err(e) => eprintln!("{}: parse error: {}", name, e),
        }
    }
}
```

Sources: [tests/archive.rs:94-108]()

## Implementation Notes

### Memory Efficiency

The `Archive` struct uses zero-copy parsing—all strings and data reference the original buffer via lifetimes. The internal maps use `BTreeMap` for deterministic ordering and `no_std` compatibility.

- `member_array`: Original parse order preserved
- `members`: Name → index mapping (sorted)
- `symbol_index`: Symbol → member index mapping (sorted)

Sources: [src/archive/mod.rs:437-445]()

### Alignment Handling

Archive members must start on 2-byte boundaries. The parser:
1. Checks alignment after parsing each header: `if offset & 1 == 1 { offset += 1 }`
2. Skips padding bytes inserted by the archiver
3. Member size excludes padding (size is actual data, not including alignment bytes)

Sources: [src/archive/mod.rs:40-43](), [src/archive/mod.rs:122-125](), [src/archive/mod.rs:461-463]()

### Name Resolution Priority

When multiple name schemes are present, `extended_name()` returns in order:
1. BSD extended name (`bsd_name`)
2. SysV extended name (`sysv_name`)
3. Raw identifier (trimmed)

This ensures correct behavior regardless of archive format variant.

Sources: [src/archive/mod.rs:180-188]()

---

# Page: Error Handling and Parse Modes

# Error Handling and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ar.rs](examples/ar.rs)
- [examples/rdr.rs](examples/rdr.rs)
- [examples/scroll.rs](examples/scroll.rs)
- [src/archive/mod.rs](src/archive/mod.rs)
- [src/elf/mod.rs](src/elf/mod.rs)
- [src/error.rs](src/error.rs)
- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)

</details>



This document covers the error handling system used throughout the goblin library, including the main error types, common error conditions encountered during binary parsing, and debugging techniques for troubleshooting parsing failures.

The error handling system is designed to provide meaningful diagnostics when binary parsing fails, whether due to malformed files, unsupported formats, or I/O issues. For information about the overall parsing architecture that these errors support, see [Core Architecture](#3).

## Error Type System

The goblin library uses a centralized error handling approach through the `Error` enum defined in [src/error.rs:12-24](). This enum covers all error conditions that can occur during binary parsing operations.

```mermaid
graph TD
    subgraph "Error Hierarchy"
        ErrorEnum["Error enum"]
        
        Malformed["Malformed(String)<br/>Binary structure issues"]
        BadMagic["BadMagic(u64)<br/>Invalid magic numbers"]
        Scroll["Scroll(scroll::Error)<br/>Low-level parsing errors"]
        IO["IO(std::io::Error)<br/>File system errors"]
        BufferTooShort["BufferTooShort(usize, &'static str)<br/>Insufficient buffer size"]
    end
    
    subgraph "External Error Sources"
        ScrollCrate["scroll::Error"]
        StdIO["std::io::Error"] 
        TryFromInt["TryFromIntError"]
    end
    
    ErrorEnum --> Malformed
    ErrorEnum --> BadMagic
    ErrorEnum --> Scroll
    ErrorEnum --> IO
    ErrorEnum --> BufferTooShort
    
    ScrollCrate --> Scroll
    StdIO --> IO
    TryFromInt --> Malformed
    
    subgraph "Format Detection Flow"
        RawBytes["Raw Binary Data"] --> MagicCheck["Magic Number Detection"]
        MagicCheck -->|Invalid| BadMagicError["BadMagic Error"]
        MagicCheck -->|Valid| FormatParsing["Format-Specific Parsing"]
        FormatParsing -->|Structure Issues| MalformedError["Malformed Error"]
        FormatParsing -->|Parse Failures| ScrollError["Scroll Error"]
    end
```

Sources: [src/error.rs:12-24](), [src/error.rs:50-54](), [src/error.rs:38-42](), [src/error.rs:44-48]()

## Error Variants and Use Cases

### Malformed Binary Errors

The `Malformed` variant handles structural issues within binary files where the format is recognized but the content is invalid or corrupted.

| Error Scenario | Common Causes | Example |
|---------------|---------------|---------|
| Invalid header values | Corrupted file headers | Section count exceeds reasonable limits |
| Inconsistent metadata | File truncation | String table offset beyond file size |
| Integer overflow | Malicious or corrupted data | Size fields causing arithmetic overflow |

The `Malformed` error accepts a descriptive string and is often used in conjunction with `TryFromIntError` conversions for integer validation failures [src/error.rs:44-48]().

### Magic Number Detection Errors

The `BadMagic` variant specifically handles binary format detection failures, storing the encountered magic number value for debugging purposes.

```mermaid
graph LR
    subgraph "Magic Number Detection Process"
        FileStart["File Header Bytes"] --> MagicExtract["Extract Magic Number"]
        MagicExtract --> ELFCheck["ELF Magic Check<br/>0x7F454C46"]
        MagicExtract --> PECheck["PE Magic Check<br/>MZ signature"]
        MagicExtract --> MachCheck["Mach-O Magic Check<br/>0xfeedface variants"]
        MagicExtract --> ArchiveCheck["Archive Magic Check<br/>!&lt;arch&gt;"]
        
        ELFCheck -->|Match| ELFParse["ELF Parsing"]
        PECheck -->|Match| PEParse["PE Parsing"] 
        MachCheck -->|Match| MachParse["Mach-O Parsing"]
        ArchiveCheck -->|Match| ArchiveParse["Archive Parsing"]
        
        ELFCheck -->|No Match| BadMagicCheck["BadMagic(magic_value)"]
        PECheck -->|No Match| BadMagicCheck
        MachCheck -->|No Match| BadMagicCheck
        ArchiveCheck -->|No Match| BadMagicCheck
    end
```

Sources: [src/error.rs:15-16](), [src/error.rs:62]()

### Low-Level Parsing Errors

The `Scroll` variant wraps errors from the scroll crate, which handles the low-level byte parsing operations. These errors typically indicate issues with:

- Insufficient buffer data for requested reads
- Endianness conversion problems  
- Type size alignment issues
- Invalid pointer arithmetic during parsing

The scroll error integration provides detailed context about where parsing failed within the binary structure [src/error.rs:17-18](), [src/error.rs:50-54]().

### I/O and Buffer Management Errors

Two variants handle data access issues:

**IO Errors (std feature only)**
- File not found or permission denied
- Disk read failures
- Network I/O issues for remote binaries

**BufferTooShort Errors**
- Explicit buffer size validation failures
- Tracks both required count and item type being parsed
- Provides specific context for debugging buffer allocation issues

Sources: [src/error.rs:19-24](), [src/error.rs:37-42](), [src/error.rs:64]()

## Error Propagation and Conversion

The error system implements automatic conversions from common external error types using the `From` trait:

```mermaid
graph TD
    subgraph "Error Conversion Chain"
        ExtError["External Errors"]
        GoblinError["goblin::Error"]
        
        subgraph "External Error Types"
            IOErr["std::io::Error"]
            ScrollErr["scroll::Error"] 
            IntErr["TryFromIntError"]
        end
        
        subgraph "Goblin Error Variants"
            IOVariant["Error::IO"]
            ScrollVariant["Error::Scroll"]
            MalformedVariant["Error::Malformed"]
        end
        
        IOErr --> IOVariant
        ScrollErr --> ScrollVariant
        IntErr --> MalformedVariant
        
        IOVariant --> GoblinError
        ScrollVariant --> GoblinError
        MalformedVariant --> GoblinError
    end
    
    subgraph "Result Type Usage"
        ParseResult["Result&lt;ParsedBinary&gt;"] --> ErrorOrSuccess{"Success or Error?"}
        ErrorOrSuccess -->|Error| ErrorHandling["Error Handling"]
        ErrorOrSuccess -->|Success| BinaryAnalysis["Binary Analysis"]
    end
```

Sources: [src/error.rs:37-54](), [src/error.rs:69-70]()

## Common Error Patterns by Format

Different binary formats exhibit characteristic error patterns:

### ELF Format Errors
- Section header table corruption leading to `Malformed` errors
- Dynamic symbol resolution failures causing `Scroll` errors
- Invalid program header alignments

### PE Format Errors  
- Import table corruption with invalid RVA values
- Certificate table parsing failures
- Resource directory traversal issues

### Mach-O Format Errors
- Load command size inconsistencies
- Fat binary architecture enumeration failures
- Symbol table offset validation errors

### Archive Format Errors
- Member header parsing failures
- Symbol index corruption
- Long filename handling issues

Sources: Based on error handling patterns throughout the codebase

## Debugging and Diagnostics

### Error Display Implementation

The `Display` trait implementation provides human-readable error messages that include relevant context:

- Magic number values are displayed in hexadecimal format
- Malformed errors include the descriptive message
- Buffer errors specify both the count and item type needed
- Underlying errors from scroll and I/O are preserved

[src/error.rs:56-67]()

### Error Source Chain

The `Error::source()` implementation maintains the error chain for debugging, allowing access to underlying `std::io::Error` and `scroll::Error` instances where applicable [src/error.rs:26-35]().

### Feature-Dependent Error Handling

Error handling behavior varies based on feature flags:

| Feature | Impact | Error Types Available |
|---------|--------|----------------------|
| `std` | Full I/O error support | All variants including `IO` |
| `alloc` | String-based error messages | `Malformed` with full context |
| `no_std` | Minimal error context | Core variants only |

Sources: [src/error.rs:20](), [src/error.rs:37]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/elf/program_header.rs](src/elf/program_header.rs)
- [src/elf/sym.rs](src/elf/sym.rs)
- [src/lib.rs](src/lib.rs)

</details>



This document covers advanced usage patterns, cross-platform considerations, performance optimization, and specialized deployment scenarios for the goblin binary parsing library. For basic usage and format-specific parsing, see [Getting Started](#2), [ELF Format Support](#4), [PE Format Support](#5), and [Mach-O Format Support](#6).

## Feature-Based Compilation System

Goblin uses an extensive feature flag system to enable precise control over compilation targets and binary size. This system allows the library to be tailored for different use cases from embedded kernels to full binary analysis tools.

### Core Feature Architecture

The feature system is organized into three main categories:

```mermaid
graph TB
    subgraph "Core Runtime Features"
        std["std<br/>File I/O, heap allocation"]
        alloc["alloc<br/>Vec, BTreeMap, collections"]
        nostd["no_std<br/>Kernel/embedded mode"]
    end
    
    subgraph "Binary Format Features"
        elf32["elf32"]
        elf64["elf64"]
        pe32["pe32"] 
        pe64["pe64"]
        te["te<br/>UEFI Terse Executable"]
        mach32["mach32"]
        mach64["mach64"]
        archive["archive<br/>Unix archives"]
    end
    
    subgraph "Advanced Capabilities"
        endian_fd["endian_fd<br/>Cross-endian parsing"]
        log["log<br/>Debug output"]
    end
    
    std --> alloc
    alloc --> log
    
    endian_fd --> alloc
    pe32 --> alloc
    pe32 --> endian_fd
    pe64 --> alloc
    pe64 --> endian_fd
    mach32 --> alloc
    mach32 --> endian_fd
    mach64 --> alloc
    mach64 --> endian_fd
    te --> alloc
    te --> endian_fd
    archive --> alloc
```

Sources: [Cargo.toml:40-54]()

### Feature Dependency Relationships

The feature system enforces logical dependencies between capabilities:

| Feature | Dependencies | Purpose |
|---------|-------------|---------|
| `std` | `alloc`, `scroll/std` | Full standard library support |
| `alloc` | `scroll/derive`, `log` | Heap allocation support |
| `endian_fd` | `alloc` | Foreign endianness parsing |
| `pe32`/`pe64` | `alloc`, `endian_fd` | PE format support |
| `mach32`/`mach64` | `alloc`, `endian_fd`, `archive` | Mach-O format support |
| `te` | `alloc`, `endian_fd` | UEFI Terse Executable support |

### Conditional Compilation Macros

Goblin provides internal macros for feature-conditional compilation:

```rust
// Enable code only with std feature
if_std! {
    pub fn from_fd(fd: &mut File) -> Result<Self> { ... }
}

// Enable code only with alloc feature  
if_alloc! {
    pub fn to_vec(&self) -> Vec<Entry> { ... }
}

// Enable code only with all features
if_everything! {
    pub fn parse_all_formats(bytes: &[u8]) -> Object { ... }
}
```

Sources: [src/lib.rs:96-109](), [src/lib.rs:238-243]()

## Cross-Platform and Endianness Handling

### Container Abstraction

Goblin abstracts over 32-bit and 64-bit architectures using the `Container` enum and `Ctx` context system:

```mermaid
graph TB
    subgraph "Container System"
        Container["Container enum<br/>{Little, Big}"]
        Ctx["Ctx struct<br/>{container, endian}"]
        
        Container --> Ctx
        
        subgraph "Usage Contexts"
            little32["Container::Little<br/>32-bit parsing"]
            big64["Container::Big<br/>64-bit parsing"]
        end
        
        Container --> little32
        Container --> big64
    end
    
    subgraph "Endianness Support"
        LE["scroll::LE<br/>Little Endian"]
        BE["scroll::BE<br/>Big Endian"]
        NativeEndian["Native Endian"]
        
        Ctx --> LE
        Ctx --> BE
        Ctx --> NativeEndian
    end
    
    subgraph "Parsing Targets"
        ELF32["ELF32 structures"]
        ELF64["ELF64 structures"]
        PE32["PE32 structures"]
        PE64["PE64+ structures"]
        Mach32["Mach-O 32-bit"]
        Mach64["Mach-O 64-bit"]
    end
    
    little32 --> ELF32
    little32 --> PE32
    little32 --> Mach32
    big64 --> ELF64
    big64 --> PE64
    big64 --> Mach64
```

Sources: [src/lib.rs:117-206]()

### Foreign Endianness Support

The `endian_fd` feature enables parsing binaries with different endianness than the host system:

```mermaid
flowchart TD
    HostSystem["Host System<br/>(x86_64 LE)"]
    
    subgraph "Supported Target Formats"
        PowerPCBE["PowerPC BE<br/>ELF binaries"]
        MIPSBE["MIPS BE<br/>ELF binaries"]
        x86LE["x86 LE<br/>PE binaries"]
        ARM64LE["ARM64 LE<br/>Mach-O binaries"]
    end
    
    subgraph "Endian Detection"
        ElfMagic["ELF: e_ident[EI_DATA]"]
        PeMagic["PE: Always LE"]
        MachMagic["Mach-O: Magic detection"]
    end
    
    subgraph "Parsing Context"
        CtxLE["Ctx { le: LE }"]
        CtxBE["Ctx { le: BE }"]
    end
    
    HostSystem --> ElfMagic
    HostSystem --> PeMagic
    HostSystem --> MachMagic
    
    ElfMagic --> CtxLE
    ElfMagic --> CtxBE
    PeMagic --> CtxLE
    MachMagic --> CtxLE
    MachMagic --> CtxBE
    
    CtxLE --> PowerPCBE
    CtxBE --> MIPSBE
    CtxLE --> x86LE
    CtxLE --> ARM64LE
```

Sources: [src/lib.rs:248-284](), [Cargo.toml:44]()

## No-std and Embedded Usage

### Memory Management Strategies

Goblin supports multiple memory management approaches for different deployment scenarios:

| Scenario | Features | Memory Strategy | Use Cases |
|----------|----------|-----------------|-----------|
| Kernel Development | `no_std` + format-specific | Stack allocation only | Linux kernel modules, bootloaders |
| Embedded Systems | `no_std` + `alloc` | Controlled heap usage | Embedded analysis tools |
| UEFI Applications | `no_std` + `alloc` + `te` | UEFI heap | Firmware analysis |
| Analysis Tools | `std` (default) | Full heap access | Binary research, reverse engineering |

### Zero-Copy Parsing

String tables and other data structures support zero-copy access patterns:

```mermaid
graph LR
    subgraph "Zero-Copy Structures"
        Strtab["Strtab<'a><br/>String table view"]
        Sections["Section headers<br/>Slice views"]
        Symbols["Symbol tables<br/>Iterator access"]
    end
    
    subgraph "Parsing Modes"
        Unparsed["from_slice_unparsed()<br/>No validation"]
        Preparsed["parse()<br/>Validated access"]
        LazyIter["Iterator-based<br/>On-demand parsing"]
    end
    
    subgraph "Memory Sources"
        MmapFile["Memory-mapped file"]
        EmbeddedROM["Embedded ROM/Flash"]
        NetworkBuffer["Network buffer"]
    end
    
    MmapFile --> Strtab
    EmbeddedROM --> Sections
    NetworkBuffer --> Symbols
    
    Strtab --> Unparsed
    Sections --> Preparsed
    Symbols --> LazyIter
```

Sources: [src/strtab.rs:28-63](), [src/strtab.rs:64-95]()

## Performance Optimization Techniques

### Lazy Parsing Architecture

Goblin uses lazy parsing to minimize upfront costs and memory usage:

```mermaid
sequenceDiagram
    participant App as Application
    participant Parser as Object::parse()
    participant ELF as ELF Parser
    participant Sections as Section Iterator
    participant Strtab as String Table
    
    App->>Parser: parse(bytes)
    Parser->>Parser: peek_bytes() - identify format
    Parser->>ELF: ELF::parse() - parse headers only
    ELF-->>Parser: ELF struct with iterators
    Parser-->>App: Object::ELF(elf)
    
    App->>Sections: elf.section_headers.iter()
    Sections->>Sections: Lazy iteration over sections
    Sections-->>App: Section header
    
    App->>Strtab: strtab.get_at(offset)
    Strtab->>Strtab: Binary search in preparsed table
    Strtab-->>App: &str (zero-copy)
```

Sources: [src/lib.rs:308-324](), [src/strtab.rs:137-151]()

### Relocation Processing Optimization

The relocation system uses macro-generated code to avoid runtime overhead:

```mermaid
graph TB
    subgraph "Compile-Time Generation"
        Macro["elf_reloc! macro"]
        Rel32["reloc32::Rel struct"]
        Rel64["reloc64::Rel struct"]
        Rela32["reloc32::Rela struct"]
        Rela64["reloc64::Rela struct"]
    end
    
    subgraph "Runtime Parsing"
        RelocCtx["RelocCtx<br/>(is_rela, container)"]
        RelocSection["RelocSection<'a><br/>Lazy iterator"]
        RelocIterator["RelocIterator<'a><br/>Zero-alloc traversal"]
    end
    
    subgraph "Performance Features"
        ZeroCopy["Zero-copy access"]
        TypePunning["Compile-time type selection"]
        LazyLoad["Lazy section loading"]
    end
    
    Macro --> Rel32
    Macro --> Rel64
    Macro --> Rela32
    Macro --> Rela64
    
    RelocCtx --> RelocSection
    RelocSection --> RelocIterator
    
    RelocIterator --> ZeroCopy
    RelocCtx --> TypePunning
    RelocSection --> LazyLoad
```

Sources: [src/elf/reloc.rs:70-127](), [src/elf/reloc.rs:389-462]()

### String Table Optimization

String tables support both preparsed and unparsed access patterns:

| Method | Memory Usage | Access Time | Use Case |
|--------|-------------|-------------|----------|
| `from_slice_unparsed()` | O(1) | O(n) string length | Memory-constrained environments |
| `parse()` | O(n) strings | O(log n) binary search | Repeated string lookups |
| `get_unsafe()` | O(1) | O(n) string length | Trusted input, minimal overhead |

Sources: [src/strtab.rs:45-63](), [src/strtab.rs:69-88]()

## Advanced Error Handling and Diagnostics

### Error Context Preservation

Goblin's error system preserves parsing context for debugging:

```mermaid
graph TB
    subgraph "Error Categories"
        Malformed["Error::Malformed<br/>Invalid structure"]
        BufferTooShort["Error::BufferTooShort<br/>Incomplete data"]
        ScrollError["Error::Scroll<br/>Low-level parsing"]
        IOError["Error::IO<br/>File system errors"]
    end
    
    subgraph "Context Information"
        FileOffset["Byte offset in file"]
        ExpectedSize["Expected vs actual size"]
        StructureName["Parsing context"]
        ErrorMessage["Descriptive message"]
    end
    
    subgraph "Recovery Strategies"
        Permissive["Permissive parsing mode"]
        PartialParse["Partial structure recovery"]
        ErrorContinuation["Continue with defaults"]
    end
    
    Malformed --> FileOffset
    BufferTooShort --> ExpectedSize
    ScrollError --> StructureName
    IOError --> ErrorMessage
    
    FileOffset --> Permissive
    ExpectedSize --> PartialParse
    StructureName --> ErrorContinuation
```

Sources: [src/error.rs](), [README.md:40-42]()

### Bounds Checking and Safety

All parsing operations include comprehensive bounds checking:

```mermaid
flowchart TD
    Input["Input bytes"]
    
    subgraph "Validation Layers"
        MagicCheck["Magic number validation"]
        SizeCheck["Structure size validation"] 
        OffsetCheck["Pointer/offset bounds check"]
        CapacityCheck["Allocation bounds check"]
    end
    
    subgraph "Safety Guarantees"
        NoUB["No undefined behavior"]
        NoOOB["No out-of-bounds access"]
        NoArith["No integer overflow"]
        NoDoS["DoS attack protection"]
    end
    
    Input --> MagicCheck
    MagicCheck --> SizeCheck
    SizeCheck --> OffsetCheck
    OffsetCheck --> CapacityCheck
    
    MagicCheck --> NoUB
    SizeCheck --> NoOOB
    OffsetCheck --> NoArith
    CapacityCheck --> NoDoS
```

Sources: [CHANGELOG.md:162](), [src/strtab.rs:69-79]()

## Context System and Container Abstraction

### Unified Parsing Context

The `Ctx` system provides a unified interface for handling different architectures and endianness:

```mermaid
graph TB
    subgraph "Context Components"
        CtxStruct["Ctx struct"]
        Container["container: Container"]
        Endian["le: scroll::Endian"]
    end
    
    subgraph "Context Methods"
        IsBig["is_big() -> bool"]
        IsLittleEndian["is_little_endian() -> bool"]
        Size["size() -> usize"]
        New["new(container, endian)"]
    end
    
    subgraph "Usage in Parsing"
        DynParse["Dynamic::parse(bytes, ctx)"]
        RelocParse["Reloc::parse(bytes, ctx)"] 
        SymParse["Sym::parse(bytes, ctx)"]
        SectionParse["Section::parse(bytes, ctx)"]
    end
    
    CtxStruct --> Container
    CtxStruct --> Endian
    
    CtxStruct --> IsBig
    CtxStruct --> IsLittleEndian
    CtxStruct --> Size
    CtxStruct --> New
    
    CtxStruct --> DynParse
    CtxStruct --> RelocParse
    CtxStruct --> SymParse
    CtxStruct --> SectionParse
```

Sources: [src/lib.rs:149-206](), [src/elf/dynamic.rs:356-367]()

### Type-Safe Format Dispatch

The Object enum enables type-safe dispatch while maintaining zero-cost abstractions:

```mermaid
graph LR
    subgraph "Format Detection"
        PeekBytes["peek_bytes(bytes[0..16])"]
        HintEnum["Hint enum"]
        FormatDecision["Format-specific parser"]
    end
    
    subgraph "Object Variants"
        ObjELF["Object::Elf(elf::Elf)"]
        ObjPE["Object::PE(pe::PE)"]
        ObjMach["Object::Mach(mach::Mach)"]
        ObjArchive["Object::Archive(archive::Archive)"]
        ObjUnknown["Object::Unknown(magic)"]
    end
    
    subgraph "Type Safety"
        MatchPattern["match object { ... }"]
        TypedAccess["Compile-time method dispatch"]
        NoRuntimeCost["Zero-cost abstractions"]
    end
    
    PeekBytes --> HintEnum
    HintEnum --> FormatDecision
    FormatDecision --> ObjELF
    FormatDecision --> ObjPE
    FormatDecision --> ObjMach
    FormatDecision --> ObjArchive
    FormatDecision --> ObjUnknown
    
    ObjELF --> MatchPattern
    MatchPattern --> TypedAccess
    TypedAccess --> NoRuntimeCost
```

Sources: [src/lib.rs:286-325](), [src/lib.rs:246-284]()

---

# Page: Feature Flags and no_std Support

# Feature Flags and no_std Support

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



## Purpose and Scope

This document describes goblin's feature flag system and its support for `no_std` environments. It covers the three capability layers (base, `alloc`, `std`), format-specific feature flags, feature dependencies, and conditional compilation patterns used throughout the codebase. This enables goblin to compile for diverse environments from bare-metal kernels to full-featured analysis tools.

For information about the overall architecture and parsing mechanisms, see [Core Architecture](#3). For specific format parsing capabilities, see [ELF Format Support](#4), [PE Format Support](#5), and [Mach-O Format Support](#6).

## Feature Flag Architecture

Goblin employs a sophisticated feature flag system that allows granular control over which code is compiled. The system is organized into three dimensions: capability layers, format features, and cross-cutting features.

```mermaid
graph TB
    subgraph "Capability Layers"
        Base["Base Layer<br/>(no features)<br/>no_std compatible"]
        Alloc["alloc Layer<br/>(+alloc feature)<br/>heap-based parsing"]
        Std["std Layer<br/>(+std feature)<br/>file I/O"]
    end
    
    subgraph "Format Features"
        ELF32["elf32"]
        ELF64["elf64"]
        MACH32["mach32"]
        MACH64["mach64"]
        PE32["pe32"]
        PE64["pe64"]
        TE["te"]
        ARCH["archive"]
    end
    
    subgraph "Cross-cutting Features"
        EndianFD["endian_fd"]
    end
    
    Base -->|"enables"| Alloc
    Alloc -->|"enables"| Std
    
    Alloc -.->|"required by"| MACH32
    Alloc -.->|"required by"| MACH64
    Alloc -.->|"required by"| PE32
    Alloc -.->|"required by"| PE64
    Alloc -.->|"required by"| TE
    Alloc -.->|"required by"| ARCH
    Alloc -.->|"required by"| EndianFD
    
    EndianFD -.->|"required by"| MACH32
    EndianFD -.->|"required by"| MACH64
    EndianFD -.->|"required by"| PE32
    EndianFD -.->|"required by"| PE64
    EndianFD -.->|"required by"| TE
    
    ARCH -.->|"required by"| MACH32
    ARCH -.->|"required by"| MACH64
```

**Feature Dependency Matrix**: This diagram shows how capability layers enable each other and how format features depend on specific capabilities.

Sources: [Cargo.toml:35-59](), [src/lib.rs:82-109]()

## Capability Layers

### Base Layer (no_std)

The base layer provides `#[repr(C)]` struct definitions and constants without any dependencies on the Rust standard library. This layer is enabled when no features are selected.

**Core characteristics:**
- Uses `#![cfg_attr(not(feature = "std"), no_std)]` at the crate root
- Depends only on `plain` crate for POD validation
- Provides architecture-specific type definitions
- No heap allocations, no I/O operations
- Suitable for kernel-level code and embedded systems

**Key code entities:**
- `Container` and `Ctx` types: [src/lib.rs:117-206]()
- Architecture-specific structs: `elf32`, `elf64`, `mach32`, etc.
- Conditional compilation via `if_std!` macro: [src/lib.rs:95-101]()

```mermaid
graph LR
    BaseLayer["Base Layer Code"]
    Plain["plain crate<br/>POD validation"]
    Scroll["scroll crate<br/>(no default features)"]
    
    subgraph "Available in Base Layer"
        Container["container::Container<br/>container::Ctx"]
        ElfStructs["elf::header32::Header<br/>elf::header64::Header<br/>elf::sym32::Sym<br/>elf::sym64::Sym"]
        Constants["ELF constants<br/>PE constants<br/>Mach-O constants"]
    end
    
    BaseLayer --> Plain
    BaseLayer --> Scroll
    BaseLayer --> Container
    BaseLayer --> ElfStructs
    BaseLayer --> Constants
```

**Base Layer Components**: Core types and dependencies available in `no_std` mode.

Sources: [src/lib.rs:82-89](), [Cargo.toml:23-34]()

### Alloc Layer

The `alloc` layer adds heap-based collections and parsing functions while remaining `no_std` compatible. It requires the `alloc` crate from Rust's core library.

**Dependencies enabled:**
- `scroll/derive`: Enables `Pread` and `Pwrite` derive macros
- `log`: Provides warning/error logging for permissive parsing

**Key differences from base:**
- String tables (`Strtab`) can be parsed: [src/strtab.rs]()
- Symbol tables can be iterated
- Collections like `Vec` and `String` are available
- Parsing methods on structs (e.g., `Elf::parse`)

**Conditional compilation pattern:**

```mermaid
graph TB
    SourceFile["Source File"]
    
    subgraph "Conditional Blocks"
        IfAlloc["#[cfg(feature = 'alloc')]<br/>if_alloc! macro"]
        AllocCode["Vec-based parsing<br/>String tables<br/>Iterator types"]
    end
    
    subgraph "Always Compiled"
        BaseTypes["#[repr(C)] structs<br/>Constants<br/>Container/Ctx"]
    end
    
    SourceFile --> IfAlloc
    SourceFile --> BaseTypes
    IfAlloc --> AllocCode
```

**Conditional Compilation Pattern**: How `if_alloc!` macro gates heap-dependent code.

Sources: [src/lib.rs:87-89](), [src/lib.rs:103-109](), [Cargo.toml:49]()

### Std Layer

The `std` layer enables the full standard library, adding file I/O and convenience APIs. It implies `alloc`.

**Additional capabilities:**
- `std::io::Read` and `std::io::Seek` trait implementations
- `std::error::Error` trait implementation for `error::Error`
- File-based parsing methods
- `peek()` function for format detection: [src/lib.rs:276-284]()

**Dependencies:**
- Enables `scroll/std` which adds I/O traits
- Provides `std::io::Error` conversions

Sources: [src/lib.rs:84-86](), [Cargo.toml:48]()

## Format-Specific Features

Each binary format can be independently enabled or disabled at compile time.

| Feature | Dependencies | Purpose | Key Modules |
|---------|--------------|---------|-------------|
| `elf32` | None | 32-bit ELF structures | `elf::header32`, `elf::sym32`, `elf::reloc32` |
| `elf64` | None | 64-bit ELF structures | `elf::header64`, `elf::sym64`, `elf::reloc64` |
| `mach32` | `alloc`, `endian_fd`, `archive` | 32-bit Mach-O parsing | `mach::header`, `mach::load_command` |
| `mach64` | `alloc`, `endian_fd`, `archive` | 64-bit Mach-O parsing | `mach::header`, `mach::load_command` |
| `pe32` | `alloc`, `endian_fd` | 32-bit PE/COFF parsing | `pe::header`, `pe::import`, `pe::export` |
| `pe64` | `alloc`, `endian_fd` | 64-bit PE32+ parsing | `pe::header`, `pe::import`, `pe::export` |
| `te` | `alloc`, `endian_fd` | Terse Executable parsing | `pe::te` |
| `archive` | `alloc` | Unix/BSD archive parsing | `archive` |

**Module gating in code:**

```mermaid
graph TB
    LibRs["src/lib.rs"]
    
    subgraph "Format Module Gates"
        ElfGate["#[cfg(any(feature = 'elf64',<br/>feature = 'elf32'))]"]
        MachGate["#[cfg(any(feature = 'mach32',<br/>feature = 'mach64'))]"]
        PEGate["#[cfg(any(feature = 'pe32',<br/>feature = 'pe64'))]"]
        ArchiveGate["#[cfg(feature = 'archive')]"]
    end
    
    subgraph "Modules"
        ElfMod["pub mod elf"]
        MachMod["pub mod mach"]
        PEMod["pub mod pe"]
        ArchiveMod["pub mod archive"]
    end
    
    LibRs --> ElfGate
    LibRs --> MachGate
    LibRs --> PEGate
    LibRs --> ArchiveGate
    
    ElfGate --> ElfMod
    MachGate --> MachMod
    PEGate --> PEMod
    ArchiveGate --> ArchiveMod
```

**Format Module Compilation**: How format features gate entire modules.

Sources: [src/lib.rs:331-376](), [Cargo.toml:51-59]()

### ELF Features

ELF features are unique in requiring no additional dependencies beyond the base layer. This makes them ideal for kernel-level code.

**Architecture-specific re-exports:**
- [src/lib.rs:335-350](): `elf32` module exports 32-bit types
- [src/lib.rs:352-367](): `elf64` module exports 64-bit types

**Example minimal build:**
```toml
# Cargo.toml for a 64-bit kernel
[dependencies]
goblin = { version = "0.10", default-features = false, features = ["elf64"] }
```

Sources: [src/lib.rs:331-367](), [Cargo.toml:51-52]()

### Mach-O and PE Features

Mach-O and PE parsers require both `alloc` and `endian_fd` due to their complex data structures and need for foreign endianness support.

**Rationale:**
- Complex load commands and data directories require heap allocation
- Cross-platform analysis tools need to parse binaries from different architectures
- Mach-O additionally requires `archive` for fat binary support

Sources: [Cargo.toml:54-58]()

## The endian_fd Feature

The `endian_fd` feature enables parsing binaries with foreign endianness (different from the host machine). The name is historical and stands for "endian foreign data."

**Purpose:**
- Cross-platform binary analysis tools (e.g., analyzing x86 binaries on ARM)
- Building binutils that work on any host for any target
- Required by PE and Mach-O parsers which must handle multiple architectures

**Key code patterns:**
- Uses `scroll::Pread` with explicit `Endian` context
- `Ctx` type carries endianness information: [src/lib.rs:149-205]()
- Format parsers use context-aware reading

```mermaid
graph LR
    HostMachine["Host Machine<br/>(Little Endian)"]
    Binary["Binary File<br/>(Big Endian)"]
    
    subgraph "With endian_fd"
        Ctx["container::Ctx<br/>{le: Endian::Big}"]
        ScrollRead["scroll::Pread<br/>with context"]
        ParsedStruct["Parsed Struct<br/>(correct values)"]
    end
    
    HostMachine --> Binary
    Binary --> Ctx
    Ctx --> ScrollRead
    ScrollRead --> ParsedStruct
```

**Foreign Endianness Parsing**: How `endian_fd` enables cross-architecture analysis.

Sources: [Cargo.toml:50](), [src/lib.rs:149-205](), [README.md:59-62]()

## Unified API and Feature Requirements

The `Object::parse` unified API and `peek_bytes` function require all features to be enabled.

**Comprehensive feature gate:**
[src/lib.rs:238-243]() defines the `if_everything!` macro:
```rust
macro_rules! if_everything {
    ($($i:item)*) => ($(
        #[cfg(all(feature = "endian_fd", feature = "elf64", feature = "elf32", 
                  feature = "pe64", feature = "pe32", feature = "te", 
                  feature = "mach64", feature = "mach32", feature = "archive"))]
        $i
    )*)
}
```

**Gated API elements:**
- `peek_bytes()`: [src/lib.rs:248-273]()
- `peek()`: [src/lib.rs:276-284]()
- `Object` enum: [src/lib.rs:286-305]()
- `Object::parse()`: [src/lib.rs:307-324]()

```mermaid
graph TB
    User["User Code"]
    
    subgraph "if_everything! Gated"
        PeekBytes["peek_bytes(bytes: &[u8; 16])<br/>-> Hint"]
        Peek["peek(fd: &mut R)<br/>-> Hint"]
        ObjectEnum["Object<'a> enum<br/>{Elf, PE, Mach, ...}"]
        ObjectParse["Object::parse(bytes)<br/>-> Object"]
    end
    
    subgraph "Format Parsers"
        ElfParse["elf::Elf::parse"]
        PEParse["pe::PE::parse"]
        MachParse["mach::Mach::parse"]
    end
    
    User --> ObjectParse
    ObjectParse --> PeekBytes
    PeekBytes --> ElfParse
    PeekBytes --> PEParse
    PeekBytes --> MachParse
    
    User -.->|"format-specific"| ElfParse
    User -.->|"feature"| PEParse
```

**Unified API Architecture**: How `Object::parse` depends on all features.

Sources: [src/lib.rs:238-324]()

## Practical Use Cases and Configurations

### Minimal Kernel Build

**Scenario:** 64-bit kernel loader that only parses ELF headers.

```toml
[dependencies]
goblin = { version = "0.10", default-features = false, features = ["elf64"] }
```

**Available APIs:**
- `elf::header64::Header`: Raw C structs
- ELF constants and type definitions
- No parsing functions, no allocations

Sources: [README.md:50-51](), [Makefile:32-36]()

### Embedded Bootloader

**Scenario:** Embedded system that loads 32-bit PE binaries with minimal heap.

```toml
[dependencies]
goblin = { version = "0.10", default-features = false, features = ["pe32", "alloc"] }
```

**Available APIs:**
- `pe::PE::parse()` function
- Import/export table parsing
- String and symbol table iteration
- No file I/O

Sources: [README.md:52-57](), [Makefile:45-48]()

### Cross-Platform Analysis Tool

**Scenario:** Binary analysis tool that handles all formats on any host.

```toml
[dependencies]
goblin = "0.10"  # All default features enabled
```

**Available APIs:**
- `Object::parse()` unified entry point
- `peek()` for format detection
- All format parsers with full capabilities
- File I/O support

Sources: [Cargo.toml:36-47](), [README.md:59-73]()

### Feature Combination Testing

The [Makefile:25-50]() defines extensive feature combination tests:

| Test Build | Features | Purpose |
|------------|----------|---------|
| `--no-default-features` | None | Base layer only |
| `features="alloc"` | `alloc` | Heap without std |
| `features="std"` | `alloc`, `std` | Full std library |
| `features="elf32 elf64"` | `elf32`, `elf64` | ELF only |
| `features="elf32 elf64 endian_fd std"` | Full ELF stack | ELF cross-platform |
| `features="mach64 mach32 std"` | Mach-O stack | macOS/iOS binaries |

Sources: [Makefile:25-50]()

## Conditional Compilation Patterns

### Macro-Based Gating

Goblin uses internal macros to reduce boilerplate in conditional compilation:

**if_std! macro:** [src/lib.rs:95-101]()
```rust
macro_rules! if_std {
    ($($i:item)*) => ($(
        #[cfg(feature = "std")]
        $i
    )*)
}
```

**if_alloc! macro:** [src/lib.rs:103-109]()
```rust
macro_rules! if_alloc {
    ($($i:item)*) => ($(
        #[cfg(feature = "alloc")]
        $i
    )*)
}
```

**Usage pattern:**
```rust
if_std! {
    pub fn parse_from_file(path: &Path) -> Result<Elf> {
        // File I/O implementation
    }
}
```

Sources: [src/lib.rs:95-109]()

### Module-Level Gating

Format modules are gated at the module declaration level:

```rust
#[cfg(any(feature = "elf64", feature = "elf32"))]
pub mod elf;

#[cfg(any(feature = "mach32", feature = "mach64"))]
pub mod mach;

#[cfg(any(feature = "pe32", feature = "pe64"))]
pub mod pe;
```

Sources: [src/lib.rs:331-376]()

### Re-export Gating

Architecture-specific re-exports use feature gates to provide type punning:

```mermaid
graph TB
    ElfMod["elf module<br/>(gated on elf32 OR elf64)"]
    
    subgraph "32-bit Re-exports"
        Elf32Gate["#[cfg(feature = 'elf32')]"]
        Elf32Mod["pub mod elf32"]
        Elf32Types["elf32::header<br/>elf32::sym<br/>elf32::reloc"]
    end
    
    subgraph "64-bit Re-exports"
        Elf64Gate["#[cfg(feature = 'elf64')]"]
        Elf64Mod["pub mod elf64"]
        Elf64Types["elf64::header<br/>elf64::sym<br/>elf64::reloc"]
    end
    
    ElfMod --> Elf32Gate
    ElfMod --> Elf64Gate
    Elf32Gate --> Elf32Mod
    Elf64Gate --> Elf64Mod
    Elf32Mod --> Elf32Types
    Elf64Mod --> Elf64Types
```

**Architecture Re-export Pattern**: How format features enable specific architecture re-exports.

Sources: [src/lib.rs:335-367]()

## Default Feature Set

The default feature set is designed for full-featured binary analysis tools:

```toml
default = [
    "std",           # Full standard library
    "elf32",         # 32-bit ELF
    "elf64",         # 64-bit ELF
    "mach32",        # 32-bit Mach-O
    "mach64",        # 64-bit Mach-O
    "pe32",          # 32-bit PE
    "pe64",          # 64-bit PE32+
    "te",            # Terse Executable
    "archive",       # Unix archives
    "endian_fd",     # Foreign endianness
]
```

This enables:
- All format parsers
- Cross-platform parsing capabilities
- File I/O and convenience APIs
- The unified `Object::parse()` API

To disable defaults and select specific features:
```toml
goblin = { version = "0.10", default-features = false, features = ["elf64"] }
```

Sources: [Cargo.toml:36-47]()

## Dependency Management

Goblin's dependencies are carefully managed to support the feature hierarchy:

| Dependency | Version | Default Features | Optional | Required By |
|------------|---------|------------------|----------|-------------|
| `plain` | 0.2.3 | Yes | No | Base layer |
| `scroll` | 0.13 | No | No | Base layer |
| `scroll/derive` | - | - | Via `alloc` | Parsing methods |
| `scroll/std` | - | - | Via `std` | I/O operations |
| `log` | 0.4 | No | Yes (via `alloc`) | Permissive parsing |

**Dependency graph:**
```mermaid
graph TB
    Goblin["goblin crate"]
    
    subgraph "Direct Dependencies"
        Plain["plain 0.2.3<br/>(always)"]
        Scroll["scroll 0.13<br/>(no default features)"]
        Log["log 0.4<br/>(via alloc feature)"]
    end
    
    subgraph "Scroll Features"
        ScrollDerive["scroll/derive<br/>(via alloc)"]
        ScrollStd["scroll/std<br/>(via std)"]
    end
    
    Goblin --> Plain
    Goblin --> Scroll
    Goblin --> Log
    
    Scroll -.->|"feature"| ScrollDerive
    Scroll -.->|"feature"| ScrollStd
```

**Dependency Feature Graph**: How goblin's feature flags control dependency features.

Sources: [Cargo.toml:23-34](), [Cargo.toml:48-50]()

## Testing Feature Combinations

The CI/CD pipeline and Makefile test various feature combinations to ensure correctness:

**CI workflow:** [.github/workflows/main.yml:54-60]()
- Runs on MSRV (1.85.0), stable, macOS, Windows 32/64
- Builds all targets including fuzzers
- Executes comprehensive feature tests via `make api`

**Make targets:** [Makefile:25-50]()
- Tests 20+ different feature combinations
- Ensures each combination compiles successfully
- Validates feature dependency constraints

Sources: [.github/workflows/main.yml:1-61](), [Makefile:25-50]()

---

# Page: Cross-Platform Binary Analysis

# Cross-Platform Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/mach/mod.rs](src/mach/mod.rs)
- [src/mach/segment.rs](src/mach/segment.rs)

</details>



## Purpose and Scope

This page explains how goblin enables parsing binary executables from foreign architectures and endianness configurations. It covers the `Container` and `Ctx` system that encodes architecture metadata, the `endian_fd` feature for foreign endianness support, magic number detection, and how parsing context propagates through the codebase. This enables use cases such as analyzing ARM binaries on x86 hosts, parsing big-endian PowerPC executables on little-endian systems, and building cross-platform binary analysis tools.

For information about feature flags and no_std support, see [Feature Flags and no_std Support](#9.1). For format-specific parsing details, see [ELF Format Support](#4), [PE Format Support](#5), and [Mach-O Format Support](#6).

---

## The Container and Ctx System

Goblin uses a two-level context system to handle architecture variations:

| Component | Purpose | Values | Meaning |
|-----------|---------|--------|---------|
| `Container` | Architecture width | `Little` / `Big` | 32-bit / 64-bit address space |
| `Ctx` | Full parsing context | `{ container, le }` | Width + endianness |
| `scroll::Endian` | Byte order | `Little` / `Big` | Little-endian / Big-endian |

The `Container` enum represents pointer width rather than endianness (confusingly named "Little" for 32-bit and "Big" for 64-bit), while `Ctx` combines this with actual byte order information from `scroll::Endian`.

```mermaid
graph TB
    subgraph "Context Hierarchy"
        Container["Container<br/>(Architecture Width)"]
        Endian["scroll::Endian<br/>(Byte Order)"]
        Ctx["Ctx<br/>(Combined Context)"]
    end
    
    subgraph "Container Values"
        Little["Container::Little<br/>32-bit architecture"]
        Big["Container::Big<br/>64-bit architecture"]
    end
    
    subgraph "Endian Values"
        LE["Endian::Little<br/>Little-endian"]
        BE["Endian::Big<br/>Big-endian"]
    end
    
    subgraph "Example Configurations"
        x86_64["x86_64 Linux<br/>Container::Big + Endian::Little"]
        ARM32["ARM32<br/>Container::Little + Endian::Little"]
        MIPS_BE["MIPS Big-Endian<br/>Container::Big + Endian::Big"]
        PPC["PowerPC<br/>Container::Big + Endian::Big"]
    end
    
    Container --> Little
    Container --> Big
    Endian --> LE
    Endian --> BE
    
    Container --> Ctx
    Endian --> Ctx
    
    Ctx --> x86_64
    Ctx --> ARM32
    Ctx --> MIPS_BE
    Ctx --> PPC
```

**Sources:** [src/lib.rs:116-206]()

### Container Definition

The `Container` enum is defined with two variants that represent architecture pointer width:

[src/lib.rs:120-147]()

```rust
pub enum Container {
    Little,  // 32-bit
    Big,     // 64-bit
}
```

The default container is determined at compile time based on the host's pointer width:

[src/lib.rs:134-147]()

**Key methods:**
- `is_big()`: Returns `true` for 64-bit architectures
- `default()`: Returns `Container::Big` on 64-bit hosts, `Container::Little` on 32-bit hosts

### Ctx Structure

The `Ctx` struct combines container size with endianness:

[src/lib.rs:149-205]()

```rust
pub struct Ctx {
    pub container: Container,
    pub le: scroll::Endian,
}
```

**Key methods:**
- `is_big()`: Whether this is a 64-bit context
- `is_little_endian()`: Whether bytes are little-endian
- `size()`: Returns pointer size (4 for 32-bit, 8 for 64-bit)
- `new(container, endian)`: Explicit construction

**Conversions:**
- `From<Container>`: Creates `Ctx` with default endianness
- `From<scroll::Endian>`: Creates `Ctx` with default container
- `Default`: Uses both defaults (host architecture + host endianness)

**Sources:** [src/lib.rs:149-205]()

---

## Foreign Endianness: The endian_fd Feature

The `endian_fd` feature enables parsing binaries with different endianness than the host system. This is essential for cross-platform binary analysis tools.

### Use Cases

| Tool Type | Scenario | Example |
|-----------|----------|---------|
| Binary analysis | Analyze ARM binaries on x86 | Parse Android app on development machine |
| Reverse engineering | Examine big-endian firmware | Parse PowerPC firmware on Intel Mac |
| Cross-platform tools | Build universal binary inspector | `bingrep` analyzing any architecture |
| Malware analysis | Analyze IoT malware samples | Parse MIPS router malware on x86 |

### Feature Requirements

Without `endian_fd`, goblin can only parse binaries matching the host's endianness using fast native operations:

```toml
# Native endianness only - fast but limited
[dependencies]
goblin = { version = "*", default-features = false, features = ["elf64"] }
```

With `endian_fd`, goblin uses `scroll`'s endian-aware parsing for any byte order:

```toml
# Foreign endianness support - required for cross-platform tools
[dependencies]
goblin = { version = "*", features = ["endian_fd"] }
```

**Sources:** [src/lib.rs:22-24](), [src/lib.rs:79-80]()

### How endian_fd Works

```mermaid
flowchart TD
    Binary["Binary Bytes<br/>from disk/memory"]
    Detect["Magic Number Detection<br/>peek_bytes()"]
    
    subgraph "Without endian_fd"
        Native["Native Read<br/>Host endianness only"]
        HostMatch{"Matches<br/>host?"}
        Success1["Parse Successfully"]
        Fail["Error:<br/>Wrong endianness"]
    end
    
    subgraph "With endian_fd"
        Ctx["Create Ctx<br/>with detected endianness"]
        ScrollParse["scroll Pread/Pwrite<br/>with Ctx.le"]
        Success2["Parse Any Endianness"]
    end
    
    Binary --> Detect
    
    Detect --> Native
    Detect --> Ctx
    
    Native --> HostMatch
    HostMatch -->|Yes| Success1
    HostMatch -->|No| Fail
    
    Ctx --> ScrollParse
    ScrollParse --> Success2
```

**Sources:** [src/lib.rs:79-80]()

---

## Magic Number Detection and Context Creation

Before parsing, goblin detects the binary format and creates an appropriate `Ctx` by examining magic numbers in the first 16 bytes.

### Detection Pipeline

```mermaid
flowchart LR
    Bytes["First 16 Bytes"]
    Peek["peek_bytes()"]
    Hint["Hint enum"]
    Parse["Format-specific parser"]
    
    subgraph "Hint Types"
        ELF["Hint::Elf<br/>{is_lsb, is_64}"]
        Mach["Hint::Mach<br/>{is_lsb, is_64}"]
        MachFat["Hint::MachFat<br/>(narches)"]
        PE["Hint::PE"]
        COFF["Hint::COFF"]
        Archive["Hint::Archive"]
        Unknown["Hint::Unknown<br/>(magic)"]
    end
    
    Bytes --> Peek
    Peek --> Hint
    Hint --> ELF
    Hint --> Mach
    Hint --> MachFat
    Hint --> PE
    Hint --> COFF
    Hint --> Archive
    Hint --> Unknown
    
    ELF --> Parse
    Mach --> Parse
    PE --> Parse
```

**Sources:** [src/lib.rs:217-236](), [src/lib.rs:245-284]()

### HintData Structure

The `HintData` struct carries endianness and architecture information extracted from magic numbers:

[src/lib.rs:217-222]()

```rust
pub struct HintData {
    pub is_lsb: bool,           // Little-endian if true
    pub is_64: Option<bool>,    // 64-bit if Some(true)
}
```

**Sources:** [src/lib.rs:217-222]()

### Magic Number Patterns

Different binary formats encode architecture metadata in their headers:

| Format | Magic Bytes | Endianness Detection | Width Detection |
|--------|-------------|---------------------|-----------------|
| ELF | `0x7F 'E' 'L' 'F'` | `EI_DATA` byte (index 5) | `EI_CLASS` byte (index 4) |
| Mach-O | `0xFEEDFACE/0xFEEDFACF` | Magic value itself | Magic value itself |
| Mach Fat | `0xCAFEBABE` | Always big-endian | Multi-arch container |
| PE | `'M' 'Z'` (DOS header) | Always little-endian | Optional header field |
| Archive | `"!<arch>\n"` | N/A (text format) | N/A |

#### ELF Magic Detection

[src/lib.rs:250-260]()

The ELF detection reads:
- Bytes 0-3: `0x7F 'E' 'L' 'F'` (ELFMAG)
- Byte 4 (EI_CLASS): `1` for 32-bit (ELFCLASS32), `2` for 64-bit (ELFCLASS64)
- Byte 5 (EI_DATA): `1` for little-endian (ELFDATA2LSB), `2` for big-endian (ELFDATA2MSB)

#### Mach-O Magic Detection

[src/mach/mod.rs:31-53]()

The `parse_magic_and_ctx()` function reads the 32-bit magic number and determines both endianness and architecture:

| Magic Value | Format | Endianness | Architecture |
|-------------|--------|-----------|--------------|
| `0xFEEDFACE` | Mach-O 32 | Little | 32-bit |
| `0xCEFAEDFE` | Mach-O 32 | Big | 32-bit |
| `0xFEEDFACF` | Mach-O 64 | Little | 64-bit |
| `0xCFFAEDFE` | Mach-O 64 | Big | 64-bit |
| `0xCAFEBABE` | Fat Binary | Big | Multi-arch |

**Sources:** [src/lib.rs:245-273](), [src/mach/mod.rs:31-53](), [src/mach/mod.rs:365-392]()

### Creating Ctx from Magic Numbers

```mermaid
flowchart TD
    Magic["Read Magic Number<br/>(first 4 bytes)"]
    
    subgraph "ELF Path"
        ELFMagic["0x7F 'ELF'"]
        ELFClass["Read EI_CLASS<br/>byte 4"]
        ELFData["Read EI_DATA<br/>byte 5"]
        ELFCtx["Ctx::new(<br/>Container from class,<br/>Endian from data)"]
    end
    
    subgraph "Mach-O Path"
        MachMagic["0xFEEDFACE/CF<br/>or byte-swapped"]
        MachParse["parse_magic_and_ctx()"]
        MachCtx["Extract endianness from magic<br/>Extract width from magic"]
    end
    
    subgraph "PE Path"
        PEMagic["'MZ' (0x5A4D)"]
        PEAssume["Assume:<br/>Little-endian always"]
        PEHeader["Parse COFF header<br/>for architecture"]
        PECtx["Ctx with<br/>Container from COFF<br/>Endian::Little"]
    end
    
    Magic --> ELFMagic
    Magic --> MachMagic
    Magic --> PEMagic
    
    ELFMagic --> ELFClass
    ELFClass --> ELFData
    ELFData --> ELFCtx
    
    MachMagic --> MachParse
    MachParse --> MachCtx
    
    PEMagic --> PEAssume
    PEAssume --> PEHeader
    PEHeader --> PECtx
```

**Sources:** [src/lib.rs:245-273](), [src/mach/mod.rs:31-53]()

---

## Ctx Propagation Through Parsing

Once created, the `Ctx` is threaded through all parsing operations, ensuring consistent interpretation of multi-byte values.

### Propagation Pattern

```mermaid
flowchart TD
    Entry["Object::parse(bytes)"]
    Peek["peek_bytes(&bytes[0..16])"]
    Hint["Determine format + Ctx"]
    
    subgraph "Format Parser"
        MachParse["Mach::parse(bytes)"]
        MachOParse["MachO::parse(bytes, offset)"]
        Magic["parse_magic_and_ctx(bytes, offset)"]
        CreateCtx["ctx = Ctx::new(container, endian)"]
        
        subgraph "Component Parsing"
            Header["header::Header::parse<br/>with ctx"]
            LoadCmd["LoadCommand::parse<br/>with ctx.le"]
            Segment["Segment::from_XX<br/>with ctx"]
            Section["Section::parse<br/>with ctx"]
            Symbol["Symbols::parse<br/>with ctx"]
        end
    end
    
    Entry --> Peek
    Peek --> Hint
    Hint --> MachParse
    MachParse --> MachOParse
    MachOParse --> Magic
    Magic --> CreateCtx
    
    CreateCtx --> Header
    CreateCtx --> LoadCmd
    CreateCtx --> Segment
    CreateCtx --> Section
    CreateCtx --> Symbol
    
    style CreateCtx fill:#e1f5ff
```

**Sources:** [src/mach/mod.rs:150-313]()

### scroll Integration

Goblin uses the `scroll` crate's `Pread` and `Pwrite` traits with `Ctx` for endian-aware parsing:

#### Reading with Context

[src/mach/mod.rs:169]()

```rust
// Read header with context (handles endianness automatically)
let header: header::Header = bytes.pread_with(*offset, ctx)?;
```

The `ctx` is passed to `pread_with`, which uses the embedded endianness (`ctx.le`) to correctly interpret multi-byte integers.

#### TryFromCtx Implementation

Format-specific types implement `scroll::ctx::TryFromCtx` to consume `Ctx`:

[src/mach/segment.rs:183-197]()

For the `Section` type, the implementation:
1. Checks `ctx.container` to determine 32-bit vs 64-bit
2. Uses `ctx.le` for endian-aware field reads
3. Returns the appropriate structure size

**Sources:** [src/mach/mod.rs:169](), [src/mach/segment.rs:183-197](), [src/mach/segment.rs:383-390]()

### Context Threading Example

Here's how `Ctx` flows through Mach-O segment parsing:

```mermaid
sequenceDiagram
    participant Parser as MachO::parse
    participant Magic as parse_magic_and_ctx
    participant Segment as Segment::from_64
    participant Section as Section TryFromCtx
    participant Data as Raw Bytes
    
    Parser->>Magic: bytes, offset
    Magic->>Magic: Read magic number
    Magic->>Magic: Determine is_lsb + is_big
    Magic-->>Parser: (magic, Some(ctx))
    
    Parser->>Parser: Store ctx
    
    Parser->>Segment: bytes, segment_cmd, offset, ctx
    Segment->>Segment: ctx.is_big() -> use 64-bit
    Segment->>Section: Iterate sections with ctx
    
    Section->>Data: pread_with(offset, ctx.le)
    Data-->>Section: Endian-correct bytes
    Section-->>Segment: Parsed section
    Segment-->>Parser: Complete segment with sections
```

**Sources:** [src/mach/mod.rs:160-313](), [src/mach/segment.rs:537-565]()

---

## Cross-Architecture Parsing Examples

### Parsing ARM Binary on x86 Host

```rust
use goblin::Object;

fn analyze_arm_binary(bytes: &[u8]) -> goblin::error::Result<()> {
    // peek_bytes automatically detects ARM's little-endian format
    // Creates Ctx { container: Big, le: Endian::Little } for ARM64
    // or Ctx { container: Little, le: Endian::Little } for ARM32
    
    match Object::parse(bytes)? {
        Object::Elf(elf) => {
            // elf.ctx contains the detected context
            // All subsequent reads use this context automatically
            println!("ARM binary with {} sections", elf.section_headers.len());
            
            // Symbol iteration uses ctx for correct interpretation
            for sym in elf.syms.iter() {
                println!("Symbol: {:?}", sym);
            }
            Ok(())
        }
        _ => Err(goblin::error::Error::Malformed("Expected ELF".into()))
    }
}
```

### Parsing Big-Endian Mach-O

```rust
use goblin::mach::Mach;

fn analyze_powerpc_macho(bytes: &[u8]) -> goblin::error::Result<()> {
    // For PowerPC Mach-O: magic 0xCEFAEDFE (big-endian 32-bit)
    // Creates Ctx { container: Little, le: Endian::Big }
    
    match Mach::parse(bytes)? {
        Mach::Binary(macho) => {
            println!("Big-endian: {}", !macho.little_endian);
            println!("32-bit: {}", !macho.is_64);
            
            // Load commands are parsed with big-endian context
            for cmd in &macho.load_commands {
                println!("Load command: {:?}", cmd);
            }
            Ok(())
        }
        _ => Err(goblin::error::Error::Malformed("Expected binary".into()))
    }
}
```

**Sources:** [src/lib.rs:307-324](), [src/mach/mod.rs:534-564]()

### Multi-Architecture Fat Binary Analysis

```rust
use goblin::mach::{Mach, SingleArch, fat};

fn analyze_universal_binary(bytes: &[u8]) -> goblin::error::Result<()> {
    match Mach::parse(bytes)? {
        Mach::Fat(multi) => {
            // Each architecture may have different endianness/width
            for (i, arch_result) in multi.into_iter().enumerate() {
                let arch = arch_result?;
                match arch {
                    SingleArch::MachO(macho) => {
                        println!("Architecture {}: {}bit, {}endian", 
                            i,
                            if macho.is_64 { "64" } else { "32" },
                            if macho.little_endian { "little" } else { "big" }
                        );
                        // Each macho has its own ctx for correct parsing
                    }
                    SingleArch::Archive(_) => {
                        println!("Architecture {} is an archive", i);
                    }
                }
            }
            Ok(())
        }
        _ => Err(goblin::error::Error::Malformed("Expected fat binary".into()))
    }
}
```

**Sources:** [src/mach/mod.rs:447-513](), [src/mach/mod.rs:534-564]()

---

## Cross-Compilation Considerations

### Host vs Target Architecture

| Concept | Definition | Example |
|---------|-----------|---------|
| Host architecture | Where the analysis tool runs | Your x86_64 Linux laptop |
| Target architecture | The binary being analyzed | ARM Android app binary |
| Native parsing | Host and target match | Analyzing x86_64 binary on x86_64 |
| Foreign parsing | Host and target differ | Analyzing ARM binary on x86_64 |

### Default Behavior

Without explicit feature selection, goblin defaults to the host architecture:

[src/lib.rs:134-147]()

```rust
#[cfg(target_pointer_width = "64")]
pub const CONTAINER: Container = Container::Big;  // 64-bit host

#[cfg(not(target_pointer_width = "64"))]
pub const CONTAINER: Container = Container::Little;  // 32-bit host
```

This means:
- On 64-bit hosts: `Container::default()` returns `Container::Big`
- On 32-bit hosts: `Container::default()` returns `Container::Little`
- Default endianness: `scroll::Endian::default()` returns host endianness

**However**, when using `Object::parse()` or format-specific parsers, the `Ctx` is **always determined from the binary itself**, not the host. The defaults only matter for manual `Ctx` construction.

**Sources:** [src/lib.rs:134-147](), [src/lib.rs:197-205]()

### Feature Dependencies for Foreign Parsing

To parse binaries from any architecture on any host, you need:

```toml
[dependencies]
goblin = { 
    version = "*",
    features = [
        "endian_fd",    # Foreign endianness support
        "elf32",        # 32-bit ELF
        "elf64",        # 64-bit ELF  
        "mach32",       # 32-bit Mach-O
        "mach64",       # 64-bit Mach-O
        "pe32",         # 32-bit PE
        "pe64",         # 64-bit PE
    ]
}
```

**Why each feature matters:**
- `endian_fd`: Enables `scroll` endian-aware parsing for foreign byte order
- `elf32`/`elf64`: Separate features allow parsing different width binaries
- `mach32`/`mach64`: Mach-O format requires explicit width features
- `pe32`/`pe64`: PE format requires both for complete coverage

Without `endian_fd`, you can still parse foreign *architectures* (32-bit on 64-bit host) but only if they match host endianness.

**Sources:** [src/lib.rs:22-24](), [src/lib.rs:79-80](), [src/lib.rs:238-242]()

### Common Cross-Platform Scenarios

| Scenario | Required Features | Notes |
|----------|------------------|-------|
| Linux tool analyzing Windows EXEs | `endian_fd`, `pe32`, `pe64` | PE is always little-endian |
| macOS tool analyzing Linux binaries | `endian_fd`, `elf32`, `elf64` | ELF can be any endianness |
| x86 host analyzing ARM IoT firmware | `endian_fd`, `elf32`, `mach32` | ARM can be big or little-endian |
| 64-bit host analyzing 32-bit binaries | `elf32`, `pe32`, `mach32` | No `endian_fd` if endianness matches |
| Universal binary analysis tool | All format + width features + `endian_fd` | Tools like `bingrep` |

**Sources:** [src/lib.rs:22-24](), [src/lib.rs:331-376]()

---

## Summary

Goblin's cross-platform binary analysis capabilities are built on:

1. **Container/Ctx System**: Encodes architecture width and byte order in a unified context object
2. **Magic Number Detection**: Automatic detection of format, endianness, and architecture from binary headers
3. **endian_fd Feature**: Enables parsing binaries with foreign endianness using `scroll`'s endian-aware operations
4. **Context Propagation**: Thread `Ctx` through all parsing operations for consistent interpretation
5. **Zero-Copy Parsing**: Use `scroll::Pread`/`Pwrite` with contexts for efficient foreign binary analysis

This design enables analyzing binaries from any architecture on any host, making goblin suitable for universal binary analysis tools, cross-platform development utilities, malware analysis, and reverse engineering workflows.

**Sources:** [src/lib.rs:116-206](), [src/lib.rs:217-284](), [src/mach/mod.rs:31-53](), [src/mach/mod.rs:150-313](), [src/mach/segment.rs:183-197]()

---

# Page: Examples and Usage Patterns

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/dyldinfo.rs](examples/dyldinfo.rs)
- [examples/lipo.rs](examples/lipo.rs)
- [src/lib.rs](src/lib.rs)
- [tests/archive.rs](tests/archive.rs)
- [tests/compare_dyldinfos.rs](tests/compare_dyldinfos.rs)
- [tests/macho.rs](tests/macho.rs)

</details>



This page provides practical examples and common usage patterns for the goblin binary parsing library. It demonstrates how to parse different binary formats, extract metadata, and use the included example programs. For architectural details about the parsing infrastructure, see [Core Architecture](#3). For format-specific parsing capabilities, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), and [Archive Format Support](#7).

## Basic Parsing Patterns

### Unified Format Detection and Parsing

The most common pattern uses `Object::parse` for automatic format detection:

```rust
use goblin::Object;
use std::fs;

fn parse_any_binary(path: &str) -> goblin::error::Result<()> {
    let buffer = fs::read(path)?;
    match Object::parse(&buffer)? {
        Object::Elf(elf) => {
            println!("ELF binary with {} sections", elf.section_headers.len());
        }
        Object::PE(pe) => {
            println!("PE binary with {} sections", pe.sections.len());
        }
        Object::Mach(mach) => {
            println!("Mach-O binary");
        }
        Object::Archive(archive) => {
            println!("Archive with {} members", archive.len());
        }
        Object::COFF(coff) => {
            println!("COFF object file");
        }
        Object::TE(te) => {
            println!("TE binary");
        }
        Object::Unknown(magic) => {
            println!("Unknown format with magic: {:#x}", magic);
        }
    }
    Ok(())
}
```

**Sources:** [src/lib.rs:308-324](), [src/lib.rs:27-61]()

### Parsing Flow Diagram

```mermaid
flowchart TB
    Bytes["Raw Bytes<br/>&[u8]"]
    Peek["peek_bytes()<br/>Examine Magic"]
    Hint["Hint enum<br/>Elf/PE/Mach/Archive"]
    Parse["Object::parse()"]
    
    subgraph "Format Dispatch"
        ElfParse["Elf::parse()"]
        PeParse["PE::parse()"]
        MachParse["Mach::parse()"]
        ArchParse["Archive::parse()"]
    end
    
    subgraph "Parsed Objects"
        ElfObj["Object::Elf"]
        PeObj["Object::PE"]
        MachObj["Object::Mach"]
        ArchObj["Object::Archive"]
    end
    
    Bytes --> Peek
    Peek --> Hint
    Hint --> Parse
    Parse --> ElfParse
    Parse --> PeParse
    Parse --> MachParse
    Parse --> ArchParse
    ElfParse --> ElfObj
    PeParse --> PeObj
    MachParse --> MachObj
    ArchParse --> ArchObj
```

**Sources:** [src/lib.rs:248-273](), [src/lib.rs:308-324]()

### Format-Specific Parsing

For performance-critical code or known formats, parse directly:

```rust
use goblin::elf::Elf;
use goblin::pe::PE;
use goblin::mach::Mach;

// ELF parsing
let elf = Elf::parse(&bytes)?;

// PE parsing
let pe = PE::parse(&bytes)?;

// Mach-O parsing (handles both single and fat binaries)
let mach = Mach::parse(&bytes)?;
```

**Sources:** [src/lib.rs:308-324]()

## ELF Examples

### Symbol Lookup Pattern

```mermaid
flowchart LR
    Elf["elf::Elf struct"]
    Dynsyms["elf.dynsyms<br/>Dynamic Symbols"]
    Syms["elf.syms<br/>Static Symbols"]
    Strtab["elf.strtab<br/>String Table"]
    
    Lookup["Symbol Lookup"]
    Name["Symbol Name"]
    
    Elf --> Dynsyms
    Elf --> Syms
    Elf --> Strtab
    Dynsyms --> Lookup
    Syms --> Lookup
    Strtab --> Name
    Lookup --> Name
```

Practical symbol lookup example:

```rust
use goblin::elf::Elf;

fn find_symbol(bytes: &[u8], name: &str) -> Option<u64> {
    let elf = Elf::parse(bytes).ok()?;
    
    // Search dynamic symbols first
    for sym in &elf.dynsyms {
        if let Some(sym_name) = elf.dynstrtab.get_at(sym.st_name) {
            if sym_name == name {
                return Some(sym.st_value);
            }
        }
    }
    
    // Then search static symbols
    for sym in &elf.syms {
        if let Some(sym_name) = elf.strtab.get_at(sym.st_name) {
            if sym_name == name {
                return Some(sym.st_value);
            }
        }
    }
    
    None
}
```

**Sources:** [src/lib.rs:27-61]()

### Extracting Dynamic Dependencies

```rust
use goblin::elf::Elf;

fn list_dependencies(bytes: &[u8]) -> Vec<String> {
    let elf = Elf::parse(bytes).expect("parse ELF");
    
    // Access the dynamic section's library list
    elf.libraries
        .iter()
        .map(|s| s.to_string())
        .collect()
}
```

The `libraries` field contains parsed `DT_NEEDED` entries from the dynamic section.

**Sources:** [src/lib.rs:27-61]()

### Section Iteration Pattern

```rust
use goblin::elf::Elf;

fn analyze_sections(bytes: &[u8]) {
    let elf = Elf::parse(bytes).expect("parse ELF");
    
    for section in &elf.section_headers {
        if let Some(name) = elf.shdr_strtab.get_at(section.sh_name) {
            println!("Section: {} at offset {:#x}, size {:#x}", 
                     name, section.sh_offset, section.sh_size);
        }
    }
}
```

**Sources:** [src/lib.rs:27-61]()

## PE Examples

### Import Analysis Pattern

```mermaid
flowchart TB
    PE["pe::PE struct"]
    Imports["pe.imports<br/>Vec&lt;Import&gt;"]
    
    subgraph "Import Entry"
        Name["import.name<br/>Symbol Name"]
        Dll["import.dll<br/>Library Name"]
        Offset["import.offset<br/>IAT Offset"]
        RVA["import.rva<br/>Virtual Address"]
    end
    
    PE --> Imports
    Imports --> Name
    Imports --> Dll
    Imports --> Offset
    Imports --> RVA
```

Extracting imports:

```rust
use goblin::pe::PE;

fn list_imports(bytes: &[u8]) {
    let pe = PE::parse(bytes).expect("parse PE");
    
    for import in &pe.imports {
        println!("  {} from {}", import.name, import.dll);
    }
}
```

**Sources:** [src/lib.rs:27-61]()

### Export Analysis Pattern

```rust
use goblin::pe::PE;

fn list_exports(bytes: &[u8]) {
    let pe = PE::parse(bytes).expect("parse PE");
    
    for export in &pe.exports {
        if let Some(name) = export.name {
            println!("  {} @ {:#x}", name, export.rva);
        } else {
            println!("  Ordinal {} @ {:#x}", export.ordinal, export.rva);
        }
    }
}
```

Export entries may have names or be ordinal-only. Forwarder exports redirect to another DLL.

**Sources:** [src/lib.rs:27-61]()

### Section and Data Directory Access

```rust
use goblin::pe::PE;

fn analyze_pe_structure(bytes: &[u8]) {
    let pe = PE::parse(bytes).expect("parse PE");
    
    // Iterate sections
    for section in &pe.sections {
        let name = String::from_utf8_lossy(&section.name);
        println!("Section: {} size={:#x} rva={:#x}",
                 name, section.size_of_raw_data, section.virtual_address);
    }
    
    // Check if 64-bit
    let is_64 = pe.is_64;
    println!("PE32+ (64-bit): {}", is_64);
}
```

**Sources:** [src/lib.rs:27-61]()

## Mach-O Examples

### Fat Binary Architecture Selection

```mermaid
flowchart TB
    MachParse["Mach::parse()"]
    
    subgraph "Parse Result"
        Fat["Mach::Fat<br/>MultiArch"]
        Binary["Mach::Binary<br/>MachO"]
    end
    
    subgraph "Fat Binary Processing"
        Iterate["iterate arches"]
        Select["select by cputype"]
        Extract["extract bytes"]
    end
    
    MachParse --> Fat
    MachParse --> Binary
    Fat --> Iterate
    Iterate --> Select
    Select --> Extract
```

Handling fat binaries:

```rust
use goblin::mach::{Mach, SingleArch};

fn extract_arch(bytes: &[u8], cputype: u32) -> Option<Vec<u8>> {
    match Mach::parse(bytes).ok()? {
        Mach::Binary(_) => {
            // Already single-arch
            Some(bytes.to_vec())
        }
        Mach::Fat(multi) => {
            // Find matching architecture
            for arch_result in multi.into_iter() {
                if let Ok(SingleArch::MachO(macho)) = arch_result {
                    if macho.header.cputype == cputype {
                        let start = arch_result.offset() as usize;
                        let size = arch_result.size() as usize;
                        return Some(bytes[start..start+size].to_vec());
                    }
                }
            }
            None
        }
    }
}
```

**Sources:** [examples/lipo.rs:42-68]()

### Import and Export Extraction

```rust
use goblin::mach::MachO;

fn analyze_macho_imports(macho: &MachO) {
    if let Ok(imports) = macho.imports() {
        for import in imports {
            println!("  Import: {} from {} @ {:#x}",
                     import.name,
                     import.dylib,
                     import.address);
            
            if import.is_lazy {
                println!("    (lazy bind)");
            }
            if import.is_weak {
                println!("    (weak import)");
            }
        }
    }
}
```

**Sources:** [examples/dyldinfo.rs:36-67](), [examples/dyldinfo.rs:69-98]()

### Library Dependencies

```rust
use goblin::mach::MachO;

fn list_macho_libraries(macho: &MachO) -> Vec<String> {
    macho.libs
        .iter()
        .map(|s| s.to_string())
        .collect()
}
```

The `libs` field contains all `LC_LOAD_DYLIB` and related load commands.

**Sources:** [examples/dyldinfo.rs:28-34]()

## Archive Examples

### Member Extraction Pattern

```mermaid
flowchart LR
    Archive["archive::Archive"]
    Members["archive.members()<br/>Vec&lt;&str&gt;"]
    
    subgraph "Access Methods"
        GetName["get(name)<br/>by name"]
        GetIndex["get_at(index)<br/>by index"]
        Extract["extract(name, bytes)"]
    end
    
    Result["Member<br/>name, offset, size"]
    
    Archive --> Members
    Archive --> GetName
    Archive --> GetIndex
    Archive --> Extract
    GetName --> Result
    GetIndex --> Result
```

Extracting archive members:

```rust
use goblin::archive::Archive;

fn extract_member(bytes: &[u8], member_name: &str) -> Option<Vec<u8>> {
    let archive = Archive::parse(bytes).ok()?;
    
    // Get member metadata
    let member = archive.get(member_name)?;
    
    // Extract the member's bytes
    archive.extract(member_name, bytes).ok()
}
```

**Sources:** [tests/archive.rs:38-55]()

### Symbol Index Lookup

```rust
use goblin::archive::Archive;

fn find_symbol_in_archive(bytes: &[u8], symbol: &str) -> Option<String> {
    let archive = Archive::parse(bytes).ok()?;
    
    // Use the symbol index to find which member defines this symbol
    archive.member_of_symbol(symbol)
        .map(|s| s.to_string())
}
```

The symbol index (if present) maps symbol names to archive member names.

**Sources:** [tests/archive.rs:38-55]()

### Archive Summary

```rust
use goblin::archive::Archive;

fn summarize_archive(bytes: &[u8]) {
    let archive = Archive::parse(bytes).expect("parse archive");
    
    // Get detailed summary with symbols per member
    for (member_name, member_index, symbols) in archive.summarize() {
        println!("Member: {} (index {})", member_name, member_index);
        println!("  Symbols: {}", symbols.len());
        for symbol in symbols {
            println!("    - {}", symbol);
        }
    }
}
```

**Sources:** [tests/archive.rs:68-109]()

## Example Programs

### rdr: Universal Binary Reader

The `rdr` example provides a simple binary information dumper:

```bash
cargo run --example rdr -- /bin/ls
```

This demonstrates the basic `Object::parse` pattern and pretty-printing the resulting structure.

**Sources:** [Makefile:22-23]()

### dyldinfo: Mach-O Import Analyzer

```mermaid
flowchart TB
    Input["Binary File"]
    Parse["Mach::parse()"]
    
    subgraph "Fat Binary Path"
        Fat["Mach::Fat"]
        ArchSelect["-arch flag<br/>select architecture"]
        SingleMach["MachO"]
    end
    
    subgraph "Direct Path"
        Direct["Mach::Binary<br/>MachO"]
    end
    
    subgraph "Analysis"
        Sections["collect sections<br/>sort by address"]
        Imports["macho.imports()"]
        Filter["filter by is_lazy"]
        Display["format output"]
    end
    
    Input --> Parse
    Parse --> Fat
    Parse --> Direct
    Fat --> ArchSelect
    ArchSelect --> SingleMach
    Direct --> Sections
    SingleMach --> Sections
    Sections --> Imports
    Imports --> Filter
    Filter --> Display
```

The `dyldinfo` example mimics Apple's dyldinfo tool:

```bash
cargo run --example dyldinfo -- -bind -lazy_bind /usr/bin/clang
cargo run --example dyldinfo -- -arch x86_64 -bind /path/to/fat/binary
```

Key implementation details:

| Function | Purpose | Location |
|----------|---------|----------|
| `print_binds()` | Format non-lazy bind information | [examples/dyldinfo.rs:36-67]() |
| `print_lazy_binds()` | Format lazy bind information | [examples/dyldinfo.rs:69-98]() |
| `print()` | Main analysis orchestrator | [examples/dyldinfo.rs:100-117]() |
| `print_multi_arch()` | Handle fat binary architecture selection | [examples/dyldinfo.rs:119-158]() |

The program demonstrates:
- Fat binary architecture selection via CPU type matching
- Section-based address resolution for imports
- Filtering imports by lazy binding status
- Matching goblin output to Apple's dyldinfo format

**Sources:** [examples/dyldinfo.rs:1-215](), [tests/compare_dyldinfos.rs:13-52]()

### lipo: Fat Binary Extractor

The `lipo` example extracts architectures from fat binaries:

```bash
cargo run --example lipo -- -m64 /path/to/fat/binary
```

Implementation pattern:

```rust
// From lipo.rs
match mach::Mach::parse(&buffer) {
    Ok(Mach::Fat(fat)) => {
        for (i, arch) in fat.iter_arches().enumerate() {
            let arch = arch.unwrap();
            if arch.is_64() && m64 {
                let bytes = &buffer[arch.offset as usize..][..arch.size as usize];
                // Write extracted binary...
            }
        }
    }
    Ok(Mach::Binary(_)) => {
        println!("Already a single arch binary");
    }
    // ...
}
```

**Sources:** [examples/lipo.rs:16-70]()

## Common Patterns

### Type Punning (32/64-bit Generic Code)

Goblin supports writing code once that works across architectures:

```mermaid
flowchart TB
    Generic["Generic Function"]
    
    subgraph "Architecture Detection"
        Ctx["container::Ctx<br/>Container + Endian"]
        Is64["ctx.is_big()"]
    end
    
    subgraph "Unified Types"
        Sym["elf::Sym<br/>(u64-based)"]
        Reloc["elf::Reloc<br/>(u64-based)"]
        Dyn["elf::Dyn<br/>(u64-based)"]
    end
    
    subgraph "Raw Types"
        Sym32["sym32::Sym<br/>repr(C)"]
        Sym64["sym64::Sym<br/>repr(C)"]
    end
    
    Generic --> Ctx
    Ctx --> Is64
    Is64 --> Sym32
    Is64 --> Sym64
    Sym32 --> Sym
    Sym64 --> Sym
```

The README mentions "Type punning. Define a function once on a type, but have it work on 32 or 64-bit variants."

**Sources:** [README.md:52-53](), [src/lib.rs:336-367]()

### Zero-Copy Parsing with Scroll

Goblin uses the `scroll` crate for zero-copy parsing:

```rust
use scroll::Pread;

// Direct struct reading with zero copies
let header: elf::Header = bytes.pread_with(0, ctx)?;

// Efficient iteration without allocation
for i in 0..count {
    let sym: elf::sym::Sym = bytes.pread_with(offset, ctx)?;
    offset += ctx.size();
    // Process sym...
}
```

This pattern is used throughout goblin for performance-critical parsing.

**Sources:** [README.md:35-36](), [src/lib.rs:116-206]()

### Feature Flag Configurations

```mermaid
flowchart TB
    subgraph "Use Case Examples"
        Kernel["Kernel/Bootloader<br/>no_std + elf64"]
        Embedded["Embedded<br/>no_std + alloc + elf32"]
        Analysis["Binary Analysis<br/>std + all formats + endian_fd"]
    end
    
    subgraph "Feature Layers"
        Base["Base<br/>repr(C) structs + constants"]
        Alloc["+ alloc<br/>parsing functions"]
        Std["+ std<br/>File I/O, Error trait"]
        EndianFD["+ endian_fd<br/>foreign endianness"]
    end
    
    subgraph "Format Features"
        Formats["elf32, elf64<br/>mach32, mach64<br/>pe32, pe64, te<br/>archive"]
    end
    
    Kernel --> Base
    Kernel --> Formats
    Embedded --> Alloc
    Embedded --> Formats
    Analysis --> Std
    Analysis --> EndianFD
    Analysis --> Formats
```

Example configurations from the Makefile:

| Configuration | Features | Use Case |
|--------------|----------|----------|
| Kernel | `--no-default-features --features="elf64"` | OS kernels, bootloaders |
| Embedded | `--no-default-features --features="elf32 alloc"` | Embedded binary loaders |
| Cross-platform | `--features="endian_fd std"` | Binary analysis tools |
| Minimal PE | `--no-default-features --features="pe32 std"` | Windows-only tools |

**Sources:** [Makefile:26-50](), [Cargo.toml:35-59](), [README.md:90-104]()

### Permissive Parsing for Malformed Binaries

For malware analysis or corrupted files, use permissive mode:

```rust
use goblin::pe::{PE, options::ParseOptions};

fn parse_permissive(bytes: &[u8]) -> goblin::error::Result<PE> {
    let opts = ParseOptions {
        parse_attribute_certificates: false,
        // Permissive mode continues on errors
        resolve_rvas: false,
    };
    
    PE::parse_with_opts(bytes, &opts)
}
```

Permissive mode logs warnings but continues parsing when encountering malformed structures.

**Sources:** [CHANGELOG.md:18-20]()

### Error Handling Pattern

```rust
use goblin::error::{Error, Result};

fn safe_parse(bytes: &[u8]) -> Result<()> {
    match Object::parse(bytes) {
        Ok(Object::Elf(elf)) => {
            // Process ELF...
            Ok(())
        }
        Ok(_) => {
            Err(Error::Malformed("Expected ELF binary".to_string()))
        }
        Err(e) => {
            eprintln!("Parse error: {}", e);
            Err(e)
        }
    }
}
```

The `Error` enum provides detailed error information including malformed data, IO errors, and scroll parsing errors.

**Sources:** [src/lib.rs:308-324]()

## Build Configuration Matrix

The test suite validates multiple feature combinations:

```mermaid
flowchart LR
    subgraph "API Test Matrix"
        Test1["no features<br/>no_std base"]
        Test2["alloc only"]
        Test3["std only"]
        Test4["endian_fd"]
        Test5["elf32 + elf64"]
        Test6["mach64"]
        Test7["pe32 + pe64"]
        Test8["archive"]
    end
    
    subgraph "Validation"
        Build["cargo build<br/>--no-default-features"]
        Compile["Compilation Test"]
    end
    
    Test1 --> Build
    Test2 --> Build
    Test3 --> Build
    Test4 --> Build
    Test5 --> Build
    Test6 --> Build
    Test7 --> Build
    Test8 --> Build
    Build --> Compile
```

The `make api` target validates all feature combinations compile correctly:

**Sources:** [Makefile:25-50](), [.github/workflows/main.yml:54-60]()