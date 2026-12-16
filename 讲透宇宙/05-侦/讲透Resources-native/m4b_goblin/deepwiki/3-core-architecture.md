<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 3 Core Architecture · fetched 2026-11-16 -->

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

