<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 9 Advanced Topics · fetched 2026-11-16 -->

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

