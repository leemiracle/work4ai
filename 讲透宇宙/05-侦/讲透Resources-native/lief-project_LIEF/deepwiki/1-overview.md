<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/python/lief/ART.pyi](api/python/lief/ART.pyi)
- [api/python/lief/Android.pyi](api/python/lief/Android.pyi)
- [api/python/lief/DEX.pyi](api/python/lief/DEX.pyi)
- [api/python/lief/ELF.pyi](api/python/lief/ELF.pyi)
- [api/python/lief/MachO.pyi](api/python/lief/MachO.pyi)
- [api/python/lief/OAT.pyi](api/python/lief/OAT.pyi)
- [api/python/lief/PE/__init__.pyi](api/python/lief/PE/__init__.pyi)
- [api/python/lief/VDEX.pyi](api/python/lief/VDEX.pyi)
- [api/python/lief/__init__.pyi](api/python/lief/__init__.pyi)
- [api/python/src/ELF/objects/pyBinary.cpp](api/python/src/ELF/objects/pyBinary.cpp)
- [api/python/src/PE/objects/pyBinary.cpp](api/python/src/PE/objects/pyBinary.cpp)
- [api/python/src/pyErr.cpp](api/python/src/pyErr.cpp)
- [api/rust/crates/Cargo.lock](api/rust/crates/Cargo.lock)
- [api/rust/crates/Cargo.toml](api/rust/crates/Cargo.toml)
- [api/rust/crates/lief/src/error.rs](api/rust/crates/lief/src/error.rs)
- [api/rust/crates/lief/src/lib.rs](api/rust/crates/lief/src/lib.rs)
- [api/rust/examples/Cargo.lock](api/rust/examples/Cargo.lock)
- [doc/code/rust/Cargo.lock](doc/code/rust/Cargo.lock)
- [include/LIEF/errors.hpp](include/LIEF/errors.hpp)
- [src/errors.cpp](src/errors.cpp)
- [tools/Cargo.lock](tools/Cargo.lock)
- [tools/Cargo.toml](tools/Cargo.toml)

</details>



LIEF (Library to Instrument Executable Formats) is a comprehensive cross-platform library designed to parse, modify, and abstract executable binary formats including ELF, PE, Mach-O, and Android-specific formats. The library provides a unified C++17 implementation with C++11 public interfaces and offers idiomatic bindings for Python and Rust, enabling developers to analyze and manipulate binary files across different platforms and programming languages. [README.md:15-16]()

For information about building and compilation options, see [Installation & Building](#1.1). For details about specific language APIs, see [API Languages & Bindings](#1.2).

## System Architecture Overview

LIEF follows a layered architecture with a core C++ library at its foundation, format-specific parsers and builders, language bindings, and supporting infrastructure.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Core C++ Library"
        AbstractBinary["[LIEF::Binary]<br/>Abstract base class"]
        Parser["[LIEF::Parser]<br/>Universal parsing"]
        BinaryStream["[BinaryStream] hierarchy<br/>VectorStream, FileStream"]
        Errors["[lief_errors]<br/>Error handling"]
    end

    subgraph "Format-Specific Implementations"
        ELFBinary["[LIEF::ELF::Binary]"]
        PEBinary["[LIEF::PE::Binary]"]
        MachOBinary["[LIEF::MachO::Binary]"]
        ELFParser["[LIEF::ELF::Parser]"]
        PEParser["[LIEF::PE::Parser]"]
        MachOParser["[LIEF::MachO::Parser]"]
    end

    subgraph "Language Bindings"
        PyLIEF["pyLIEF nanobind module<br/>lief.parse()"]
        RustLIEF["lief crate<br/>lief::Binary::parse"]
        CAPI["C API<br/>elf_parse()"]
    end

    subgraph "Extended Features"
        DWARF["DWARF debug info<br/>LIEF::dwarf::DebugInfo"]
        PDB["PDB debug info<br/>LIEF::pdb::DebugInfo"]
        ObjC["Objective-C metadata<br/>LIEF::objc::Metadata"]
    end

    AbstractBinary --> ELFBinary
    AbstractBinary --> PEBinary
    AbstractBinary --> MachOBinary

    Parser --> ELFParser
    Parser --> PEParser
    Parser --> MachOParser

    ELFBinary --> PyLIEF
    PEBinary --> PyLIEF
    MachOBinary --> PyLIEF

    ELFBinary --> RustLIEF
    PEBinary --> RustLIEF
    MachOBinary --> RustLIEF

    ELFBinary --> CAPI

    ELFBinary --> DWARF
    PEBinary --> PDB
    MachOBinary --> ObjC

    Errors --> AbstractBinary
    Errors --> Parser
    Errors --> BinaryStream
```

Sources: [README.md:1-38](), [api/python/lief/__init__.pyi:171-308](), [include/LIEF/errors.hpp:24-45]()

## Core Library Components

The LIEF core library is structured around several key architectural patterns that enable cross-format binary manipulation.

### Binary Representation Hierarchy

```mermaid
graph TD
    Binary["[lief.Object]<br/>api/python/lief/__init__.pyi"]

    ELFBinary["[lief.ELF.Binary]<br/>api/python/lief/ELF.pyi"]
    PEBinary["[lief.PE.Binary]<br/>api/python/lief/PE/__init__.pyi"]
    MachOBinary["[lief.MachO.FatBinary]<br/>api/python/lief/MachO.pyi"]

    ELFSection["[lief.ELF.Section]"]
    ELFSegment["[lief.ELF.Segment]"]
    ELFSymbol["[lief.ELF.Symbol]"]

    PESection["[lief.PE.Section]"]
    PEImport["[lief.PE.Import]"]
    PEExport["[lief.PE.Export]"]

    MachOSection["[lief.MachO.Section]"]
    MachOSegment["[lief.MachO.SegmentCommand]"]
    MachOSymbol["[lief.MachO.Symbol]"]

    Binary --> ELFBinary
    Binary --> PEBinary
    Binary --> MachOBinary

    ELFBinary --> ELFSection
    ELFBinary --> ELFSegment
    ELFBinary --> ELFSymbol

    PEBinary --> PESection
    PEBinary --> PEImport
    PEBinary --> PEExport

    MachOBinary --> MachOSection
    MachOBinary --> MachOSegment
    MachOBinary --> MachOSymbol
```

Sources: [api/python/lief/ELF.pyi:452-477](), [api/python/lief/__init__.pyi:105-109](), [README.md:20-22](), [api/python/lief/PE/__init__.pyi:157-303]()

### Universal Parsing Interface

The library provides a unified entry point through `lief.parse` (Python) or `LIEF::Parser::parse` (C++) which automatically detects binary formats and delegates to appropriate format-specific parsers. [README.md:135-152]()

| Component | C++ Interface | Python Interface | Rust Interface |
|-----------|---------------|------------------|----------------|
| Universal Parser | `LIEF::Parser::parse()` | `lief.parse()` | `lief::Binary::parse()` |
| ELF Parser | `LIEF::ELF::Parser::parse()` | `lief.ELF.parse()` | `lief::elf::Binary::parse()` |
| PE Parser | `LIEF::PE::Parser::parse()` | `lief.PE.parse()` | `lief::pe::Binary::parse()` |
| Mach-O Parser | `LIEF::MachO::Parser::parse()` | `lief.MachO.parse()` | `lief::macho::Binary::parse()` |

Sources: [api/python/lief/ELF.pyi:426-426](), [api/python/lief/MachO.pyi:277-277](), [api/python/lief/PE/__init__.pyi:106-113]()

## Stream-Based Processing System

LIEF uses a stream-based architecture for binary data processing, enabling efficient handling of large files and memory buffers. The `BinaryStream` class provides the core interface for reading primitive types, strings, and LEB128 values. [api/python/lief/__init__.pyi:186-308]()

### Stream Hierarchy

```mermaid
graph TD
    BinaryStream["[lief.BinaryStream]<br/>api/python/lief/__init__.pyi"]

    VectorStream["VectorStream<br/>Memory-based processing"]
    FileStream["FileStream<br/>File-based processing"]
    SpanStream["SpanStream<br/>Buffer view processing"]

    ParserConfig["[lief.ELF.ParserConfig]<br/>[lief.PE.ParserConfig]<br/>[lief.MachO.ParserConfig]"]

    BinaryStream --> VectorStream
    BinaryStream --> FileStream
    BinaryStream --> SpanStream

    VectorStream --> ParserConfig
    FileStream --> ParserConfig
    SpanStream --> ParserConfig
```

Sources: [api/python/lief/ELF.pyi:380-417](), [api/python/lief/MachO.pyi:249-263](), [api/python/lief/__init__.pyi:186-308](), [api/python/lief/PE/__init__.pyi:80-103]()

## Format Support Matrix

LIEF provides comprehensive support for multiple binary formats with varying levels of parsing and modification capabilities. [README.md:18-24]()

| Format | Parser | Builder | Extended Features |
|--------|--------|---------|-------------------|
| ELF | `LIEF::ELF::Parser` | `LIEF::ELF::Builder` | DWARF, Symbol versioning |
| PE | `LIEF::PE::Parser` | `LIEF::PE::Builder` | Authenticode, PDB, Resources |
| Mach-O | `LIEF::MachO::Parser` | `LIEF::MachO::Builder` | Objective-C metadata, DSC |
| COFF | `LIEF::COFF::Parser` | Limited | Basic parsing |
| Android | `LIEF::DEX/OAT/VDEX/ART` | Limited | Android Runtime formats |

Sources: [README.md:20-32](), [api/python/lief/__init__.pyi:12-28]()

## Language Binding Architecture

LIEF's multi-language support is implemented through different binding strategies optimized for each target language. [README.md:23-24]()

### Binding Implementation Strategy

```mermaid
graph LR
    subgraph "C++ Core"
        CoreAPI["LIEF C++ API<br/>C++17 implementation"]
    end

    subgraph "Python Bindings"
        Nanobind["nanobind<br/>api/python/"]
        PyStubs["[Type stubs]<br/>api/python/lief/__init__.pyi"]
    end

    subgraph "Rust Bindings"
        RustFFI["lief-ffi<br/>autocxx-generated"]
        RustAPI["[lief crate]<br/>High-level interface"]
    end

    subgraph "C Bindings"
        CAPI["Limited C API<br/>LIEF/LIEF.h"]
    end

    CoreAPI --> Nanobind
    CoreAPI --> RustFFI
    CoreAPI --> CAPI

    Nanobind --> PyStubs
```

Sources: [api/rust/crates/Cargo.lock:236-238](), [README.md:23-24](), [api/python/src/PE/objects/pyBinary.cpp:36-38](), [api/python/src/ELF/objects/pyBinary.cpp:20-26]()

## Extended Features

LIEF Extended is an enhanced version providing support for debug information, Objective-C metadata, and advanced code analysis tools. For details, see [LIEF Extended Features](#1.3).

### Extended Feature Integration

```mermaid
graph TB
    subgraph "Debug Information"
        DWARF["[lief.dwarf] DWARF support"]
        PDB["[lief.pdb] PDB support"]
    end

    subgraph "Platform-Specific"
        ObjCMeta["[lief.objc] Objective-C Metadata"]
        DSCSupport["[lief.dsc] Dyld Shared Cache"]
    end

    subgraph "Code Analysis"
        Disassembler["[lief.assembly] Disassembler"]
        Assembler["[lief.assembly] Assembler"]
    end

    DWARF --> ObjCMeta
    PDB --> ObjCMeta
    ObjCMeta --> DSCSupport
    DSCSupport --> Disassembler
    Disassembler --> Assembler
```

Sources: [README.md:26-33](), [api/python/lief/__init__.pyi:22-27]()

## Development Infrastructure

LIEF maintains a comprehensive development infrastructure supporting cross-platform builds and automated testing.

### Build and CI/CD Pipeline

| Component | Technology | Description |
|-----------|------------|-------------|
| Build System | CMake | Core C++ build system |
| Python Build | nanobind | Python binding generation |
| Dependencies | mbedTLS, spdlog, json | Vendored or external third-party libs |
| Testing | pytest, Catch2 | C++ and Python testing frameworks |
| Distribution | S3, PyPI, Crates.io | Nightly and stable release channels |

Sources: [tools/Cargo.toml:1-9](), [tools/Cargo.lock:104-109](), [api/rust/crates/Cargo.lock:97-102]()

LIEF's architecture enables developers to work with binary formats through familiar APIs in their preferred programming language while maintaining high performance through its optimized C++ core. The library's modular design allows for selective feature inclusion and supports both basic binary manipulation and advanced analysis workflows.

---

